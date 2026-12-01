---
name: delegate
description: Delegate a small, well-scoped task to Codex; Claude then reviews the diff before Antony accepts it.
disable-model-invocation: true
argument-hint: "<task description>"
---

Delegation from ADR-0007. Requested task: $ARGUMENTS

1. **Check that it can be delegated.** Yes: writing or extending tests for finished code,
   repetitive mechanical edits across files, fixing a failing check, small refactors with
   existing tests. No: architecture decisions, copy or `content/facts.yaml`, the design system,
   `apps/ask` prompts, demos with security impact, production settings, `docs/adr/`. If it cannot
   be delegated, say why, offer to do it with the right builder agent, and stop.
2. Present a short plan in Portuguese (what Codex will do, allowed files, done criterion) and
   **wait for Antony's approval**.
3. Write `.codex-tmp/task.md` in English: goal; files it **may** change; files it **must not**
   touch; the `CLAUDE.md` conventions that apply; the done criterion
   (`uv run python scripts/check.py --fast` passes); "synthetic data only"; "do not commit".
4. Invoke the `codex:codex-rescue` agent: "Read `AGENTS.md` (section 'How to carry out a delegated
   task') and `.codex-tmp/task.md`, and carry out the task. Answer in Brazilian Portuguese." For a
   long task, run it in the background and tell Antony he can follow it with `/codex:status`.
5. When Codex finishes, **review the diff yourself** (`git diff`): files outside the list,
   conventions, tests that would actually fail without the change, mypy-clean types. Run
   `uv run python scripts/check.py --fast`.
6. Report to Antony: what Codex did, what you would change, and the check results. Ask whether to
   keep it, adjust it or discard it (`git restore`).
