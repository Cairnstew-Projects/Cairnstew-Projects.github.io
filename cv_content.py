#!/usr/bin/env python3
"""Shared content-type metadata for the CV SQLite store.

Both ``mcp_server.py`` (CRUD columns) and ``render.py`` (front-matter layout)
derive their per-section specs from ``CONTENT_TYPES`` so the two stay aligned
with ``schema.sql``.
"""

import os
import sqlite3

DEFAULT_SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")

CONTENT_TYPES = {
    "skills": {
        "table": "skills",
        "title": "name",
        "extra": ["category", "proficiency"],
        "body": "description",
        "columns": ["name", "category", "proficiency", "description", "sort_order", "published"],
    },
    "experience": {
        "table": "experience",
        "title": "role",
        "extra": ["organization", "start_year", "end_year", "url"],
        "body": "description",
        "columns": [
            "role",
            "organization",
            "start_year",
            "end_year",
            "description",
            "url",
            "sort_order",
            "published",
        ],
    },
    "hobbies": {
        "table": "hobbies",
        "title": "name",
        "extra": [],
        "body": "description",
        "columns": ["name", "description", "sort_order", "published"],
    },
}


def content_spec(content_type: str) -> dict:
    """Resolve a content type to its table/column spec, rejecting bad keys."""
    spec = CONTENT_TYPES.get(content_type) if isinstance(content_type, str) else None
    if spec is None:
        raise ValueError(
            f"unknown content_type '{content_type}' "
            f"(expected {'|'.join(CONTENT_TYPES)})"
        )
    return spec


def open_db(db_path: str, schema_path: str | None = None) -> sqlite3.Connection:
    schema = schema_path or DEFAULT_SCHEMA_PATH
    with open(schema, encoding="utf-8") as f:
        schema_sql = f.read()
    c = sqlite3.connect(db_path)
    c.row_factory = sqlite3.Row
    try:
        c.executescript(schema_sql)
    except Exception:
        c.close()
        raise
    return c


def fetch_rows(
    conn: sqlite3.Connection, content_type: str, published_only: bool = False
) -> list[dict]:
    if not isinstance(published_only, bool):
        raise ValueError("published_only must be a boolean")
    table = content_spec(content_type)["table"]
    where = "WHERE published = 1" if published_only else ""
    rows = conn.execute(
        f"SELECT * FROM {table} {where} ORDER BY sort_order ASC, id ASC"
    ).fetchall()
    return [dict(row) for row in rows]
