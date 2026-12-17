# Cairnstew-Projects.github.io

Personal CV / portfolio site for Sean Cairns — a Zola static site built with
Zola 0.22.1 from a pinned nixpkgs revision.

## Layout

| Path | Purpose |
|---|---|
| `config.toml` | Zola configuration and site metadata. |
| `templates/` | Zola templates (`base.html`, `index.html`, `section.html`, `page.html`). |
| `content/` | Markdown content and TOML front matter for the three sections (`skills`, `experience`, `hobbies`). |
| `schema.sql`, `seed.sql` | SQLite CV content store schema and seed rows. |
| `render.py` | Renders the SQLite store into `content/<section>/<slug>.md`. |
| `mcp_server.py` | Stdlib JSON-RPC MCP server for CV content CRUD (`cv_list`, `cv_add`, `cv_update`, `cv_delete`). |
| `scripts/check.py` | Fast dependency-free validation of Python tools, content front matter, and the renderer. |
| `flake.nix` | Builds the site (`nix build .#site`) with pinned nixpkgs/Zola. |
| `.github/workflows/deploy.yml` | Builds and deploys the site to GitHub Pages on `main`. |
| `.github/workflows/ci.yml` | Pull-request checks: `scripts/check.py` and `nix build .#site`. |
| `.github/workflows/opencode-ci.yml` | Shared opencode-ci automation wiring. |
| `.opencode-ci.json` | opencode-ci budget gate and upstream policy. |
| `prompts/` | Custom opencode-ci prompt templates (protected from agent commits). |
| `.github/workflows/cv-content-audit.yml` | Monthly read-only CV content audit → tracking issue. |
| `.github/workflows/site-a11y-review.yml` | Manual or `design-review`-label template/a11y review. |
| `.github/workflows/cv-import.yml` | Manual `plan`/`apply` CV content update → reviewed PR. |
| `.github/workflows/link-check.yml` | Weekly deterministic link check; optional gated `link-fix` PR. |
| `.github/workflows/cv-repo-refresh.yml` | Weekly refresh of Hobbies/Experience/Skills from public repos → reviewed PR. |
| `scripts/repo_inventory.py` | Builds the public-repository inventory digest for the refresh run. |

## Commands

```bash
nix build .#site                  # build the rendered site
python3 scripts/check.py          # fast source/content/render checks
python3 render.py --db cv.db --content-dir content
sqlite3 cv.db < schema.sql && sqlite3 cv.db < seed.sql
```

## Content workflow

The committed `content/*.md` files are the rendered snapshot of the SQLite
store. Either edit the markdown directly or update the database and run
`render.py`; keep `seed.sql` and `content/` consistent when changing facts.

## Automation

`.github/workflows/opencode-ci.yml` calls the shared opencode-ci defaults
workflow: issue triage/fix, PR review/fix, the daily `feature` implementer
(`enable-implement: true`, local `prompts/feature.md`), every-other-day
harden/verify, weekly docs drift, CI failure sweep, and the upstream watcher.
opencode-ci restores protected paths (`.github/`, `.opencode-ci.json`,
`prompts/`, `opencode.json`) before committing.

Custom gated actions:

- **CV content audit** — monthly (or manual) read-only audit of `content/`,
  `seed.sql`, and `config.toml`; findings go to a `content-audit` issue.
- **Site a11y review** — manual or add the `design-review` label to a PR for a
  read-only accessibility/template review; findings comment on the PR.
- **CV import** — dispatch with a single-line `request` and choose `plan` or
  `apply`; `apply` updates `seed.sql` + rendered content, validates, and opens
  a PR.
- **Link check** — weekly deterministic scan of URLs in `content/`;
  dispatch with `fix: true` to run the gated `link-fix` prompt and open a PR.
- **CV repo refresh** — weekly scan of Cairnstew's public repositories;
  updates Hobbies/Experience/Skills from evidenced metadata and opens a PR.

Manual examples:

```bash
gh workflow run cv-import.yml -f request="Update MSc dates" -f mode=plan
gh workflow run cv-repo-refresh.yml -f mode=plan
gh workflow run site-a11y-review.yml -f scope="templates"
gh workflow run link-check.yml -f fix=true
```

Custom prompt templates live in `prompts/` and must be committed manually;
opencode-ci protects that directory from generated changes.
