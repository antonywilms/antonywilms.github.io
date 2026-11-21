# Git workflow

## Branches

- `main` is always deployable and protected.
- Short-lived branches from `main`: `feat/<topic>`, `fix/<topic>`, `docs/<topic>`, `chore/<topic>`. Merge within a few days.

## Commits — Conventional Commits

```
feat(core): render approved facts on the home page
fix(work): keep tab state after HTMX swap
docs(adr): add ADR-0006 for the command palette
chore(deps): update django to 6.1.3
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`. In English, imperative mood.

## Pull requests

1. `uv run python scripts/check.py` passes locally.
2. Run `/review` in Claude Code: it calls Codex automatically (read-only) on the branch and then runs the Claude reviewers still needed (ADR-0007, `docs/codex-workflow.md`); resolve every blocking finding from Codex and from the Claude reviewers.
3. Fill in the PR template; update `CHANGELOG.md` and `PLANNING.md` when relevant.
4. CI green → squash-merge.

## Branch protection for `main` (one-time setup on GitHub)

GitHub Free only enforces branch protection on public repositories. The repository stays private until launch, so turn this on right after making it public. Until then, follow the same rules by hand.

Settings → Branches → Add rule for `main`:

- Require a pull request before merging.
- Require status checks to pass: `checks`.
- Require branches to be up to date before merging.
- Do not allow force pushes or deletions.
