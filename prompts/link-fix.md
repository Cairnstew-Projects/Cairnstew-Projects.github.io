---
name: link-fix
description: Repair dead content links reported by the deterministic link checker
agent: build
---
## Task

Repair the broken links listed in `link-report.txt` under `## Repository context`.
Mode: {{default "plan" .mode}}

In `plan` mode, make no edits and return the proposed replacements. In `apply`
mode, change only the reported broken URLs and keep `seed.sql` consistent with
`content/**/*.md`.

For each broken URL, choose a replacement only when it is evidenced in the
supplied context (for example the same destination elsewhere in the snapshot or
a clearly stated canonical URL in the request). When the correct destination is
unknown, leave the link unchanged and list it under `## Manual`.

## Constraints

- Do not invent replacement URLs or change unrelated content.
- Do not edit `.github/`, `.opencode-ci.json`, `prompts/`, or `opencode.json`.
- Do not remove valid contextual text; change only the link target or mark an
  uncertain link under `## Manual`.
- Keep `seed.sql` and rendered `content/` pages aligned.
- Run `python3 scripts/check.py` after edits.

## Output

Start with exactly one machine-readable line:

`CHANGED: yes` or `CHANGED: no`

Then return, in this order:

1. `## Summary`
2. `## Changes` — file, old URL, new URL, or `none`.
3. `## Manual` — links needing a human decision, or `none`.
4. `## Verification` — commands run and results.
