---
name: review
description: "Automatic two-layer review of the current PLANNING.md item. Claude runs Codex in a read-only sandbox through scripts/codex/codex_review.py, triages the findings and runs only the Claude reviewers still needed. Use on your own when an item's implementation is done and make fast passes, or when Antony types /review. Not while an item is half-built."
argument-hint: "[--uncommitted to review only uncommitted changes]"
---

Review flow from ADR-0007 (`docs/codex-workflow.md`). Talk to Antony in Portuguese.

## 1. Scope and level

1. List the changed files: `git diff --stat main...HEAD` plus `git status --short` (only the
   latter if `$ARGUMENTS` has `--uncommitted`).
2. Classify them: Python, templates/CSS, interactive JS, content (`content/facts.yaml` or copy),
   AI (`apps/ask`, prompts), infrastructure (Docker, CI, settings), dependencies.
3. Pick the **level** from "How often to review" in `CLAUDE.md` and state it in one line:
   - **level 0** (docs, comments, formatting, renames, small visual tweak with no logic): no
     Codex; run only `fact-checker` if copy changed, otherwise confirm `make fast` passed and stop;
   - **level 1** (small behaviour change outside risky areas): `--level 1`, no focus;
   - **level 2** (risky area, end of item, before a PR): `--level 2` with up to two focus areas
     from `docs/codex-workflow.md`, riskiest first (AI > security > truth > interaction >
     UI/accessibility > performance > tests).
   If the item is still half-built, suggest accumulating and reviewing at the end, and stop.
4. If Antony already ran `/codex:review` or `/codex:adversarial-review` himself and the result is
   in this conversation, **do not call Codex again**: go to section 3.
5. Check that the approved plan for this item is in `.codex-tmp/plan.md` ("Plan format" in
   `CLAUDE.md`); if not, save it now. Without a plan the requirements and architecture gates are N/A.

## 2. Codex review (automatic, read-only sandbox)

Run it **in the background** (a round takes 3-15 minutes; the script kills a stalled run) and wait
for the completion notice before going on:

```
uv run python scripts/codex/codex_review.py --scope <branch|uncommitted> --level <1|2> [--focus "<focus 1>"] [--focus "<focus 2>"] --round <N>
```

- `--scope uncommitted` only with `--uncommitted`; otherwise `branch`. `--round` restarts at 1 per
  item. `--dry-run` writes the exact prompt without calling Codex.
- The script builds the diff (without `never_send` paths from `scripts/codex/config.json`), adds the
  plan and the round history, runs `codex exec --sandbox read-only` and writes everything to
  `.codex-tmp/review/round-<N>/`. Read `result.json` and show Antony `review.md`. By exit code:

| Exit | Outcome | Action |
| --- | --- | --- |
| 0 | LGTM | section 3 (second layer if level 2 calls for it), then section 5 |
| 10 | CHANGES_REQUESTED | section 3 |
| 11 | BLOCKED | count the findings: a real BLOCKER/HIGH needing a broad fix → stop and propose a separate item; zero findings and the text blames tooling → treat as 12 |
| 12 | INCONCLUSIVE | empty, partial, or a verdict that contradicts its findings. Read `stderr_tail`. Never approve. Triage any BLOCKER/HIGH in the partial text; otherwise rerun once, then use the second layer |
| 13 | TREE_CHANGED | **stop**: show `git status` and `git diff`, ask Antony whether to discard what changed |
| 2 | usage or setup error | read the message (codex not on PATH, empty patch, plan not found) |

If Codex is out of usage, say so in one line, ask Antony to log it, and use the Claude reviewers
Codex would have covered (section 3, item 3).

## 3. Triage and second layer

1. **Verify every BLOCKER/HIGH yourself** before proposing a fix: open the quoted code and confirm
   the reproduction is real.
2. Classify each finding:
   - **[AC], [ARCH], [TRUTH] or [SECURITY]:** minimal direct fix, even outside the diff; a broad fix
     means BLOCKED and a separate item. Never dismiss as out of scope. An [ARCH] deviation that is
     better and breaks no invariant: record it in the plan instead of reverting.
   - **[CORRECTNESS] on an axis already fixed** (anti-escalation, `CLAUDE.md`): dismiss unless it
     names a concrete, different failure mode.
   - **[CORRECTNESS] that needs files outside the scope:** dismiss and note a follow-up.
   - **Real bug or bad test:** fix the root cause.
   - **MEDIUM/LOW:** note; fix only as a one-liner in a file you are already editing.
3. Launch **only** these Claude reviewers, in parallel, each with its relevant files: ★`fact-checker`
   whenever content, copy or `content/facts.yaml` changed; ★`responsive-visual-qa` whenever
   templates or CSS changed; ★`interaction-qa` whenever interactive behaviour changed;
   ★`accessibility-reviewer` and ★`performance-reviewer` when a page or component is finished (end
   of a `PLANNING.md` item); ★`ai-guardrails-reviewer` when an item touching `apps/ask` or prompts
   is finished; `dependency-auditor` when dependencies changed; the specialist for the area for a
   second opinion on a security or AI BLOCKER/HIGH; the reviewers Codex would have covered if it
   could not run.
4. Present in Portuguese: **blocking**, **suggestions**, **dismissed** (with the reason). Ask Antony
   which fixes to apply. **Do not fix anything before he answers.**

## 4. Fix and next round

1. Before editing each file, follow "Facts before fixing" in `CLAUDE.md`.
2. Every [CORRECTNESS] fix with a reproduction gets a test written to fail before the fix.
3. Append one line per finding to `.codex-tmp/review/history.md`:
   `Round N: [HIGH][AC] AC-1 <criterion> -> FIXED: <change, file:line> + <test>` (or
   `DISMISSED (escalation)`, `DISMISSED (out of scope)`, `RECORDED`, `NEEDS ANTONY`, `NOTED`). The
   script sends this history in the next round.
4. After fixing a BLOCKER/HIGH, run section 2 again with `--round <N+1>`, focused on the fixed area.
   At most **2 rounds** per item; after that, Antony decides. Never leave a blocking fix unreviewed.

## 5. Mutation check (level 2 only, when behavioural tests were added)

After LGTM, run in the background (time-box: 20 minutes):

```
uv run python scripts/codex/mutation_check.py --scope <branch|uncommitted> --tests <file::test> [...] [--also <changed conftest or fixture>]
```

It runs the new tests against the **old** code in a throwaway worktree, without touching the
project folder. Exit 0: every new test failed on the old code (good). Exit 1: a test passes without
its change, which is a [HIGH][TEST] finding (back to section 4). Exit 3: inconclusive (import
errors): narrow the selection. "Not run" is a legitimate result when stated with the reason;
claiming it ran when it did not is never acceptable.

## Who reviews what

Moved from `CLAUDE.md` without changing the text (ADR-0007, revision 4), so it loads only when this skill runs.

| Change touches | Codex first pass (`/review` runs `scripts/codex/codex_review.py`, read-only sandbox) | Claude reviewers (★ = blocks merge) |
| --- | --- | --- |
| Python (views, models, services, settings) | general pass + security and tests focus | — (if Codex can't run: ★`quality-reviewer`, ★`test-guardian`, ★`security-reviewer`) |
| Templates, CSS | UI and accessibility focus | ★`responsive-visual-qa` on every change; ★`accessibility-reviewer`, ★`performance-reviewer` when the page or component is finished; `ui-consistency-reviewer` only if Codex can't run |
| Interactive behaviour (JS, HTMX, demos) | interaction states focus | ★`interaction-qa`; ★`accessibility-reviewer` and ★`performance-reviewer` when finished |
| Content or `content/facts.yaml` | — | ★`fact-checker` |
| AI (`apps/ask`, prompts, provider) | AI guardrails focus | ★`ai-guardrails-reviewer` when the item is finished; ★`security-reviewer` if Codex can't run |
| Dependencies | — | `dependency-auditor` |
| Infrastructure, CI, the static build and publishing | security focus | ★`security-reviewer` only if Codex can't run |
| End of phase F2, F3, F4 and launch | — | `recruiter-persona` (also with 3–5 real people) |
| Any publication to GitHub Pages (a release) | full pass since the last tag | ★`release-readiness` (via `/release-check`) |

A BLOCKER or HIGH finding from Codex blocks the merge exactly like a ★ reviewer. At level 2, Codex checks four gates (correctness, acceptance criteria, architecture and truth, security) plus a defect checklist. After LGTM on a level-2 item that added behavioural tests, run the mutation check (`scripts/codex/mutation_check.py`): every new test must fail against the old code.
