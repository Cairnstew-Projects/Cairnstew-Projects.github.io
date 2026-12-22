#!/usr/bin/env python3
"""Fast, dependency-free checks for the CV site.

CI and opencode-ci run this before a Nix/Zola build:

  - Python tools parse as Python.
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


def check_content() -> None:
    files = sorted((ROOT / "content").rglob("*.md"))
    if not files:
        raise SystemExit("no content markdown files found")
    for path in files:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")
        if not text.startswith("+++\n"):
            raise SystemExit(f"{rel}: missing +++ front matter")
        try:
            _, front, _ = text.split("+++\n", 2)
        except ValueError as exc:
            raise SystemExit(f"{rel}: unterminated front matter") from exc
        try:
            tomllib.loads(front)
        except tomllib.TOMLDecodeError as exc:
            raise SystemExit(f"{rel}: invalid TOML front matter: {exc}") from exc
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


def main() -> int:
    check_python()
    check_content()
    check_render()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
