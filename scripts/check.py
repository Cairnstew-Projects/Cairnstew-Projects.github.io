#!/usr/bin/env python3
"""Fast, dependency-free checks for the CV site.

CI and opencode-ci run this before a Nix/Zola build:

  - Python tools parse as Python.
  - ``config.toml`` parses and defines the fields the templates read.
  - Every content markdown file has TOML front matter delimited by ``+++``.
  - ``schema.sql`` and ``seed.sql`` load cleanly, ``render.py`` emits pages,
    and the emitted output matches the committed ``content/`` snapshot.

The full Zola build is CI's separate ``nix build .#site`` step.
"""

from __future__ import annotations

import ast
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cv_content import (  # noqa: E402
    CONTENT_TYPES,
    INT_FIELDS,
    validate_http_url,
    validate_values,
)


def python_files() -> list[pathlib.Path]:
    return sorted(
        path
        for path in ROOT.rglob("*.py")
        if not any(part.startswith(".") for part in path.relative_to(ROOT).parts)
    )


def check_python() -> None:
    for path in python_files():
        rel = path.relative_to(ROOT)
        ast.parse(path.read_text(encoding="utf-8"), filename=str(rel))
        print(f"ok python: {rel}")


def require_field(
    rel: pathlib.Path,
    data: dict,
    key: str,
    expected: type,
    scope: str = "front matter",
):
    if key not in data:
        raise SystemExit(f"{rel}: missing {key!r} in {scope}")
    value = data[key]
    if (expected is bool) != isinstance(value, bool) or not isinstance(value, expected):
        raise SystemExit(
            f"{rel}: {key!r} in {scope} must be {expected.__name__}, got {value!r}"
        )
    if expected is str and not value.strip():
        raise SystemExit(f"{rel}: {key!r} in {scope} must not be empty")
    return value


def check_config() -> None:
    rel = pathlib.Path("config.toml")
    try:
        config = tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise SystemExit(f"{rel}: invalid TOML: {exc}") from exc
    for key in ("base_url", "title", "description"):
        require_field(rel, config, key, str, "config")
    try:
        validate_http_url(config["base_url"], "base_url")
    except ValueError as exc:
        raise SystemExit(f"{rel}: {exc} in config") from exc
    extra = config.get("extra")
    if not isinstance(extra, dict):
        raise SystemExit(f"{rel}: missing [extra] table")
    for key in ("role", "tagline"):
        require_field(rel, extra, key, str, "[extra]")
    for key in ("github", "linkedin"):
        if key in extra:
            value = require_field(rel, extra, key, str, "[extra]")
            try:
                validate_http_url(value, key)
            except ValueError as exc:
                raise SystemExit(f"{rel}: {exc} in [extra]") from exc
    if "location" in extra:
        require_field(rel, extra, "location", str, "[extra]")
    if "open_to_work" in extra:
        require_field(rel, extra, "open_to_work", bool, "[extra]")
    print(f"ok config: {rel}")


def check_front_matter(rel: pathlib.Path, front: dict) -> None:
    require_field(rel, front, "title", str)
    if rel.name == "_index.md":
        if len(rel.parts) > 2:
            sort_by = require_field(rel, front, "sort_by", str)
            if sort_by != "weight":
                raise SystemExit(
                    f"{rel}: 'sort_by' must be 'weight', got {sort_by!r}"
                )
        return
    require_field(rel, front, "weight", int)
    require_field(rel, front, "draft", bool)
    section = rel.parts[1] if len(rel.parts) > 2 else ""
    if section not in CONTENT_TYPES:
        return
    spec = CONTENT_TYPES[section]
    if not spec["extra"]:
        return
    extra = front.get("extra")
    if not isinstance(extra, dict):
        raise SystemExit(f"{rel}: missing [extra] table")
    optional = set(spec.get("optional_extra", ()))
    for key in spec["extra"]:
        if key in optional and key not in extra:
            continue
        expected = int if key in INT_FIELDS else str
        require_field(rel, extra, key, expected, "[extra]")
    try:
        validate_values(section, extra)
    except ValueError as exc:
        raise SystemExit(f"{rel}: {exc} in [extra]") from exc


def check_content() -> None:
    files = sorted((ROOT / "content").rglob("*.md"))
    if not files:
        raise SystemExit("no content markdown files found")
    weights: dict[tuple[pathlib.Path, int], pathlib.Path] = {}
    for path in files:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")
        if not text.startswith("+++\n"):
            raise SystemExit(f"{rel}: missing +++ front matter")
        try:
            _, front_text, _ = text.split("+++\n", 2)
        except ValueError as exc:
            raise SystemExit(f"{rel}: unterminated front matter") from exc
        try:
            front = tomllib.loads(front_text)
        except tomllib.TOMLDecodeError as exc:
            raise SystemExit(f"{rel}: invalid TOML front matter: {exc}") from exc
        check_front_matter(rel, front)
        if rel.name != "_index.md":
            key = (rel.parent, front["weight"])
            if key in weights:
                raise SystemExit(
                    f"{rel}: duplicate weight {key[1]} in {rel.parent.name} "
                    f"(also used by {weights[key]})"
                )
            weights[key] = rel
    print(f"ok content: {len(files)} files")


def check_render() -> None:
    schema = (ROOT / "schema.sql").read_text(encoding="utf-8")
    seed = (ROOT / "seed.sql").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        db = pathlib.Path(tmp) / "cv.db"
        conn = sqlite3.connect(db)
        try:
            conn.executescript(schema)
            conn.executescript(seed)
        finally:
            conn.close()
        out = pathlib.Path(tmp) / "content"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "render.py"),
                "--db",
                str(db),
                "--content-dir",
                str(out),
            ],
            check=True,
            timeout=60,
            stdout=subprocess.DEVNULL,
        )
        rendered = sorted(out.rglob("*.md"))
        if not rendered:
            raise SystemExit("render.py wrote no content files")

        rendered_rels = {path.relative_to(out) for path in rendered}
        drift: list[str] = []
        for rel in sorted(rendered_rels):
            expected = (out / rel).read_text(encoding="utf-8")
            committed_path = ROOT / "content" / rel
            if not committed_path.is_file():
                drift.append(f"{rel}: rendered from seed.sql but missing from content/")
            elif committed_path.read_text(encoding="utf-8") != expected:
                drift.append(
                    f"{rel}: content differs from seed.sql render "
                    "(run render.py against seed.sql)"
                )
        for path in sorted((ROOT / "content").rglob("*.md")):
            rel = path.relative_to(ROOT / "content")
            if rel.name != "_index.md" and rel not in rendered_rels:
                drift.append(f"{rel}: present in content/ but not produced by seed.sql render")
        if drift:
            raise SystemExit("content snapshot drift:\n  " + "\n  ".join(drift))
    print(f"ok render: {len(rendered)} files")


def check_nav() -> None:
    base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
    nav_start = base.index('<div class="nav-links">')
    nav_end = base.index("</div>", nav_start)
    nav = base[nav_start:nav_end]
    sections = sorted(
        path.parent.name
        for path in (ROOT / "content").glob("*/_index.md")
    )
    if not sections:
        raise SystemExit("no content sections found")
    for section in sections:
        if f'get_url(path="{section}/"' not in nav:
            raise SystemExit(
                f"templates/base.html: nav is missing a link to content section '{section}'"
            )
    print(f"ok nav: {len(sections)} sections")


def main() -> int:
    check_python()
    check_config()
    check_content()
    check_nav()
    check_render()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
