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
- SQLite in development, PostgreSQL in production. Redis + Django Channels for the real-time demo (F4).
- Django's built-in CSP middleware; no third-party origins (fonts, scripts and styles are self-hosted).
- Hosting: a small VPS with Docker Compose and Caddy, serving the portfolio and the demos (decision pending — `PLANNING.md`).

## Layout

```
apps/            Django apps, one per domain (core now; work, lab, ask, engineering later)
config/          settings package (base, dev, test, prod), urls, wsgi/asgi
content/         facts.yaml — the single source of truth for every claim
templates/       base.html, partials/, components/ (from F2), one folder per app
assets/css/      Tailwind entry point and tokens
docs/adr/        Architecture Decision Records
.claude/agents/  builder and reviewer agents
```

## Conventions

- **Truth first (ADR-0002).** Every statement about Antony comes from `content/facts.yaml` through `apps.core.facts`. Never hardcode biography, skills, metrics or project claims in a template, view or test fixture. New claims start as `status: draft`; only Antony approves them. A claim with a result number needs `measurement`, `link` or `document` evidence.
- Nothing internal to Electrolux (Antony's employer), no real patient or client data, anywhere — fixtures and demos are synthetic.
- nutriapp is a commercial product with a business partner: its code stays private; only what Antony and his partner approve is shown.
- Business logic in `services.py`; views stay thin. Type hints everywhere (mypy strict).
- Every page extends `templates/base.html`. Colours, type, radii and motion only in `assets/css/input.css` tokens — never literals in templates, never `style=""`, never inline `<script>`.
- Progressive enhancement: every page and form works without JavaScript.
- Settings and secrets come from the environment (`.env.example` lists them). Nothing secret is committed.

## Workflow rules

- Before any multi-step task, present a short written plan in Portuguese and **wait for Antony's explicit approval**.
- One phase item at a time (`PLANNING.md`); update its checkbox and `CHANGELOG.md` when done.
- Branches are short-lived; Conventional Commits; PRs use the template (`docs/workflow-git.md`).
- Run `uv run python scripts/check.py` (or `make check`) before every commit — it runs exactly what CI runs. Coverage must stay ≥ 90%. Use `--fast` while iterating.
- A non-obvious decision gets an ADR (`docs/adr/0000-template.md`).
- Antony must be able to explain every line in an interview: when you write something non-trivial, add a short "how it works" note in the PR description in Portuguese.

## Agent team

Builders create; reviewers verify. No agent approves its own work, and any **blocking** reviewer can stop a merge.

| Builder | Owns |
| --- | --- |
| `research-analyst` | Reference portfolios, job-posting keywords, sourced recommendations |
| `content-writer` | All English copy, case studies, résumé — only from facts.yaml |
| `design-system-architect` | Tokens, type, colour, motion, component library |
| `backend-engineer` | Django apps, models, admin, API, tasks |
| `frontend-interaction-engineer` | HTMX, Alpine, ⌘K, tabs, dialogs, diagrams, motion |
| `realtime-demos-engineer` | QuizLive live demo, nutriapp sandbox |
| `devops-engineer` | CI/CD, Docker, VPS, backups, monitoring, /engineering data |

### Who reviews what

| Change touches | Reviewers (★ = blocks merge) |
| --- | --- |
| Python (views, models, services, settings) | ★`quality-reviewer`, ★`test-guardian`, ★`security-reviewer` |
| Templates, CSS | ★`accessibility-reviewer`, ★`responsive-visual-qa`, `ui-consistency-reviewer`, ★`performance-reviewer` |
| Interactive behaviour (JS, HTMX, demos) | ★`interaction-qa`, ★`accessibility-reviewer`, ★`performance-reviewer` |
| Content or `content/facts.yaml` | ★`fact-checker` |
| AI (`apps/ask`, prompts, provider) | ★`ai-guardrails-reviewer`, ★`security-reviewer` |
| Dependencies | `dependency-auditor` |
| Infrastructure, CI, Docker | ★`security-reviewer` |
| End of phase F2, F3, F4 and launch | `recruiter-persona` (also with 3–5 real people) |
| Any deploy to production | ★`release-readiness` |

Slash commands: `/phase` (plan and split the next item across builders), `/review` (run the right reviewers in parallel), `/release-check` (full gate before a deploy).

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
