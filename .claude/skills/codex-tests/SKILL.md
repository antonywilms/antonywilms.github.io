---
name: codex-tests
description: "Have Codex write the tests from the approved plan's test plan before Claude implements, so the tests come from the acceptance criteria and not from the code; Claude reviews them and checks they fail first. Use right after Antony approves a plan whose test plan says the tests are written by Codex, or when Antony types /codex-tests."
argument-hint: "[plan item]"
---

# Tests written by Codex, code written by Claude

Two authors: the tests come from the acceptance criteria, written by a model that has not seen the
implementation, and nobody approves their own work: Claude reviews the tests, Codex reviews the
code. Item: $ARGUMENTS

Only after Antony approved a plan that says "Tests: Codex" (plan format, "Test plan"). Not for
docs, copy or a visual tweak with no behaviour.

1. Write `.codex-tmp/task.md`:
   - goal: "write the tests in the test plan below; do not change any other file";
   - the acceptance criteria and the test plan, copied from the approved plan (`.codex-tmp/plan.md`);
   - the test files it may create or change, and that **production code, fixtures used by other
     tests, settings and migrations are off-limits**;
   - the project's test conventions (`CLAUDE.md`, existing tests next to them);
   - "synthetic data only", "do not commit", "the tests are expected to fail until the feature
     exists: do not make them pass by changing other code".
2. Invoke the `codex:codex-rescue` agent: "Read `AGENTS.md` (section 'How to carry out a delegated
   task') and `.codex-tmp/task.md`, and carry out the task. Answer in Brazilian Portuguese."
3. Review the diff yourself (`RTK_DISABLED=1 git diff`, `git status`):
   - only test files changed;
   - every acceptance criterion has a test, plus the rejected or edge case where the plan asks;
   - assertions check what a user would notice, not implementation details; no test that passes
     either way (`test-checklist`).
   Fix small problems yourself; send a large miss back to Codex once, with the gap named.
4. Run the new tests directly. They must **fail, for the reason the feature is missing** (not an
   import error or a typo). Show Antony the failing run in one or two lines.
5. Implement until they pass, then continue with the normal flow (`review`; at level 2 the
   mutation check proves the tests catch the old code).

If Codex is out of usage, write the tests yourself and say so in the review history.
