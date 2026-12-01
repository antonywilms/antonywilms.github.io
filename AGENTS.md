# AGENTS.md

Instructions for **Codex** (OpenAI) in this repository. Claude Code uses `CLAUDE.md`; this file
tells Codex its role and where the rules are. Decision: ADR-0007. How-to: `docs/codex-workflow.md`.

## Your role

Work is split between two AI tools:

- **Claude Code** plans, builds (through the builder agents), writes ADRs and talks to Antony.
- **You (Codex)** are the **first review pass**: you review what Claude wrote, critique plans
  before they are built and, when asked, carry out small, well-scoped tasks.

You do not share Claude's blind spots. Do not trust what the code seems to intend; read what it
does.

## The project's rules apply to you

Every rule in `CLAUDE.md` applies to you too (Conventions, Workflow rules, Do not), except the
ones specific to Claude Code (agents, slash commands, asking for plan approval). Read
`CLAUDE.md` and the ADRs in `docs/adr/` that touch the code you review. The most important ones:

- **Truth first (ADR-0002):** every statement about Antony comes from `content/facts.yaml`
  through `apps.core.facts`. Hardcoded biography, skills or metrics are a blocking finding.
- Nothing internal to Electrolux and no real patient or client data anywhere; nothing from
  nutriapp's private repository.
- No third-party scripts, fonts, CDNs or trackers; no `style=""`, no inline `<script>`, no colour
  literals outside the tokens in `assets/css/input.css`.
- Everything in the repository is in English. **Your answers to Antony are in Brazilian
  Portuguese**; code, comments and suggested text stay in English.

## Never read

`.env` and any `.env.*` except `.env.example`, `db.sqlite3`, `media/`, `node_modules/`,
`.venv/`, `static/dist/`.

## How to review

1. A normal review arrives through `scripts/codex/codex_review.py`, in a read-only sandbox, with the
   prompt in `docs/codex/review-prompt.md` (plan, round history, diff, gates and output format); that
   prompt wins where it differs from this section. In every review, including `/codex:review` run by
   hand, do not change, create or delete any file.
2. Focus on the diff; read surrounding code when needed.
3. Apply the checklist for each area. The checklists are skills in `.claude/skills/`, the same ones
   Claude applies while building and its reviewer agents preload; ignore their frontmatter:

| Area of the diff | Checklist |
| --- | --- |
| Python (views, models, services, settings) | `.claude/skills/quality-checklist/SKILL.md`, `.claude/skills/security-checklist/SKILL.md` |
| Behaviour changes, bug fixes | `.claude/skills/test-checklist/SKILL.md` (do not run the suite; point out untested behaviour) |
| Templates, CSS | `.claude/skills/ui-checklist/SKILL.md`, `.claude/skills/accessibility-checklist/SKILL.md` (static checks: semantics, labels, focus order, contrast from tokens) |
| Static assets, images, queries, caching | `.claude/skills/performance-checklist/SKILL.md` (static checks: payload, N+1, caching headers) |
| Interactive JS, HTMX, demos | `.claude/skills/interaction-checklist/SKILL.md` (read the states; you do not drive a browser) |
| `apps/ask`, prompts, model or provider | `.claude/skills/ai-guardrails-checklist/SKILL.md` |
| Docker, CI, infrastructure | `.claude/skills/security-checklist/SKILL.md` |
| Dependencies (`pyproject.toml`, `uv.lock`, `package.json`) | `.claude/skills/dependency-checklist/SKILL.md` |

4. For each finding: `### [SEVERITY][AXIS] ID title` with SEVERITY = BLOCKER, HIGH, MEDIUM or LOW,
   file and line, the quoted code, a concrete reproduction ("a visitor could X and get Y") and the
   fix, not applied.
5. Blocking findings (BLOCKER and HIGH) first; the last line is `VERDICT: LGTM`,
   `VERDICT: CHANGES_REQUESTED` or `VERDICT: BLOCKED`. If nothing is wrong, say so plainly. Do not
   invent findings.
6. Remember that hiring managers will read this code: readability and idiomatic Django count.

## How to critique a plan

The plan arrives through `scripts/codex/codex_review.py --mode plan`, with the prompt in
`docs/codex/plan-prompt.md`. **Do not change any file.** Critique it against the real code:

1. read the "What I am most likely wrong about" section first;
2. check every file:line claim by opening the file;
3. grep for other users of what the plan changes: side effects are the most valuable finding;
4. risks and gaps (security, truthfulness, accessibility, performance, regressions);
5. anything that contradicts `CLAUDE.md` or an ADR, with its number;
6. missing edge cases and tests;
7. at most 3 simpler alternatives, if any;
8. last line: `VERDICT: APPROVE`, `VERDICT: APPROVE_WITH_CHANGES` (list them) or `VERDICT: REDO`.

## How to carry out a delegated task

Only when Antony or Claude asks explicitly (`/codex:rescue`), usually with the brief in
`.codex-tmp/task.md`:

- do **only** what the brief asks, in the files it lists;
- do not touch `content/facts.yaml`, `docs/adr/`, `CLAUDE.md`, this file or production settings
  unless the brief says so;
- do not commit, push or create branches: Antony reviews the diff;
- run `uv run python scripts/check.py --fast`;
- finish with a summary: files changed, what was done, checks run and their result, anything left
  open.
