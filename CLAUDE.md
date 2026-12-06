# CLAUDE.md

Project context for Claude Code. Read this file, then `PLANNING.md` (phases and roadmap) and the ADRs in `docs/adr/` before proposing any structural change.

## About the project

Antony's developer portfolio: a website that presents his profile and projects to recruiters and hiring managers at foreign companies, to win **remote, part-time contract work in Python/Django, paid in US dollars**, done in the evenings alongside his day job.

The site is itself the first portfolio piece. A technical recruiter will judge its quality, interactivity, performance, accessibility and code — so every detail matters, and every claim must be true.

## Language

- Talk to Antony in **Brazilian Portuguese**.
- Everything in the repository is in **English**: code, comments, commit messages, docs, ADRs, site copy (ADR-0003). The repository is public and recruiters read it.

## Stack (ADR-0001)

- Python 3.14, **Django 6.1**, managed with **uv** (`pyproject.toml` + `uv.lock`, ADR-0004).
- Server-rendered templates + **HTMX** + **Alpine.js**; TypeScript only for isolated islands. Django 6 template partials for HTMX fragments.
- **Tailwind CSS v4** (`assets/css/input.css` → `static/dist/site.css`, not versioned).
- SQLite in development; the published site is static files, with no database (ADR-0008). PostgreSQL, Redis and Django Channels only for the live demos in v2, hosted separately.
- Content Security Policy: Django's built-in CSP settings locally, a `<meta>` tag in the published static site (ADR-0008); no third-party origins (fonts, scripts and styles are self-hosted).
- Hosting (ADR-0008): Django generates the site ahead of time (`manage.py build_static`) and GitHub Pages serves it at `antonywilms.github.io`, from the public repository of that name. No server at request time: the CSP is a `<meta>` tag, and the real QuizLive demo and the AI assistant come in v2, hosted elsewhere.
- Résumé PDF (ADR-0011): WeasyPrint renders `/resume.pdf` from the résumé page at build time; it needs Pango (README, "The résumé PDF"), and the route never exists in production settings.

## Layout

```
apps/            Django apps, one per domain (core now; work, lab, ask, engineering later)
config/          settings package (base, dev, test, prod), urls, wsgi/asgi
content/         facts.yaml — the single source of truth for every claim
                 copy/*.yaml — the sentences pages say, each citing its facts (ADR-0009)
templates/       base.html, partials/, components/ (from F2), one folder per app
assets/css/      Tailwind entry point and tokens
docs/adr/        Architecture Decision Records
.claude/agents/  builder and reviewer agents
AGENTS.md        instructions for Codex (first review pass)
```

## Conventions

- **Truth first (ADR-0002).** Every statement about Antony comes from `content/facts.yaml` through `apps.core.facts`. Never hardcode biography, skills, metrics or project claims in a template, view or test fixture. New claims start as `status: draft`; only Antony approves them. A claim with a result number needs `measurement`, `link` or `document` evidence.
- Nothing internal to Electrolux (Antony's employer), no real patient or client data, anywhere — fixtures and demos are synthetic. The one exception is a generic mention that he built internal tools at his engineering job, with no tool name, data, file format, image or figure (ADR-0010).
- nutriapp is a commercial product with a business partner: its code stays private; only what Antony and his partner approve is shown.
- Business logic in `services.py`; views stay thin. Type hints everywhere (mypy strict).
- Every page extends `templates/base.html`. Colours, type, radii and motion only in `assets/css/input.css` tokens — never literals in templates, never `style=""`, never inline `<script>`.
- **Mobile-first (ADR-0010):** the base CSS is the 360 px phone layout; larger screens add to it with `min-width` and container queries, never `max-width` overrides. Design and check every section at 360 and 390 px before 1440 px; touch targets ≥ 44 px, primary actions 48 px; nothing depends on hover.
- Progressive enhancement: every page and form works without JavaScript.
- Settings and secrets come from the environment (`.env.example` lists them). Nothing secret is committed.

## Workflow rules

- Before any multi-step task, present a short written plan in Portuguese and **wait for Antony's explicit approval**.
- One phase item at a time (`PLANNING.md`); update its checkbox and `CHANGELOG.md` when done.
- Branches are short-lived; Conventional Commits; PRs use the template (`docs/workflow-git.md`).
- Run `uv run python scripts/check.py` (or `make check`) before every commit — it runs exactly what CI runs. Coverage must stay ≥ 90%. Use `--fast` while iterating.
- A non-obvious decision gets an ADR (`docs/adr/0000-template.md`).
- Antony must be able to explain every line in an interview: when you write something non-trivial, add a short "how it works" note in the PR description in Portuguese.
- **Claude + Codex (ADR-0007, `docs/codex-workflow.md`):** Claude plans and builds; Codex does the first review pass and critiques large or risky plans (`/plan-review`), always through `scripts/codex/codex_review.py`, which runs `codex exec --sandbox read-only` (Codex itself cannot write); small delegated tasks (`/delegate`) use the plugin `openai/codex-plugin-cc`, because they need to write. Codex's rules are in `AGENTS.md`, which only points back to this file — project rules change here. What Codex writes, Claude reviews, and the other way round. A Codex finding that contradicts an ADR is disputed with the ADR number, not silently accepted. At most 2 review or critique rounds per item, then Antony decides. Never enable the plugin's review gate. Codex scratch files live in `.codex-tmp/` (ignored by git).
- **Save usage (Claude's limit runs out first; Codex has its own):** Claude plans, decides and writes the production code; Codex does the reading and the mechanical work. A question about the code that needs more than about five files or a long output goes to the `investigate` skill (read Codex's report, not the files); the full suite or several apps run through the `run-tests` skill, a single test runs directly; new tests come from Codex (`codex-tests`) unless the plan says otherwise; mechanical edits (docs, CHANGELOG, renames, repetitive changes) go to `/delegate`. Usage is measured: the status line records the plan's 5-hour and 7-day use per prompt, and `uv run python scripts/usage/usage_report.py` shows where the tokens went (`docs/codex-workflow.md`, "Measuring usage"). Do not launch reviewer agents on your own outside `/review` and `/release-check`; use `/clear` between unrelated tasks. Agent models are set in ADR-0007 (Opus only where taste or high-stakes judgement is the work). RTK may be active in Claude Code (`docs/codex-workflow.md`, "RTK"): it condenses the output of `git`, `pytest`, `ruff` and other commands. When you need the full output (a delegated task's whole diff, a truncated traceback), prefix the command with `RTK_DISABLED=1`.
- **Plan format (ADR-0007):** every item plan has these sections, in order: **Goal and acceptance criteria** (verifiable checkboxes, naming the `PLANNING.md` item); **Diagnosis** (bug fixes only: the cause, with file:line for every claim); **Files** (file:line, what changes and why); **Side effects** (for each changed function, model, template or token: who else uses it and what may break; for each new path: which test covers it); **Test plan** (the test that must fail before the change, the existing tests that must keep passing, and who writes the new tests: **Codex** by default through the `codex-tests` skill, Claude when they are a few lines or Codex is out of usage); **What I am most likely wrong about** (one honest paragraph naming the weakest assumption; Codex reads it first). When Antony approves, save the plan (in English) to `.codex-tmp/plan.md`: the code review compares the diff with it.
- **Facts before fixing:** before editing a file to fix a review finding, write down these facts, checked with grep or by reading (not from memory): (1) every file that imports or calls what you will change; (2) the public functions, views or behaviour affected; (3) if the file reads or writes data (facts.yaml, fixtures), the field names and format actually present; (4) the finding quoted verbatim, not your paraphrase. Asking yourself "am I sure?" always answers yes; naming a concrete fact forces a real check.
- **Anti-escalation:** when Codex comes back in a later round with a [CORRECTNESS] finding on an axis already fixed, dismiss it (and log it) unless it names a concrete, different failure mode. This never applies to [AC], [ARCH], [TRUTH] or [SECURITY]: those are never dismissed as escalation or as out of scope.

## Agent team

Builders create; reviewers verify. No agent approves its own work, and any **blocking** reviewer can stop a merge. Review has two layers (ADR-0007): **Codex** does the first pass on every change with the same checklists (`AGENTS.md` maps each area to a checklist skill); the **Claude reviewers** below run only where they add something Codex cannot do here — driving a browser, checking facts, AI guardrails at the end of an item — or when Codex is out of usage.

Builders and their models: the table in the `phase` skill.

**Who reviews what** (which Claude reviewer runs for which change, which ones block a merge, and the mutation check): the table in the `review` skill. A BLOCKER or HIGH finding from Codex blocks the merge exactly like a ★ reviewer.

**How often to review (ADR-0007).** Review **once per `PLANNING.md` item**, on the accumulated diff, not after every edit; while building, `make fast`, pre-commit and CI are enough. Pick the level by risk:

- **Level 0, no AI review:** docs, comments, formatting, renames without behaviour change, or a small visual tweak with no new logic. Copy changes still get ★`fact-checker`.
- **Level 1, light:** a small behaviour change outside the risky areas (security, AI, public endpoints, demos, infrastructure). general Codex pass only, plus the browser reviewers if templates changed.
- **Level 2, full:** a risky area, the end of an item, or before a PR. The table in the `review` skill, in full.

The end-of-item reviewers (`accessibility-reviewer`, `performance-reviewer`, `ai-guardrails-reviewer`) run once per item, never per change.

Skills (`.claude/skills/`), also slash commands: `/investigate`, `/run-tests`, `/codex-tests` (Codex hand-offs, above), `/phase` (plan and split the next item across builders), `/plan-review` (Codex critique of a plan), `/delegate` (small task to Codex, reviewed by Claude), `/review` (calls Codex automatically, then only the Claude reviewers still needed), `/release-check` (full gate before a deploy), `/adr` (write or revise an ADR). Claude starts `review` on its own at the end of each item; `phase`, `delegate` and `release-check` run only when Antony types them.

**Checklist skills.** The reviewers' checklists (security, quality, tests, UI, accessibility, performance, interaction, AI guardrails, dependencies) are skills in `.claude/skills/`. They load while you edit matching files: apply them as you build, so the review has less to find. The reviewer agents preload theirs and Codex reads the same files: one source.

## Commands

```bash
uv sync                          # install Python dependencies
npm ci                           # install the CSS toolchain
npm run dev:css                  # rebuild CSS on change (second terminal)
uv run python manage.py runserver
uv run python scripts/check.py   # every CI gate (make check is a shortcut)
```

## Do not

- Do not invent, round up or imply anything about Antony that is not an approved fact.
- Do not add third-party scripts, fonts, trackers or CDNs (CSP and privacy).
- Do not build a SPA or add React for the portfolio itself (ADR-0001).
- Do not add flashy animation that does not demonstrate a skill; clarity in 10 seconds comes first.
- Do not commit `.env`, databases, `static/dist/`, or anything from nutriapp's private repository.
