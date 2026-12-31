#!/usr/bin/env python3
"""Thin CRUD MCP server for CV content.

Mirrors the hand-rolled JSON-RPC 2.0 stdio transport of the goals MCP server:
  - protocol loop (initialize / tools/list / tools/call dispatch):
      modules/home/goals/mcp_server.py:1518-1567
  - stdio line loop:                     modules/home/goals/mcp_server.py:1599-1609
  - schema init via cv_content.open_db:  modules/home/goals/mcp_server.py:23-34
  - send helper:                         modules/home/goals/mcp_server.py:1512-1516
  - argparse main:                       modules/home/goals/mcp_server.py:1570-1583

Deliberately NO learning_* gating machinery (Tier 1 locked decision): only
cv_list / cv_add / cv_update / cv_delete, one schema, one `published` boolean.

Requires only python3 + sqlite3 (stdlib), like the goals server
(modules/home/goals/mcp_server.py:5-16).

Usage: mcp_server.py --db <cv.db> --schema schema.sql
"""

import argparse
import inspect
import json
import sqlite3
import sys

from cv_content import (
    CONTENT_TYPES,
    ENTRY_TYPES,
    INT_FIELDS,
    NULLABLE_INT_FIELDS,
    content_spec,
    fetch_rows,
    open_db,
    validate_values,
)

MAX_MESSAGE_CHARS = 1_000_000

conn: sqlite3.Connection | None = None


# ── Tool implementations (thin CRUD, no gates) ────────────────────────────────

def _row_id(value) -> int:
    """Validate a row id from tool arguments."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("id must be an integer")
    return value


def cv_list(content_type: str, published_only: bool = False) -> list[dict]:
    """List rows for one content type. published_only=True hides drafts."""
    return fetch_rows(conn, content_type, published_only=published_only)


def _coerce(spec: dict, data: dict) -> dict:
    """Validate field names/types against the whitelist and coerce ints/bool."""
    if not isinstance(data, dict):
        raise ValueError("data must be an object")
    allowed = set(spec["columns"])
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unknown field(s) {sorted(unknown)} for {spec['table']}")
    out = dict(data)
    for key, value in out.items():
        if value is None:
            if key in NULLABLE_INT_FIELDS:
                continue
            raise ValueError(f"field '{key}' must not be null")
        if key in INT_FIELDS:
            if isinstance(value, bool) or not isinstance(value, (int, str)):
                raise ValueError(f"field '{key}' must be an integer")
            try:
                out[key] = int(value)
            except (TypeError, ValueError):
                raise ValueError(f"field '{key}' must be an integer") from None
            if not -(2**63) <= out[key] < 2**63:
                raise ValueError(f"field '{key}' is out of 64-bit integer range")
        elif key == "published":
            if isinstance(value, bool):
                out["published"] = 1 if value else 0
            elif isinstance(value, int) and value in (0, 1):
                out["published"] = value
            elif isinstance(value, str) and value.lower() in ("0", "1", "false", "true"):
                out["published"] = 1 if value.lower() in ("1", "true") else 0
            else:
                raise ValueError("field 'published' must be a boolean or 0/1")
        elif not isinstance(value, str):
            raise ValueError(f"field '{key}' must be a string")
    return out


def cv_add(content_type: str, data: dict) -> dict:
    """Insert a row. data must contain at least one editable column."""
    spec = content_spec(content_type)
    table = spec["table"]
    vals = _coerce(spec, data)
    if not vals:
        raise ValueError("cv_add requires at least one field in data")
    validate_values(content_type, vals)
    cols = ", ".join(vals)
    marks = ", ".join("?" for _ in vals)
    cur = conn.execute(
        f"INSERT INTO {table} ({cols}) VALUES ({marks})", tuple(vals.values())
    )
    conn.commit()
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def cv_update(content_type: str, id: int, data: dict) -> dict:
    """Update an existing row by id. Missing fields are left unchanged."""
    spec = content_spec(content_type)
    table = spec["table"]
    row_id = _row_id(id)
    vals = _coerce(spec, data)
    if not vals:
        raise ValueError("cv_update requires at least one field in data")
    validate_values(content_type, vals)
    existing = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    if existing is None:
        raise ValueError(f"no row with id {row_id} in '{content_type}'")
    if content_type in ENTRY_TYPES and ("start_year" in vals or "end_year" in vals):
        validate_values(
            content_type,
            {
                "start_year": vals.get("start_year", existing["start_year"]),
                "end_year": vals.get("end_year", existing["end_year"]),
            },
        )
    assignments = ", ".join(f"{col} = ?" for col in vals)
    cur = conn.execute(
        f"UPDATE {table} SET {assignments}, updated_at = datetime('now') WHERE id = ?",
        (*vals.values(), row_id),
    )
    if cur.rowcount == 0:
        conn.rollback()
        raise ValueError(f"no row with id {row_id} in '{content_type}'")
    conn.commit()
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    return dict(row)


def cv_delete(content_type: str, id: int) -> dict:
    """Delete a row. Returns the deleted row so the caller can undo/confirm."""
    spec = content_spec(content_type)
    table = spec["table"]
    row_id = _row_id(id)
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    if row is None:
        raise ValueError(f"no row with id {row_id} in '{content_type}'")
    conn.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
    conn.commit()
    return dict(row)


# ── JSON-RPC 2.0 protocol (mirrors goals transport) ───────────────────────────

TOOLS: list[dict] = [
    {
        "name": "cv_list",
        "description": f"List CV content rows for a content type ({'|'.join(CONTENT_TYPES)}). Set published_only=true to hide drafts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content_type": {"type": "string", "description": ", ".join(CONTENT_TYPES)},
                "published_only": {"type": "boolean", "description": "Only show published rows (default false)"},
            },
            "required": ["content_type"],
        },
    },
    {
        "name": "cv_add",
        "description": "Add a CV content row for a content type. Fields depend on content_type; publish by setting published=true.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content_type": {"type": "string"},
                "data": {
                    "type": "object",
                    "description": "Editable fields for the content type (see schema.sql).",
                },
            },
            "required": ["content_type", "data"],
        },
    },
    {
        "name": "cv_update",
        "description": "Update a CV content row by id. Only the fields in data are changed.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content_type": {"type": "string"},
                "id": {"type": "integer"},
                "data": {"type": "object"},
            },
            "required": ["content_type", "id", "data"],
        },
    },
    {
        "name": "cv_delete",
        "description": "Delete a CV content row by id. Returns the deleted row.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content_type": {"type": "string"},
                "id": {"type": "integer"},
            },
            "required": ["content_type", "id"],
        },
    },
]

TOOL_DISPATCH = {
    "cv_list": cv_list,
    "cv_add": cv_add,
    "cv_update": cv_update,
    "cv_delete": cv_delete,
}


def send(msg: dict) -> None:
    """Write one JSON-RPC response to stdout. Mirrors goals send()
    (modules/home/goals/mcp_server.py:1512-1516)."""
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def _error(_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": _id, "error": {"code": code, "message": message}}


def handle_request(msg: dict) -> dict | None:
    """Dispatch one JSON-RPC request. Mirrors the goals protocol loop
    (modules/home/goals/mcp_server.py:1518-1567)."""
    if not isinstance(msg, dict):
        return _error(None, -32600, "Invalid Request")
    method = msg.get("method", "")
    _id = msg.get("id")
    if not isinstance(method, str):
        return _error(_id, -32600, "Invalid Request")
    params = msg.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        return _error(_id, -32602, "Invalid params")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": _id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "cv-mcp", "version": "0.1.0"},
            },
        }
    elif method == "notifications/initialized":
        return None
    elif method == "tools/list":
        return {"jsonrpc": "2.0", "id": _id, "result": {"tools": TOOLS}}
    elif method == "tools/call":
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})
        if not isinstance(tool_name, str):
            return _error(_id, -32602, "tool name must be a string")
        if arguments is None:
            arguments = {}
        if not isinstance(arguments, dict):
            return _error(_id, -32602, "tool arguments must be an object")
        fn = TOOL_DISPATCH.get(tool_name)
        if fn is None:
            return _error(_id, -32601, f"Unknown tool: {tool_name}")
        try:
            inspect.signature(fn).bind(**arguments)
        except TypeError as e:
            return _error(_id, -32602, f"Invalid arguments for {tool_name}: {e}")
        try:
            result = fn(**arguments)
            text = json.dumps(result, indent=2, default=str)
            return {
                "jsonrpc": "2.0",
                "id": _id,
                "result": {"content": [{"type": "text", "text": text}]},
            }
        except (ValueError, OverflowError, sqlite3.Error) as e:
            return _error(_id, -32603, f"{e}")
    else:
        return _error(_id, -32601, f"Method not found: {method}")


def read_message_line(stream, limit: int = MAX_MESSAGE_CHARS) -> str | None:
    """Read one line of at most ``limit`` characters, excluding newline.

    Returns None at EOF and "" after discarding an overlong line.
    """
    raw = stream.readline(limit + 1)
    if raw == "":
        return None
    if len(raw) > limit and not raw.endswith("\n"):
        while True:
            chunk = stream.readline(limit)
            if not chunk or chunk.endswith("\n"):
                break
        return ""
    return raw


def main() -> None:
    global conn

    parser = argparse.ArgumentParser(description="CV content MCP server")
    parser.add_argument("--db", required=True, help="Path to SQLite database file")
    parser.add_argument("--schema", default=None, help="Path to schema.sql (defaults to sibling of this script)")
    args = parser.parse_args()

    conn = open_db(args.db, schema_path=args.schema)
    try:
        # stdio line loop — mirrors goals main() (modules/home/goals/mcp_server.py:1599-1609)
        while True:
            raw = read_message_line(sys.stdin)
            if raw is None:
                break
            if raw == "":
                send(_error(None, -32600, "Invalid Request: message too large"))
                continue
            line = raw.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as e:
                send(_error(None, -32700, f"Parse error: {e.msg}"))
                continue
            except RecursionError:
                send(_error(None, -32700, "Parse error: input nested too deeply"))
                continue
            except ValueError as e:
                send(_error(None, -32700, f"Parse error: {e}"))
                continue
            resp = handle_request(msg)
            if resp is not None:
                send(resp)
    finally:
        conn.close()


if __name__ == "__main__":
    main()