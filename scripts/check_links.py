#!/usr/bin/env python3
"""Check external links in content markdown.

Dependency-free and deterministic: extracts every http(s) URL from
``content/**/*.md``, checks it concurrently, prints broken links with their
file:line occurrences, and exits 1 when any link is broken.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import http.client
import math
import pathlib
import re
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL_RE = re.compile(r"https?://[^\s<>()\[\]`\"']+")
TRAILING = ".,;:!?"


class _HttpOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse redirects that leave http(s), such as file: or ftp:."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        scheme = urllib.parse.urlsplit(newurl).scheme.lower()
        if scheme not in ("http", "https"):
            raise urllib.error.HTTPError(
                req.full_url,
                code,
                f"refusing redirect to non-http(s) URL: {newurl}",
                headers,
                fp,
            )
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_HttpOnlyRedirectHandler())


def collect_links(root: pathlib.Path) -> dict[str, list[str]]:
    links: dict[str, list[str]] = {}
    for path in sorted((root / "content").rglob("*.md")):
        rel = path.relative_to(root)
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for match in URL_RE.finditer(line):
                url = match.group(0).rstrip(TRAILING)
                links.setdefault(url, []).append(f"{rel}:{lineno}")
    return links


def check_url(url: str, timeout: float) -> tuple[str, bool, str]:
    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Cairnstew-Projects.github.io-link-check/1.0"},
        )
        with _OPENER.open(request, timeout=timeout) as response:
            return url, True, f"HTTP {response.status}"
    except urllib.error.HTTPError as exc:
        code = exc.code
        exc.close()
        return url, False, f"HTTP {code}"
    except (OSError, http.client.HTTPException, ValueError, OverflowError) as exc:
        return url, False, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Per-URL timeout in seconds (default: 15)",
    )
    parser.add_argument(
        "--root",
        type=pathlib.Path,
        default=ROOT,
        help="Repository root (default: script parent directory)",
    )
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a positive finite number")
    content_dir = args.root / "content"
    if not content_dir.is_dir():
        parser.error(f"content directory not found: {content_dir}")

    links = collect_links(args.root)
    if not links:
        print("No external links found in content/.")
        return 0

    results: list[tuple[str, bool, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(check_url, url, args.timeout) for url in links]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    broken = sorted(result for result in results if not result[1])
    for url, _, reason in broken:
        print(f"BROKEN {url} ({reason})")
        for occurrence in links[url]:
            print(f"  {occurrence}")
    print(f"Checked {len(links)} URL(s); broken: {len(broken)}.")
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
