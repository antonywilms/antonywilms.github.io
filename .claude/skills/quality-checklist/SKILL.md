---
name: quality-checklist
description: "Maintainability checklist (readability, duplication, project conventions, idiomatic Django, type hints, error handling, dead code). Use before calling a PLANNING.md item done, when refactoring, and when reviewing code quality."
user-invocable: false
---

# Quality checklist

Single source for this checklist: Claude applies it while writing the code, the `quality-reviewer` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## What you check

1. **Readability**: clear names, functions that do one thing, low cyclomatic complexity, no clever one-liners that hide intent.
2. **Duplication**: logic repeated across views, templates or services that should be shared.
3. **Project conventions** (`CLAUDE.md`, ADRs): apps under `apps/`, logic in `services.py`, facts only through `apps.core.facts`, settings only from the environment, English everywhere.
4. **Django idioms**: no N+1 queries (`select_related`/`prefetch_related`), forms or schemas for input, template partials for HTMX fragments, full type hints.
5. **Error handling**: no bare `except`, no silent failures, user-facing errors are designed states.
6. **Debt**: dead code, unused imports, TODOs without an owner or a phase.
