## What this PR does

<!-- One or two sentences. Link the PLANNING.md item. -->

## How it works (for Antony, in Portuguese)

<!-- Short explanation so the author can defend this code in an interview. -->

## Checklist

- [ ] `uv run python scripts/check.py` passes locally
- [ ] `/review` run: automatic Codex first pass (with risk focus areas where needed) and the Claude reviewers it called for; no blocking findings left open
- [ ] Dismissed findings listed below with the reason
- [ ] Code written by Codex (`/delegate`) reviewed by Claude
- [ ] Level 2 with new behavioural tests: mutation check run (`scripts/codex/mutation_check.py`) or the reason it was not
- [ ] Every new claim about Antony comes from an approved fact in `content/facts.yaml`
- [ ] Screenshots attached for visual changes (mobile and desktop, light and dark)
- [ ] `CHANGELOG.md` and `PLANNING.md` updated
- [ ] ADR added for any non-obvious decision

## Dismissed findings

<!-- finding — reason (e.g. contradicts ADR-000N) -->
