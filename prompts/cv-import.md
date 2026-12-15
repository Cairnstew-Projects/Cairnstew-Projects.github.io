---
name: cv-import
description: Apply a requested CV content change to the SQLite seed and rendered markdown
agent: build
---
## Task

Apply this requested CV content change:

{{.request}}

Mode: {{default "plan" .mode}}

In `plan` mode, make no edits: return the proposed rows, files, and checks. In
`apply` mode, edit the repository so `seed.sql` and the rendered
`content/**/*.md` files stay consistent, then run the checks.

Use `seed.sql` as the source of truth for structured rows. After editing it,
build a temporary SQLite database from `schema.sql` + `seed.sql`, run
`render.py` into `content/`, and leave the `*_index.md` files untouched. Preserve
the existing front-matter shape (`title`, `weight`, `draft`, `[extra]`).

## Constraints

- Do not invent personal facts, employers, dates, metrics, credentials, or URLs.
  If the request lacks a fact needed to finish, stop and list it under
  `## Missing`.
- Do not redesign templates or `config.toml` unless the request specifically
  asks for it; keep existing site facts grounded.
- Do not edit `.github/`, `.opencode-ci.json`, `prompts/`, or `opencode.json`.
- Do not add dependencies or reformat unrelated content.
- Run `python3 scripts/check.py`; if Nix is unavailable, say so instead of
  skipping silently.

## Output

Start with exactly one machine-readable line:

`CHANGED: yes` or `CHANGED: no`

Then return, in this order:

1. `## Summary` — what the request asked and what changed.
2. `## Changes` — files and rows changed, or `none`.
3. `## Verification` — exact commands run and results.
4. `## Missing` — facts or decisions still needed, or `none`.
