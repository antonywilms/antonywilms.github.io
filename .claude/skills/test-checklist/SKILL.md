---
name: test-checklist
description: "Test-quality checklist (happy path, edge and rejected cases, regression tests, observable behaviour, Playwright for front-end behaviour, synthetic data). Use while writing or changing tests, when fixing a bug, and when reviewing whether a change is properly tested."
user-invocable: false
paths:
  - "**/tests/**"
  - "**/tests.py"
  - "**/test_*.py"
  - "**/conftest.py"
---

# Test checklist

Single source for this checklist: Claude applies it while writing the code, the `test-guardian` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## What you check

1. Run `uv run pytest` and report the real numbers (tests, coverage). Never assume they pass.
2. Each changed function, view, template partial or consumer has a test covering the happy path, at least one edge case, and — for anything public or permission-related — the rejected case.
3. Bug fixes include a regression test.
4. Tests assert behaviour a user or recruiter would notice (status codes, rendered text, headers, emitted events), not implementation details.
5. Front-end behaviour that matters (⌘K, tabs, demos, theme) has a Playwright test once F3 introduces the suite.
6. Tests use synthetic data only.
