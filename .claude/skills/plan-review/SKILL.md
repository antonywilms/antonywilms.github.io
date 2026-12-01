---
name: plan-review
description: "Send the current plan to Codex for an independent critique against the real code, before building. Use for large or risky items (security, AI, public endpoints, demos, infrastructure, several apps), or when Antony types /plan-review. Not for small items."
argument-hint: "[optional focus, e.g. security, truthfulness, performance]"
---

Plan critique from ADR-0007. Use it for items that touch AI, public endpoints, demos,
infrastructure or several apps. For a small item, say it is not worth it and stop.

1. Take the latest plan presented in this conversation. If there is none, say so and stop. Check it
   follows "Plan format" in `CLAUDE.md` (especially "Side effects" and "What I am most likely wrong
   about"); complete any missing section before sending.
2. Save it in English to `.codex-tmp/plan.md` (ignored by git), with the `PLANNING.md` item, the
   relevant ADRs and the requested focus (`$ARGUMENTS`).
3. Run it in the background and wait for it (Codex's sandbox is read-only):

   ```
   uv run python scripts/codex/codex_review.py --mode plan --round <N> [--focus "$ARGUMENTS"]
   ```

   Exit 0 APPROVE, 10 APPROVE_WITH_CHANGES, 11 REDO, 12 inconclusive (rerun once), 13 Codex changed a
   file (stop and show Antony). The text is in `.codex-tmp/plan/round-<N>/review.md`.
4. Show Antony the critique in Portuguese, split into what you **accept** (with the change to the
   plan) and what you **dispute** (with the reason and the ADR).
5. Update `.codex-tmp/plan.md` with the revised plan (the code review will use it), present it and
   **wait for Antony's explicit approval**. At most 2 critique rounds per item.
