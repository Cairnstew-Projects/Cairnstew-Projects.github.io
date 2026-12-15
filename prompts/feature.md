---
name: feature
description: Recommend a small site improvement, then implement the best verifiable candidate
agent: build
---
## Task

Recommend improvements for this CV/portfolio site, then implement the single
best small, safe, and verifiable candidate.

- Scope: {{default "the whole project" .scope}}
- Mode: {{default "plan" .mode}}

In `plan` mode, make no edits: return the ranked recommendations and the
selected candidate with a plan. In `apply` mode, implement only the selected
candidate and keep the change as small as the feature allows.

## Survey

Establish the facts from `README.md`, `AGENTS.md`, `config.toml`, the templates,
the content sections, and `scripts/check.py`:

1. What content and presentation capabilities exist now?
2. What gaps would a visitor or maintainer notice (navigation, metadata,
   responsive/print/accessibility behavior, content consistency, local checks)?
3. Do not propose features that need a new service, paid API, external model,
   or a product decision the owner has not made.

## Recommend

Return three to five ranked candidates under `## Recommendations`. For each:

- one sentence of user value;
- the smallest implementation surface;
- how `scripts/check.py` or `nix build .#site` proves it;
- the risk, or why to defer.

Pick exactly one under `## Selected`:

- it must be implementable without new dependencies;
- it must be bounded: one template refinement, one content/metadata fix, one
  small checker, or one interaction improvement;
- it must preserve the existing visual identity.

## Implement

In `apply` mode:

- Implement only the selected candidate.
- Keep `seed.sql` and rendered `content/` files consistent when content changes.
- Run `python3 scripts/check.py` and, when Nix is available,
  `nix build .#site --no-link`.

## Constraints

- Do not change behaviour unrelated to the selected candidate.
- Do not redesign the site or rewrite unrelated content.
- Do not edit `.github/`, `.opencode-ci.json`, `prompts/`, or `opencode.json`.
- Do not add dependencies unless the candidate requires one, and justify it.
- Stop and report if the candidate needs a product decision.

## Output

Return, in this order:

1. `## Recommendations` — ranked candidates with value, surface, proof, risk.
2. `## Selected` — the chosen candidate and why.
3. `## Changes` — files changed and why, or `none` in `plan` mode.
4. `## Verification` — each command run and its result.
5. `## Follow-ups` — deferred candidates and open questions.
