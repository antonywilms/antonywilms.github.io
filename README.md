# Portfolio

Source code of Antony's developer portfolio — a Django 6.1 site where every claim is backed by evidence and every page is built to the same standards as a production product.

> **Status:** design phase (F2): the visual direction is in review. The public site launches in December 2026. See [PLANNING.md](PLANNING.md).

## What makes this codebase different

- **A single source of truth for every claim.** Everything the site says about its author lives in [`content/facts.yaml`](content/facts.yaml), with evidence for each entry. The loader rejects claims without evidence and result numbers without a verifiable source, and the site refuses to start with an invalid file ([ADR-0002](docs/adr/0002-facts-single-source-of-truth.md)).
- **Server-rendered, no SPA.** Django templates, with HTMX and Alpine.js planned for the interactive layer on top of Django 6 template partials ([ADR-0001](docs/adr/0001-django-htmx-monolith.md)).
- **Strict by default.** Built-in Content Security Policy with no third-party origins, mypy in strict mode, ≥ 90% test coverage enforced in CI, `check --deploy` with zero warnings.
- **Reviewed by a team of agents.** Builder agents for Claude Code write the changes, and reviewer agents (security, accessibility, performance, responsive QA, fact-checking and more) check each pull request before it merges — see [CLAUDE.md](CLAUDE.md#agent-team).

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

### The résumé PDF

`/resume.pdf` is the résumé page rendered by [WeasyPrint](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html) (ADR-0011), in the static build, the tests and the local preview. WeasyPrint needs Pango, a native library:

- **Linux (and CI):** `sudo apt-get install libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0`.
- **macOS:** `brew install pango`.
- **Windows:** install [MSYS2](https://www.msys2.org/), run `pacman -S mingw-w64-ucrt-x86_64-pango` in its shell, and add `WEASYPRINT_DLL_DIRECTORIES=C:\msys64\ucrt64\bin` to `.env`.

Without Pango the build stops with these instructions; it never skips the PDF.

## Quality checks

```bash
uv run python scripts/check.py   # the CI quality gates: CSS build, prototypes check, ruff,
                                 # mypy, bandit, pip-audit, npm audit, migrations,
                                 # pytest (>= 90%), check --deploy
```

The browser tests (Playwright with axe) and Lighthouse CI run on the built site (ADR-0012). The
full `check.py` includes them once Chromium and the npm tools are installed:

```bash
uv run playwright install chromium            # once
DJANGO_SETTINGS_MODULE=config.settings.static uv run python manage.py build_static --allow-provisional
uv run pytest -m e2e --no-cov                 # browser tests only
uv run python scripts/lighthouse_ci.py        # Lighthouse CI on the gzip-served build
```

Screenshots, axe notes and Lighthouse reports land in `e2e-artifacts/` (CI uploads it).

The secrets scan (gitleaks) runs in CI and in the pre-commit hook. `make check` is a shortcut for the same command where `make` is available.

## Publishing

`.github/workflows/pages.yml` publishes `build/` to GitHub Pages (ADR-0008). It runs the CI
checks (it calls `ci.yml`), asks `scripts/pages_gate.py` whether this run may publish, builds
with `build_static` (no provisional files) and deploys from `main` only. It is switched off
until launch: the gate publishes only when the repository is public, the repository variable
`PUBLISH_SITE` is `true`, and the run is a manual dispatch with `mode: publish` whose
`approved_sha` is the commit `/release-check` approved. Pushes and the weekly schedule publish
only once `PUBLISH_AUTO` is also `true`.

A dispatch with `mode: dry-run` (the default) runs the same checks and build and uploads the
site as the `site-dry-run` artifact, never deployed.

At launch, in GitHub's settings: Pages → Source "GitHub Actions"; Environments →
`github-pages` limited to the `main` branch; branch protection on `main`; then the variables.
The full launch gate is in `PLANNING.md`.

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

Development is AI-assisted with Claude Code. Antony owns the code and decides the architecture: he approves each plan before work starts, non-obvious decisions are recorded as ADRs, and automated checks run before every commit. The agent setup in `.claude/` is part of how quality is enforced.
