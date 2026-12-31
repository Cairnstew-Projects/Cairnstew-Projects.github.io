#!/usr/bin/env python3
"""Build a Markdown inventory of an owner's public repositories.

Uses the GitHub REST API with the token in GH_TOKEN/GITHUB_TOKEN when present
(public data only; private, fork, and archived repositories are skipped unless
explicitly requested). README excerpts are truncated to keep prompt context
bounded.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import http.client
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
API_PARTS = urllib.parse.urlsplit(API)
MAX_LIMIT = 500
MAX_README_CHARS = 20_000
MAX_JSON_BYTES = 10 * 1024 * 1024


class _StripAuthOnCrossHostRedirect(urllib.request.HTTPRedirectHandler):
    """Never forward the GitHub token if the API redirects off-origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None:
            old = urllib.parse.urlsplit(req.full_url)
            target = urllib.parse.urlsplit(new.full_url)
            if (old.scheme, old.netloc) != (target.scheme, target.netloc):
                new.remove_header("Authorization")
        return new


_OPENER = urllib.request.build_opener(_StripAuthOnCrossHostRedirect())


def headers(accept: str = "application/vnd.github+json") -> dict[str, str]:
    out = {"Accept": accept, "User-Agent": "Cairnstew-Projects.github.io-repo-inventory/1.0"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        out["Authorization"] = f"Bearer {token}"
    return out


def _api_request(url: str, accept: str = "application/vnd.github+json") -> urllib.request.Request:
    parts = urllib.parse.urlsplit(url)
    if (parts.scheme, parts.netloc) != (API_PARTS.scheme, API_PARTS.netloc):
        raise ValueError(f"refusing to send GitHub credentials to non-API URL: {url}")
    return urllib.request.Request(url, headers=headers(accept))


def get_json(url: str) -> object:
    request = _api_request(url)
    try:
        with _OPENER.open(request, timeout=20) as response:
            raw = response.read(MAX_JSON_BYTES + 1)
    except urllib.error.HTTPError as exc:
        exc.close()
        raise
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError("GitHub API response exceeded size limit")
    return json.loads(raw)


def one_line(value: object) -> str:
    """Collapse untrusted external text to a single line with normalized whitespace."""
    return re.sub(r"[\s\x00-\x1f\x7f-\x9f]+", " ", str(value)).strip()


def fetch_readme(full_name: str, max_chars: int) -> str:
    if max_chars <= 0:
        return ""
    quoted = urllib.parse.quote(full_name, safe="/")
    request = _api_request(
        f"{API}/repos/{quoted}/readme",
        "application/vnd.github.raw",
    )
    try:
        with _OPENER.open(request, timeout=20) as response:
            raw = response.read(max_chars * 4).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        code = exc.code
        exc.close()
        if code == 404:
            return ""
        return one_line(f"README unavailable (HTTP {code})")
    except (OSError, http.client.HTTPException, ValueError) as exc:
        return one_line(f"README unavailable ({exc})")
    text = one_line(raw)
    return text[:max_chars].strip()


def list_repos(owner: str) -> list[dict]:
    repos: list[dict] = []
    quoted_owner = urllib.parse.quote(owner, safe="")
    page = 1
    while page <= 5:
        data = get_json(
            f"{API}/users/{quoted_owner}/repos?type=owner&per_page=100&page={page}&sort=pushed"
        )
        if not isinstance(data, list) or not all(isinstance(repo, dict) for repo in data):
            raise SystemExit("unexpected GitHub API response: expected repository objects")
        repos.extend(data)
        if len(data) < 100:
            break
        page += 1
    return repos


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="Cairnstew")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--readme-chars", type=int, default=900)
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--include-forks", action="store_true")
    parser.add_argument("--include-archived", action="store_true")
    parser.add_argument("--out", type=pathlib.Path)
    args = parser.parse_args()
    if not args.owner.strip():
        parser.error("--owner must not be empty")
    if args.limit < 0:
        parser.error("--limit must be non-negative")
    if args.limit > MAX_LIMIT:
        parser.error(f"--limit must be <= {MAX_LIMIT}")
    if args.readme_chars < 0:
        parser.error("--readme-chars must be non-negative")
    if args.readme_chars > MAX_README_CHARS:
        parser.error(f"--readme-chars must be <= {MAX_README_CHARS}")

    excluded = {name.lower() for name in args.exclude}
    repos = []
    for repo in list_repos(args.owner):
        full_name = repo.get("full_name")
        if not isinstance(full_name, str) or not full_name:
            continue
        if full_name.lower() in excluded:
            continue
        if repo.get("private"):
            continue
        if repo.get("fork") and not args.include_forks:
            continue
        if repo.get("archived") and not args.include_archived:
            continue
        repos.append(repo)
    repos.sort(key=lambda r: str(r.get("pushed_at") or ""), reverse=True)
    repos = repos[: args.limit]

    readmes: dict[str, str] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {
            pool.submit(fetch_readme, repo["full_name"], args.readme_chars): repo["full_name"]
            for repo in repos
        }
        for future in concurrent.futures.as_completed(futures):
            readmes[futures[future]] = future.result()

    generated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# Public repository inventory: {one_line(args.owner)}",
        "",
        f"Generated: {generated}",
        f"Repositories: {len(repos)} (public, non-fork, non-archived; "
        "forks/archived/private excluded)",
        "",
    ]
    for repo in repos:
        full_name = repo["full_name"]
        raw_topics = repo.get("topics")
        if isinstance(raw_topics, list):
            cleaned = [one_line(item) for item in raw_topics if item is not None]
            topics = ", ".join(item for item in cleaned if item) or "none"
        else:
            topics = "none"
        lines += [
            f"## {one_line(full_name)}",
            f"- URL: {one_line(repo.get('html_url') or '')}",
            f"- Description: {one_line(repo.get('description') or '') or 'none'}",
            f"- Language: {one_line(repo.get('language') or '') or 'none'}",
            f"- Topics: {topics}",
            f"- Homepage: {one_line(repo.get('homepage') or '') or 'none'}",
            f"- Created: {one_line(repo.get('created_at') or '')[:10]}",
            f"- Last push: {one_line(repo.get('pushed_at') or '')[:10]}",
            f"- README excerpt: {readmes.get(full_name) or 'none'}",
            "",
        ]

    output = "\n".join(lines) + "\n"
    if args.out:
        args.out.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
