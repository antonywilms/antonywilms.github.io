# ADR-0007: Cross-review with Claude Code and Codex, and a model per agent

- **Status:** Accepted (30-day trial, until 2026-12-20)
- **Date:** 2026-11-20

## Context

The site is built with Claude Code on the Pro plan, and the usage limit runs out quickly. Most of
it goes to agents, not to the main session. Each agent opens a fresh context and re-reads files.
`/review` launched up to six reviewers in parallel on every change, and five agents ran on Opus,
including three builders. The options were Claude Max (about R$ 540–580 a month for 5x, billed in
US dollars) or keeping Claude Pro and adding ChatGPT Plus (R$ 99.90 a month), which includes Codex.

OpenAI publishes an official plugin for Claude Code (`openai/codex-plugin-cc`). It adds
`/codex:review`, `/codex:adversarial-review` (steerable with a focus text) and `/codex:rescue`
(task delegation), all billed against the Codex limit rather than Claude's. That limit is modest on
Plus: a 5-hour window plus a weekly cap, shared with the ChatGPT chat from December 2026. The same
decision was taken for nutriapp (its ADR-0036).

## Decision

1. **Two review layers.** Codex does the first pass on every change, applying the same checklists
   as the reviewer agents (`AGENTS.md` maps each area of the diff to an agent file). Claude
   reviewers run only where they add something Codex cannot do here:
   - `responsive-visual-qa` and `interaction-qa` drive a browser;
   - `fact-checker` checks every claim against approved facts;
   - `accessibility-reviewer` and `performance-reviewer` run at the end of a page or component;
   - `ai-guardrails-reviewer` runs at the end of an AI item;
   - any reviewer runs when Codex is unavailable.

   A CRITICAL or HIGH Codex finding blocks a merge like a ★ reviewer. `scripts/check.py` and CI do
   not change.
2. **Roles.** Claude plans, builds and consolidates. Codex reviews, critiques large or risky plans
   (`/plan-review`) and carries out small delegated tasks (`/delegate`). No model approves its own
   work.
3. **One source of rules.** `CLAUDE.md` stays the source of the project rules. `AGENTS.md`, which
   Codex reads, only defines Codex's role, what it must not read and how it answers, and points
   back to `CLAUDE.md` and to the checklists.
4. **Models per agent.** Opus stays only where taste or high-stakes judgement is the work itself:

   | Agent | Before | Now |
   | --- | --- | --- |
   | `content-writer`, `design-system-architect`, `portfolio-strategist`, `recruiter-persona`, `ai-guardrails-reviewer` | Opus | Opus |
   | `backend-engineer`, `frontend-interaction-engineer`, `realtime-demos-engineer` | Opus | Sonnet |
   | `security-reviewer`, `fact-checker` | Opus | Sonnet |
   | `dependency-auditor` | Sonnet | Haiku |
   | All other agents | Sonnet | Sonnet |

   Reviewer descriptions no longer ask to be used proactively after every change, so Claude does
   not launch them outside `/review` and `/release-check`.
5. **Frequency.** Review once per `PLANNING.md` item on the accumulated diff, at three levels by
   risk: 0 (no AI review for docs, formatting or small visual tweaks), 1 (general Codex pass only)
   and 2 (full two-layer review for risky areas, the end of an item and PRs). End-of-item
   reviewers never run per change.
6. **Guardrails.** At most 2 review or critique rounds per item. A finding that contradicts an ADR
   is disputed with the ADR number. The plugin's review gate stays off. Codex scratch files live in
   `.codex-tmp/`, which git ignores.

## Alternatives considered

- **Claude Max 5x** — solves the limit without changing the process, but costs more than twice as
  much and keeps one model reviewing its own output.
- **Codex as the main builder** — the Plus limit does not cover long building sessions, and
  Claude's builder agents already hold the project's conventions.
- **Only trimming Claude usage** — helps, but keeps every review inside Claude's limit and loses
  the independent second model.
- **`AGENTS.md` as the single source, imported by `CLAUDE.md`** — would mean restructuring both
  repositories' `CLAUDE.md` for little gain.

## Consequences

- About R$ 229 a month (Pro + Plus) instead of about R$ 540–580.
- The repository's code goes to two providers. Nothing secret or personal is in it by design
  (`.env` is never read; demos use synthetic data).
- `/review` runs Codex itself, so Antony does not paste commands. Usage stays in check through the
  frequency levels and the limit of one round per review, plus one to check a blocking fix. The
  plugin's manual commands remain available (see revision 2).
- Builders on Sonnet may need more review rounds on hard items. If quality drops, raise a single
  builder back to Opus for that item rather than all of them.
- The approved fact about the AI-assisted workflow in `content/facts.yaml` and the README's "How it is built" section describe the agent
  setup. Antony decides whether to mention the Codex cross-review there; it is a claim and goes
  through `fact-checker`.
- After the trial, Antony keeps, adjusts or replaces this setup, using the usage log in
  nutriapp's `docs/codex/registro-de-uso.md`, and this ADR is updated or superseded.

## Revision 2 (2026-11-20): review script, gates, plan and RTK

A leaner review flow, sized for the
ChatGPT Plus limit, was adopted, identical to nutriapp's (ADR-0036, revision 2):

1. **A read-only sandbox enforced by Codex.** Review and plan critique run through
   `scripts/codex/codex_review.py`. It calls `codex exec - --sandbox read-only --ephemeral --json`
   with the prompt on stdin, under a stall watchdog with one retry. Before, the `codex:codex-rescue`
   agent could write and was only asked not to. The script still checks that the folder did not
   change (exit 13). `codex exec review` is not used: per the measurements recorded in that
   repository, it rejects `--sandbox`, hangs and dropped real findings. Delegation (`/delegate`)
   stays on the plugin because it must write.
2. **A fixed prompt with a machine-readable verdict** (`docs/codex/review-prompt.md`). It has four
   gates: correctness, acceptance criteria, architecture with a truth gate for `content/facts.yaml`,
   and security. It adds a defect checklist, a mandatory finding format with a reproduction, and a
   final `VERDICT:` line. An LGTM that contradicts its own findings is not approved (exit 12).
3. **Review against the plan** (`.codex-tmp/plan.md`, fixed format with "Side effects" and "What I
   am most likely wrong about").
4. **Facts before fixing, anti-escalation and a round history** (`.codex-tmp/review/history.md`).
5. **Mutation check** (`scripts/codex/mutation_check.py`) at level 2 when behavioural tests were
   added. It uses no Codex quota.
6. **Diff privacy:** `never_send` paths in `scripts/codex/config.json` never leave the machine;
   `--dry-run` shows the exact prompt.
7. **RTK** (`rtk-ai/rtk`), optional, in Claude Code only, to condense command output. It is not
   enabled for Codex, which needs the full diff.

Not adopted: six rounds per review (two remain), the exact-head CI gate and audit comment on the PR
(one author, short branches), and the task router with an external classifier.

## Revision 3 (2026-11-30): checklists and commands as skills

From `ai-workflows` 1.1.0:

1. **Checklists become skills** in `.claude/skills/` (`security-checklist`, `quality-checklist`,
   `test-checklist`, `ui-checklist`, `accessibility-checklist`, `performance-checklist`,
   `interaction-checklist`, `ai-guardrails-checklist`, `dependency-checklist`). Each loads while
   Claude edits matching files (`paths`), so problems are avoided while building, not only found in
   review. The reviewer agents preload theirs (`skills:`) and `AGENTS.md` points Codex at the same
   files: one source. The checklist text did not change; it only moved out of the agent files.
2. **`/review`, `/plan-review`, `/delegate`, `/release-check` and `/phase` become skills** (same
   commands). Claude can start `review` and `plan-review` on its own when their description
   matches; `phase`, `delegate` and `release-check` run only when Antony types them.
3. **`adr` skill** to write and revise ADRs.
4. Builder agents, `fact-checker`, `recruiter-persona`, `responsive-visual-qa`, `portfolio-strategist`
   and `release-readiness` are unchanged.
5. Not a plugin: plugin files live outside the repository, and Codex, which reviews inside it, would
   no longer see the checklists.

## Revision 4 (2026-12-05): Codex does the reading, and usage is measured

With Claude Pro and ChatGPT Plus, Claude's limit runs out first while Codex's is left over. What
fills Claude's context is mostly what it reads (files, command output, test logs) and the context it
re-sends every turn, not the code it writes. From `ai-workflows` 1.2.0:

1. **Codex does the reading.** `scripts/codex/codex_ask.py investigate` answers a question about the
   code in a read-only sandbox with `path:line` evidence (`investigate` skill); `codex_ask.py tests`
   runs the suite and only on failure has Codex read the log (`run-tests` skill). Claude confirms
   the `path:line` claims it acts on ("facts before fixing").
2. **Codex writes the tests** from the approved plan (`codex-tests` skill); Claude reviews them and
   checks they fail before implementing. The plan's test plan names who writes them. Tests then come
   from the acceptance criteria, by a model that did not write the code; nobody approves their own
   work.
3. **Measurement.** The status line (`scripts/usage/statusline.py`) shows and records plan use,
   context and estimated cost per prompt; the Codex scripts log their tokens;
   `scripts/usage/usage_report.py` reports usage per task.
4. **Leaner `CLAUDE.md`:** the builder table moved to the `phase` skill and the "Who reviews what"
   table to the `review` skill, with the same text; `CLAUDE.md` points to them.
5. The managed review scripts were updated to the `ai-workflows` version (which restores the MIT
   attribution line in `codex_review.py`).
