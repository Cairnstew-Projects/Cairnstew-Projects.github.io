#!/usr/bin/env python3
"""Render the CV SQLite store into Zola content files.

NEW PIECE — no in-repo precedent (Tier 1 A5; the only analog anywhere is the
goals MCP's sqlite store, and it never renders content files). Approach:

  - Source of truth: SQLite (written by the cv MCP server, schema.sql).
  - Output: content/<type>/<slug>.md, one file per row, OVERWRITTEN on every
    run — the output is a pure function of the store, so rendering is
    idempotent and the committed files are just the rendered snapshot.
  - Front matter: TOML, keys mirror the DB columns, matching the shape of the
    hand-written seed files in content/ (title, weight, [extra], draft) so
    either path — hand-authored .md or store-then-render — yields the same
    site.
  - draft flag = NOT published. Zola excludes draft pages from builds, so a
    row stays invisible until the MCP flips published=1 and render.py runs.
  - Slug: lowercase title, spaces→dashes, non-alphanumerics stripped; on
    collision the numeric id is appended so output is deterministic and
    never clobbers a different row.
  - Freeform prose maps to the `description` column → page body.

Usage:  python3 render.py --db cv.db [--content-dir content]
"""

import argparse
import json
import os
import re
import unicodedata

from cv_content import CONTENT_TYPES, content_spec, fetch_rows, open_db


def slugify(text: str) -> str:
    """Best-effort URL slug from a title. Kept conservative and deterministic."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower())
    return text.strip("-") or "untitled"


def render_row(section: str, row: dict, used: set[str]) -> tuple[str, str]:
    """Build (filename, content) for one row. `used` tracks emitted filenames."""
    spec = content_spec(section)
    title = row[spec["title"]]
    base = slugify(title)
    slug = base
    suffix = 1
    while f"{section}/{slug}.md" in used:
        slug = f"{base}-{suffix}"
        suffix += 1
    filename = f"{section}/{slug}.md"
    used.add(filename)

    extra = "\n".join(f"{k} = {json_quote(v)}" for k, v in
                      ((k, row[k]) for k in spec["extra"]) if v not in (None, ""))
    body = (row[spec["body"]] or "").strip()

    front = ["+++", f"title = {json_quote(title)}", f"weight = {int(row['sort_order'] or 0)}"]
    if "start_year" in row and row["start_year"]:
        front.append(f"date = {int(row['start_year'])}-01-01")
    front.append(f"draft = {str(not bool(row['published'])).lower()}")
    if extra:
        front += ["", "[extra]", extra]
    front += ["+++", ""]

    markdown = "\n".join(front)
    if body:
        markdown += body + "\n"
    return filename, markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the CV sqlite store into Zola content")
    parser.add_argument("--db", required=True, help="Path to the SQLite content database")
    parser.add_argument("--schema", default=None, help="Path to schema.sql (defaults to sibling)")
    parser.add_argument("--content-dir", default="content", help="Zola content root (default: content)")
    args = parser.parse_args()

    if not os.path.isfile(args.db):
        parser.error(f"--db does not exist: {args.db}")

    conn = open_db(args.db, args.schema)
    try:
        used: set[str] = set()
        written: list[str] = []
        for section in CONTENT_TYPES:
            for row in fetch_rows(conn, section):
                filename, content = render_row(section, row, used)
                out = os.path.join(args.content_dir, filename)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, "w", encoding="utf-8") as f:
                    f.write(content)
                written.append(filename)
                print(f"wrote {filename}")
    finally:
        conn.close()

    removed = 0
    for section in CONTENT_TYPES:
        section_dir = os.path.join(args.content_dir, section)
        if not os.path.isdir(section_dir):
            continue
        for name in sorted(os.listdir(section_dir)):
            rel = f"{section}/{name}"
            path = os.path.join(section_dir, name)
            if (
                name == "_index.md"
                or not name.endswith(".md")
                or rel in used
                or not os.path.isfile(path)
            ):
                continue
            os.remove(path)
            removed += 1
            print(f"removed {rel}")

    print(f"\n{len(written)} content file(s) written to {args.content_dir}/"
          f" ({len(CONTENT_TYPES)} sections, {removed} stale removed)")


def json_quote(v) -> str:
    """TOML-quote a scalar. Bare strings get doubled-quoted; ints stay bare."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return json.dumps(str(v), ensure_ascii=False).replace("\x7f", "\\u007F")


if __name__ == "__main__":
    main()