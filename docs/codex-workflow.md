# Claude Code + Codex workflow

How the two AI tools work together in this repository. The decision and its reasons are in
ADR-0007; Codex's rules are in `AGENTS.md`; Claude's are in `CLAUDE.md` ("Agent team"). The same
workflow runs in nutriapp, where the step-by-step guide is in Portuguese
(`docs/codex/guia-claude-codex.md` in that repository).

## Who does what

| Activity | Who | How |
| --- | --- | --- |
| Plan and approval | Claude + Antony | `/phase`, workflow rules in `CLAUDE.md` |
| Plan critique (large or risky items) | Codex | `/plan-review` |
| Building | Claude builder agents | `/phase` |
| Reading the code to answer a question (callers, flows, side effects) | Codex, read-only | `investigate` skill |
| Writing the tests from the approved plan | Codex, then reviewed by Claude | `codex-tests` skill |
| Running the suite and diagnosing failures | The script runs it; Codex, read-only, reads the log | `run-tests` skill |
| Small, well-scoped tasks | Codex | `/delegate` |
| Lint, types, security scan, tests, coverage | `scripts/check.py`, CI | No AI |
| **First review pass** | **Codex** | `/review` (Claude calls Codex itself) |
| Browser-based and truthfulness reviews | Claude reviewers | `/review` decides |
| Pre-deploy gate | Claude | `/release-check` |

## One-time setup

1. `codex --version` works and `/codex:setup` in Claude Code reports ready.
2. In ChatGPT, **Settings → Data controls**: turn off "Improve the model for everyone".
3. Never enable the plugin's review gate (`--enable-review-gate`): it loops Claude and Codex and
   can drain the usage limit in one session.

## How often to review

Once per `PLANNING.md` item, on the accumulated diff — not after every edit. Level by risk
(`CLAUDE.md`, "How often to review"):

| Level | When | What runs |
| --- | --- | --- |
| 0 | Docs, comments, formatting, renames, small visual tweak with no logic | No AI review (`fact-checker` if copy changed) |
| 1 | Small behaviour change outside risky areas | General Codex review only (+ browser reviewers if templates changed) |
| 2 | Risky area, end of item, before a PR | Full two-layer review |

## A phase item, step by step

1. `/phase`: Claude plans the item in the fixed format from `CLAUDE.md` (goal and acceptance
   criteria, files, **side effects**, test plan, **what I am most likely wrong about**). For large or
   risky items (AI, public endpoints, demos, infrastructure, several apps), run `/plan-review`:
   Codex checks the plan against the real code (every file:line claim, every other user of what will
   change) in a read-only sandbox.
2. Approve; Claude saves the plan to `.codex-tmp/plan.md`; the builders work; `make fast` while
   iterating.
3. Review is **automatic**. When the builders finish, `/phase` runs `/review` (Antony can also type
   it). Claude picks the level and runs `scripts/codex/codex_review.py`. The script:
   - builds the diff (leaving out the `never_send` paths in `scripts/codex/config.json`);
   - adds the plan and the round history;
   - runs `codex exec --sandbox read-only`, so Codex itself cannot write;
   - checks the folder did not change and parses the verdict.

   At level 2 the prompt (`docs/codex/review-prompt.md`) runs four gates (correctness, acceptance
   criteria, architecture and truth, security) plus a defect checklist. One round per review, 3-15
   minutes; the script kills a stalled run. `--dry-run` shows the exact prompt without calling
   Codex.
4. Claude verifies every blocking finding in the code, runs only the Claude reviewers still needed
   (browser checks, fact-checking, AI guardrails at the end of an item) and asks which fixes to
   apply.
5. Before each fix, Claude writes down the facts it checked (callers, affected behaviour, the
   finding quoted verbatim). Every bug fix gets a test that fails before it, and each finding goes to
   `.codex-tmp/review/history.md`, so the next round does not reopen settled points. After a
   blocking fix, one more round focused on the fixed area (at most 2 per item).
6. Level 2 with new behavioural tests: `scripts/codex/mutation_check.py` runs them against the old
   code in a throwaway worktree. Every new test must fail there. It uses no Codex quota.
7. Open the PR (`docs/workflow-git.md`).

The plugin's manual commands still work (`/codex:review`, `/codex:adversarial-review <focus>`,
`/codex:result`). If one of their results is already in the conversation, `/review` uses it
instead of calling Codex again.

## Risk focus areas

`/review` picks up to **two** of these, riskiest first. They also work as the focus text of a
manual `/codex:adversarial-review`:

| The diff touches | Focus |
| --- | --- |
| Views, forms, settings, public endpoints, infra | `security: apply .claude/skills/security-checklist/SKILL.md` |
| Behaviour, bug fixes | `tests: apply .claude/skills/test-checklist/SKILL.md` |
| Templates, CSS | `UI and accessibility: apply .claude/skills/ui-checklist/SKILL.md and .claude/skills/accessibility-checklist/SKILL.md` |
| Assets, images, queries | `performance: apply .claude/skills/performance-checklist/SKILL.md` |
| `apps/ask`, prompts | `AI guardrails: apply .claude/skills/ai-guardrails-checklist/SKILL.md` |
| Interactive JS, demos | `interaction states: apply .claude/skills/interaction-checklist/SKILL.md` |

## Usage limits

- ChatGPT Plus has a 5-hour window and a weekly limit; from December 2026 the ChatGPT chat and
  Codex share one allowance.
- `/review` makes **one** Codex call per review (plus at most one to check a blocking fix) and
  none at level 0. That is what keeps usage in check now that the call is automatic.
- `/codex:status` and `/codex:cancel <id>` only apply to delegated tasks (`/delegate`, via the
  plugin); reviews run through the script, which stops a stalled Codex by itself.
- If Codex is out of usage, the Claude reviewers run as before (second layer).
- Log every limit hit in nutriapp's `docs/codex/registro-de-uso.md` (one log for both projects).

## Measuring usage

Claude's limit runs out before Codex's, and what fills Claude's context is mostly reading (files,
command output, test logs), not the code it writes. So Codex does the reading (`investigate`,
`run-tests`, `codex-tests`) and the effect is measured:

- **Status line** (`.claude/settings.json` → `scripts/usage/statusline.py`): model, context, the
  5-hour and 7-day plan use and the session's estimated cost, recorded per prompt in
  `.codex-tmp/usage/claude-status.jsonl`. It appears once the folder is trusted in Claude Code.
- **Codex runs**: `codex_review.py` and `codex_ask.py` log each run's tokens in
  `.codex-tmp/usage/codex.jsonl`; delegations are read from Codex's own session files.
- **Report**: `uv run python scripts/usage/usage_report.py --days 7` — per prompt: plan points and
  estimated cost, context at the end, main conversation against subagents, the biggest reads, and
  the Codex runs by kind. Everything stays local and git-ignored.
- `/context` shows what fills the context now; `/usage` shows the plan limits.

Once a week, copy the report's headline into nutriapp's `docs/codex/registro-de-uso.md` (one log for
both projects).

## RTK: fewer tokens in command output

RTK (Rust Token Killer, `rtk-ai/rtk`) sits between Claude Code and the shell. When Claude runs
`git status`, `git diff`, `pytest` or `ruff`, RTK condenses the output before it enters the
conversation (for `pytest`, only failures; passing tests become a count). RTK claims 60-90% less
*command output*. That is only part of what Claude reads, so the saving on the whole session is
smaller, and RTK's own numbers are estimates. Claude's built-in Read, Grep and Glob tools are not
affected.

Install once (PowerShell), then reopen VS Code:

```
winget install rtk-ai.rtk
winget install BurntSushi.ripgrep.MSVC
rtk --version
rtk gain
rtk init -g
```

`rtk gain` must work. If only `rtk --version` works, the wrong package (Rust Type Kit) is
installed. `rtk init -g` registers the hook in Claude Code's global settings, for every project.
Restart Claude Code; `rtk init --show` confirms the hook.

**Do not enable RTK for Codex** (`rtk init -g --codex`): Codex is the reviewer and needs the full
diff. The review script builds the diff itself, outside RTK.

Day to day: `rtk gain` shows the savings; Claude prefixes a command with `RTK_DISABLED=1` when it
needs the full output; telemetry is off unless enabled; to remove it, run `rtk init -g --uninstall`
and `winget uninstall rtk-ai.rtk`. This setup is shared with nutriapp (guide section 9 there).
