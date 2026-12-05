# antonywilms.github.io

The source of [antonywilms.github.io](https://antonywilms.github.io), the portfolio of Antony Wilms, a full-stack Python/Django developer. The site is itself a portfolio piece: a Django 6.1 project that renders every page ahead of time and publishes them to GitHub Pages.

![The portfolio's home page](docs/img/readme-home.webp)

## What to read first

- **On the site:** the two case studies, [QuizLive](https://antonywilms.github.io/work/quizlive/) (real-time quizzes over WebSockets; [its code is public](https://github.com/antonywilms/quizlive)) and [nutriapp](https://antonywilms.github.io/work/nutriapp/) (a practice-management SaaS with AI that only proposes).
- **In the code:**
  - [`content/facts.yaml`](content/facts.yaml) and [`apps/core/facts.py`](apps/core/facts.py): every claim the site makes about its author is a fact with evidence; the loader rejects a claim without it, and a draft never reaches the published site ([ADR-0002](docs/adr/0002-facts-single-source-of-truth.md)).
  - [`apps/core/static_build.py`](apps/core/static_build.py): the static build. It renders every page, checks links, weight and the Content Security Policy, renders the résumé PDF, and leaves out of the published site any nutriapp screenshot no page shows ([ADR-0008](docs/adr/0008-static-build-github-pages.md)).
  - [`static/js/replay.js`](static/js/replay.js): the replays on the home page, a small engine that steps through states the server computes; every page works without JavaScript.
  - [`docs/adr/`](docs/adr/): the decisions and their trade-offs.

## Stack

Python 3.14 · Django 6.1 · Tailwind CSS v4 · uv · pytest and Playwright · Lighthouse CI · GitHub Actions and Pages. Server-rendered templates with a little vanilla JavaScript; no third-party origins (fonts, scripts and styles are self-hosted).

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

## How it is built

Development is AI-assisted with Claude Code; Antony owns the code and decides the architecture. He approves each plan before work starts, and non-obvious decisions are recorded as ADRs. The full quality checks (`scripts/check.py`: tests, browser tests, Lighthouse and more) run before each commit and in CI; the pre-commit hooks run formatting, linting and the secrets scan. [`CLAUDE.md`](CLAUDE.md) holds the project's rules.

## Project layout

```
apps/core/        facts, page copy, home and résumé, the static build, the replays' states
apps/work/        the case studies
config/settings/  base, dev, test, static and prod settings
content/          facts.yaml and the page copy (copy/*.yaml)
docs/             ADRs, page scripts, design system
templates/        pages, components and partials
assets/css/       Tailwind entry point and design tokens
static/           fonts, images and replay.js
scripts/          check.py, the build server, Lighthouse CI
```
