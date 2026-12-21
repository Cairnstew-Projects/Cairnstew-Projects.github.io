#!/usr/bin/env python3
"""Shared content-type metadata for the CV SQLite store.

Both ``mcp_server.py`` (CRUD columns) and ``render.py`` (front-matter layout)
derive their per-section specs from ``CONTENT_TYPES`` so the two stay aligned
with ``schema.sql``.
"""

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
