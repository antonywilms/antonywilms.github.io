# Portfolio

Source code of Antony's developer portfolio — a Django 6.1 site where every claim is backed by evidence and every page is built to the same standards as a production product.

> **Status:** foundation phase (F0). The public site launches in December 2026. See [PLANNING.md](PLANNING.md).

## What makes this codebase different

- **A single source of truth for every claim.** Everything the site says about its author lives in [`content/facts.yaml`](content/facts.yaml), with evidence for each entry. The loader rejects claims without evidence and result numbers without a verifiable source, and the site refuses to start with an invalid file ([ADR-0002](docs/adr/0002-facts-single-source-of-truth.md)).
- **Server-rendered, no SPA.** Django templates, with HTMX and Alpine.js planned for the interactive layer on top of Django 6 template partials ([ADR-0001](docs/adr/0001-django-htmx-monolith.md)).
- **Strict by default.** Built-in Content Security Policy with no third-party origins, mypy in strict mode, ≥ 90% test coverage enforced in CI, `check --deploy` with zero warnings.
- **Reviewed by a team of agents.** Builder and reviewer agents for Claude Code (security, accessibility, performance, responsive QA, fact-checking and more) gate every change — see [CLAUDE.md](CLAUDE.md#agent-team).

## Stack

Python 3.14 · Django 6.1 · Tailwind CSS v4 · PostgreSQL · uv · pytest · GitHub Actions — HTMX and Alpine.js arrive with the interactive features (phase F3).

## Run it locally

Requirements: [uv](https://docs.astral.sh/uv/) and Node.js 22+.

```bash
uv sync
npm ci
npm run build:css
uv run python manage.py migrate
uv run python manage.py runserver
```

Open http://127.0.0.1:8000. In development, facts that are still drafts are shown with a "draft" badge; production renders approved facts only.

## Quality checks

```bash
uv run python scripts/check.py   # everything CI runs: CSS build, ruff, mypy, bandit,
                                 # pip-audit, migrations, pytest (>= 90%), check --deploy
```

`make check` is a shortcut for the same command where `make` is available.

## Project layout

```
apps/core/        facts loader, system checks, home page, health check
config/settings/  base, dev, test and prod settings
content/          facts.yaml
docs/adr/         architecture decision records
templates/        base layout and partials
assets/css/       Tailwind entry point and design tokens
.claude/          agents, hooks and slash commands for Claude Code
```

## How it is built

Development is AI-assisted with Claude Code. Antony defines the architecture, reviews every change and owns the code; the agent setup in `.claude/` is part of how quality is enforced.
