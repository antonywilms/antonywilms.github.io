---
name: phase
description: Plan the next step of the current phase from PLANNING.md and split it across builder agents in parallel.
disable-model-invocation: true
argument-hint: "[phase, e.g. F1]"
---

1. Read `PLANNING.md` and find the phase ($ARGUMENTS, or the current one) and its next unchecked items.
2. Write a short plan in Portuguese: the items, which builder agent owns each, which small mechanical parts can go to Codex (`/delegate`), what can run in parallel, which reviewers will gate it, and the exit criterion. For a large or risky item (AI, public endpoints, demos, infrastructure, several apps), offer `/plan-review` before approval. **Wait for Antony's approval.**
3. After approval, launch independent builder agents in parallel (use worktrees when two agents touch the same app), then run `/review` (Codex first pass, then only the Claude reviewers still needed — ADR-0007).
4. Update the checkboxes in `PLANNING.md` and `CHANGELOG.md` when an item is done.

## Builders and their models

Moved from `CLAUDE.md` without changing the text (ADR-0007, revision 4), so it loads only when this skill runs.

| Builder | Owns | Model |
| --- | --- | --- |
| `research-analyst` | Reference portfolios, job-posting keywords, sourced recommendations | Sonnet |
| `content-writer` | All English copy, case studies, résumé — only from facts.yaml | Opus |
| `design-system-architect` | Tokens, type, colour, motion, component library | Opus |
| `backend-engineer` | Django apps, models, admin, API, tasks | Sonnet |
| `frontend-interaction-engineer` | HTMX, Alpine, ⌘K, tabs, dialogs, diagrams, motion | Sonnet |
| `realtime-demos-engineer` | QuizLive live demo, nutriapp sandbox | Sonnet |
| `devops-engineer` | CI/CD, the static build and GitHub Pages, demo hosting (v2), /engineering data | Sonnet |
