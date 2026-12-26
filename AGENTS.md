# AGENTS.md — Cairnstew-Projects.github.io

Guidance for agents working in this repository. Read this before editing.

## What this project is

A personal CV / portfolio site: a Zola static site rendered from markdown and
HTML templates, with the same content available through a small stdlib SQLite
store and MCP server.

## Commands

```bash
nix build .#site                  # full Zola build (pinned nixpkgs/Zola)
python3 scripts/check.py          # Python, content front matter, renderer
python3 render.py --db cv.db --content-dir content
```

## Invariants

1. **Content is markdown with TOML front matter.** Every `content/**/*.md` file
   starts with `+++`; keep `title`, `weight`, `draft`, and `[extra]` fields in
   the shape the templates read.
2. **Site facts stay grounded.** Do not invent credentials, dates, employers,
   or metrics; edit only facts the user supplied or that exist in the repository.
3. **Templates stay readable.** `templates/` holds inline CSS for a
   dependency-free site; preserve responsive, reduced-motion, light/dark, and
   focus-visible behaviour when making design changes.
4. **One renderer.** `render.py` is the only SQLite → markdown path; keep
   `schema.sql`, `seed.sql`, and `cv_content.py` aligned with the front-matter
   fields it emits.
5. **Protected automation.** `.github/`, `.opencode-ci.json`, `prompts/`, and
   `opencode.json` are restored by opencode-ci before it commits; do not edit
   them to weaken checks.
6. **No secrets in the repo.** Never commit credentials, `.secrets/`, private
   keys, or local build output.

## Automation

`.github/workflows/opencode-ci.yml` is the event and explicit-dispatch caller
for the shared opencode-ci defaults workflow and has no crons.
`.github/workflows/opencode-scheduled.yml` owns the daily schedule
(`schedule-group: day`, `mode: apply`) for the feature implementer, harden/verify, and
weekly docs. The implementer uses the local `prompts/feature.md` template;
generated PRs are checked by `.github/workflows/ci.yml` plus
`scripts/check.py`.

Custom gated workflows: `cv-content-audit.yml` (read-only monthly),
`cv-repo-refresh.yml` (weekly public-repo refresh), `site-a11y-review.yml`
(manual/`design-review` label), `cv-import.yml` (manual `plan`/`apply`), and
`link-check.yml` (deterministic weekly check plus optional gated `link-fix`).
Their prompt templates live in `prompts/`; treat those files as protected
automation and edit them only with a deliberate manual commit.
