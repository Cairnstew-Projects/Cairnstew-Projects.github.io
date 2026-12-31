#!/usr/bin/env python3
"""Shared content-type metadata for the CV SQLite store.

Both ``mcp_server.py`` (CRUD columns) and ``render.py`` (front-matter layout)
derive their per-section specs from ``CONTENT_TYPES`` so the two stay aligned
with ``schema.sql``. Dict insertion order is the site's section order.
"""

import os
import sqlite3

DEFAULT_SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")

PROFICIENCY_LEVELS = frozenset({"", "Beginner", "Intermediate", "Advanced"})
INT_FIELDS = frozenset({"sort_order", "start_year", "end_year"})
NULLABLE_INT_FIELDS = frozenset({"start_year", "end_year"})

# Projects, work experience and education share one "dated entry" shape.
ENTRY_EXTRA = ["organization", "start_year", "end_year", "end_label", "url"]
ENTRY_OPTIONAL_EXTRA = ["end_year", "end_label", "url"]
ENTRY_COLUMNS = [
    "role",
    *ENTRY_EXTRA,
    "description",
    "sort_order",
    "published",
]
ENTRY_TYPES = frozenset({"projects", "experience", "education"})


def _entry_spec() -> dict:
    """Return a fresh spec for one dated-entry section."""
    return {
        "table": "",
        "title": "role",
        "extra": list(ENTRY_EXTRA),
        "optional_extra": list(ENTRY_OPTIONAL_EXTRA),
        "body": "description",
        "columns": list(ENTRY_COLUMNS),
    }


CONTENT_TYPES = {
    "projects": {**_entry_spec(), "table": "projects"},
    "skills": {
        "table": "skills",
        "title": "name",
        "extra": ["category", "proficiency"],
        "optional_extra": ["proficiency"],
        "body": "description",
        "columns": ["name", "category", "proficiency", "description", "sort_order", "published"],
    },
    "experience": {**_entry_spec(), "table": "experience"},
    "education": {**_entry_spec(), "table": "education"},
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


def validate_values(content_type: str, values: dict) -> None:
    """Validate cross-field values for a content type."""
    content_spec(content_type)
    if content_type == "skills" and "proficiency" in values:
        proficiency = values["proficiency"]
        if not isinstance(proficiency, str) or proficiency not in PROFICIENCY_LEVELS:
            raise ValueError(
                f"proficiency must be one of {sorted(PROFICIENCY_LEVELS)}, got {proficiency!r}"
            )
    elif content_type in ENTRY_TYPES:
        years = {}
        for key in ("start_year", "end_year"):
            value = values.get(key)
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, int)
            ):
                raise ValueError(f"field '{key}' must be an integer")
            years[key] = value
        start_year = years["start_year"]
        end_year = years["end_year"]
        if start_year is not None and end_year is not None and end_year < start_year:
            raise ValueError(
                f"end_year ({end_year}) must not be before start_year ({start_year})"
            )
        if "end_label" in values and not isinstance(values["end_label"], str):
            raise ValueError("field 'end_label' must be a string")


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
