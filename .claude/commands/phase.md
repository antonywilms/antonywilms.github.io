---
description: Plan the next step of the current phase from PLANNING.md and split it across builder agents in parallel.
argument-hint: "[phase, e.g. F1]"
---

1. Read `PLANNING.md` and find the phase ($ARGUMENTS, or the current one) and its next unchecked items.
2. Write a short plan in Portuguese: the items, which builder agent owns each, what can run in parallel, which reviewers will gate it, and the exit criterion. **Wait for Antony's approval.**
3. After approval, launch independent builder agents in parallel (use worktrees when two agents touch the same app), then run `/review`.
4. Update the checkboxes in `PLANNING.md` and `CHANGELOG.md` when an item is done.
