# Planning

Roadmap, phases and open decisions. The full plan (positioning, market research, references and risks) is in the "Plano — Portfólio Dev" document on claude.ai; this file is the working copy that agents update.

**Goal:** a portfolio that gets Antony interviews for remote, part-time Python/Django contract work paid in USD — and that is itself proof of senior-level craft.

**Rule of the site:** in 10 seconds a recruiter knows what Antony does, his stack, his availability and how to contact him; in 2 minutes they have used one of his products.

## Timeline (evening pace)

| Phase | Target dates | Exit gate |
| --- | --- | --- |
| F0 Foundation | Oct 26 – Nov 1, 2026 | Repo, CI green, facts.yaml v1, domain and hosting decided, side-work policy checked |
| F1 Research and content | Nov 2 – Nov 8 | `fact-checker` at 100% on all copy |
| F2 Design and prototype | Nov 9 – Dec 6 | `recruiter-persona` passes the 10-second test; direction recorded in ADR-0006 (tests with 3 real people moved to F3, on the final domain) |
| F3 Core build | Dec 7 – Dec 13 | All blocking reviewers green |
| **Launch v1** | **Dec 14** | Site live with case studies; LinkedIn and GitHub updated; applications start |
| F4 Demos and signature features | Dec 14 – Dec 27 | Demos load-tested and secured |
| F5 QA and interview prep | Dec 28 – Jan 8, 2027 | Security audit; Antony can explain every part of the code |
| **Launch v2** | **Jan 11, 2027** | Announcement with demo videos |

## F0 — Foundation

- [x] Django 6.1 project with settings per environment (dev, test, prod) and uv
- [x] `content/facts.yaml` with veracity rules enforced by the loader, a system check and tests
- [x] Agent team (7 builders, 13 reviewers) and slash commands
- [x] CI: ruff, format, mypy strict, bandit, pip-audit, pytest (≥ 90% coverage), `check --deploy`, CSS build
- [x] Tailwind v4 pipeline and scaffold home page rendering facts (drafts visible only locally)
- [x] Create the GitHub repository (private until launch) and push (Antony)
- [x] Turn on branch protection for `main` (Antony, `docs/workflow-git.md`; on 2026-12-06) — GitHub Free only allows it on public repositories, so this moves to launch day, right after the repository goes public
- [x] Review every entry in `content/facts.yaml`, fill the TODOs and approve what is true (Antony) — facts v2 approved; nutriapp stays draft until the partner agrees
- [x] Check the side-work policy (Antony)
- [ ] Agree with the nutriapp partner what can be shown publicly (Antony)
- [x] Domain: none to buy. The site lives at `antonywilms.github.io` (ADR-0008); a custom domain only if a later need appears (Antony, 2026-12-01)
- [x] Decide hosting: GitHub Pages for the site, ADR-0008 (2026-11-21)

## F1 — Research and content

- [x] `research-analyst`: reference matrix (10–15 portfolios) and job-keyword analysis (15–20 postings) — 16 sites and 20 postings in `docs/research/`
- [x] Guided interview with Antony to complete facts.yaml (career, skills, project details, evidence links) — nutriapp details pending the partner's agreement
- [x] `content-writer`: copy for Home, About, Work (QuizLive), Contact, résumé — in `docs/copy/`; nutriapp waits for the partner's agreement
- [x] `fact-checker` pass on all copy

## F2 — Design and prototype

Plan, rules, strategy and research: [docs/visual-identity-plan.md](docs/visual-identity-plan.md). Its phases:

- [x] V.0 — Install the `portfolio-strategist` agent
- [x] V.1 — Research: benchmark of 16 sites, patterns and traps (plan section 11)
- [x] V.2 — Strategy: personas, positioning, message hierarchy, proofs, objections, voice (plan section 6)
- [x] V.3 — Page script and copy from facts; `fact-checker` pass (plan section 7 and `docs/copy/`)
- [x] V.4 — Visual identity: wordmark, palette with measured contrast, type, grid, motion, motif (plan section 8, `docs/design-system.md`)
- [x] V.5 — Three prototypes (Home + one case study each) in `docs/prototypes/visual-identity/`
- [x] V.6 — Review and choice: reviewers, `recruiter-persona` 10 s / 30 s / 2 min test, prototype round 2 (one combined direction), ADR-0006. The tests with 3 real people and Safari move to F3, on the final domain (Antony, 2026-11-18)
- [x] V.7 — Build the chosen direction in Django (part of F3). **Direction C, "Blueprint to Product"** (ADR-0010, chosen by Antony on 2026-11-22), mobile-first; reference in `docs/design/direction-c/`
  - [x] Part 1a — base layout (header, footer) and Home with the replay's final state rendered on the server, from the copy layer (ADR-0009); availability fact revised (D11, 2026-11-21). Built in the combined direction (ADR-0006); the layout and the copy layer stay as the foundation
  - [x] Part 1b — the replay script (play, pause, step, live region), built in the combined direction and parked (git stash on `feat/home-replay`); absorbed by item 6, whose replays run on its engine
  - [x] Item 1 — Direction C recorded: ADR-0010, the handoff and reference in `docs/design/direction-c/`, the new facts merged (three approved, five drafts), provisional logos in `static/img/logos/` (the static build refuses them and fails closed on an unreadable registry)
  - [x] Item 2 — Tokens and base components: colours, radii, shadows, pills, chips, logo tile, card, navy band with the grid, stats strip; contrast measured; `docs/design-system.md` rewritten; the V.5/V.6 prototypes frozen
  - [x] Item 3 — Hero and the drawing sheet: the CSS-only loop in a size container, the CSS-only pause toggle (a checkbox, no JavaScript), reduced motion
  - [x] Item 4 — Experience: the two-lane timeline from fact dates and the cards with logos; the MBA focus card
  - [x] Item 5 — Skills, contact and footer
  - [x] Item 6 — Selected work with the two replays: QuizLive first (part 1b's engine), nutriapp after the partner agrees (D7). 6a (#9) and 6b built; nutriapp's panel shows only in the local preview until every nutriapp fact is approved (D7)
  - [x] Item 7 — Responsive QA at 360/390/768/1040/1440, axe, Lighthouse, `build_static` and the CSP `<meta>`; then `/resume` and the QuizLive case study
    - [x] 7a — QA of the published Home (`docs/qa/v7-item7a/`). The performance budget moves to F3, to be measured once the site is on GitHub Pages (Antony, 2026-12-01)
    - [x] 7b — `/resume`
      - [x] 7b1 — the HTML page and its print style
      - [x] 7b2 — the PDF with WeasyPrint, in `build_static` and CI
    - [x] 7c — the QuizLive case study
    - [x] 7d — the nutriapp case study (ADR-0002 amendment): 7d-2, the page and its publication rule, built with synthetic content (done); 7d-1, the facts and the page's words, approved by Antony with the business partner's agreement (done, 2026-12-04); 7d-3, screenshots of the real app with invented data, a highlight and a grid of four (done, 2026-12-04)

## F3 — Core build

- [x] QuizLive's facts reflect its tests: QuizLive gained 99 tests in November (its step 13d); `quizlive-how-built` and `quizlive-next` rewritten from a dated run, the timer bug the tests found added as `quizlive-tests-timer-bug` (Antony, 2026-12-01). Re-measure the count whenever QuizLive's tests change
- [ ] Apps: `work` (case studies), `engineering`; pages Home, Work, About, Résumé (HTML + PDF via WeasyPrint), Contact (rate-limited, bot-protected)
- [ ] Keyboard navigation (the theme toggle and the ⌘K palette are not in v1: plan decisions D5 and D13)
- [x] Playwright (accessibility with axe, layout, interaction; screenshots for review) and Lighthouse CI in the pipeline (ADR-0012, 2026-12-01). Their first run found the Home scrolling sideways at 320 px (fixed)
- [x] Pin every GitHub Action (first- and third-party) to a commit SHA with its version as a comment, bumped by Dependabot after a seven-day cooldown; a test enforces it (2026-12-01)
- [x] Static build: `manage.py build_static` with tests (ADR-0008)
- [x] Official logos (D17): Electrolux Group, Volvo Group, UFPR, BME and FGV from each organisation's own site, recorded in `static/img/logos/README.md`; the publishing build no longer refuses them (Antony, 2026-12-01)
- [x] History scan and rewrite, then the clean history pushed to the new repository `antonywilms.github.io` (Antony pushed on 2026-11-21; it stays private until the Pages item makes it public; the old `portfolio` repository stays private)
- [x] GitHub Actions: CI, `build_static` and publication to GitHub Pages from `main`; a weekly scheduled build. `pages.yml` lands switched off behind `scripts/pages_gate.py`; it publishes only through the launch gate below (2026-12-01)
- [ ] Home performance budget (from V.7 item 7a): Lighthouse mobile performance on the Home is 90–100 locally (median 93, under 95), from the page's first layout; profile it on GitHub Pages and on a real phone, then fix or record the cause. On GitHub Pages (2026-12-06): Home 95–99, nutriapp 95–100 (total blocking time 90–260 ms between runs, LCP 1.0–1.4 s, CLS 0); the real phone is still to do
- [x] Make `antonywilms/cs50-final-projects` public (evidence for approved facts) (Antony, 2026-12-01)
- [ ] Update LinkedIn to match the site (Antony): job title and English level done (2026-12-01); Volvo teams in Sweden and Mexico to do. LinkedIn keeps only the latest title per employer, by choice
- [ ] Known gaps from ADR-0006: fonts on Android without Arial (metric-matched fallback), and the replay's live region and scrollable log with a real screen reader
- [ ] On the published site (`antonywilms.github.io`): 10-second test with 3 real people (a developer, a recruiter or hiring manager, a non-native English speaker) and Safari on a real iPhone and Mac; headline A, B or C decided from them (plan decision D2)
- [x] `/work/nutriapp/` Lighthouse performance 0.74–0.76 (a warning): diagnosed as measurement noise, not the page (2026-12-04). Measured alone the page scores 0.99–1.0 (blocking 0–140 ms) with the system Chrome, with Playwright's Chromium and through `scripts/lighthouse_ci.py`. The low runs came inside the full check, right after the browser tests and beside reviewers running in parallel: Lighthouse multiplies the CPU time it observes by 4, so a busy machine shows as one long "unattributable" task. Home swings the same way (0.92–0.98). The figure that counts is the published site's, measured at launch
- [x] Pre-launch fixes from the recruiter review (recruiter-persona, 2026-12-04), in three PRs:
  - [x] PR 1, copy, links and README: "Python/Django" in Home's eyebrow; "mechanical" product development in the 2011 tile (the hero line kept as it was, Antony); no coding assistant named anywhere on the site (Antony's exception to the visual-identity plan's rule 4; the repositories say how the code is built); nutriapp's 5,386 tests in place of the Electrolux hero tile; GitHub in Contact and on both case studies; QuizLive's "View the code" (repository public); README rewritten for visitors
  - [x] PR 2, the replay: the recording timeline eases in and out with no jump at its end; QuizLive's countdown ring glides (added by Antony); the replays no longer open on empty panels
  - [x] PR 3, code comments without internal planning ids (`test_comments.py` keeps them out)
- [ ] Antony's notes after the pre-launch fixes (2026-12-05), in two PRs:
  - [x] PR A, nutriapp's screens open full size in a dialog on the page (close button, Escape, a tap outside; focus back on the screen), the plain link without script
  - [x] PR B, the software lane as one bar, "Software development", 2022 to now (Antony's redesign after the first review); a list of the bars on a phone; nutriapp in the software card
- [x] Launch gate (ADR-0008 amendment), in order:
  - [x] D7 settled with the nutriapp partner: Antony and the partner approved what the site shows (2026-12-02 to 2026-12-05); nutriapp's own code stays in its private repository
  - [x] Before the visibility changes: a full-history gitleaks scan (95 commits, PR refs included: no leak); the private term list over the history (one false positive, a currency sign in ADR-0007); no PR comments; Actions logs and artifacts reviewed (2026-12-06; the repository went public the same morning, before the scan finished, and nothing was found)
  - [x] All five logos `official`; `build_static` without `--allow-provisional` passes; `SITE_LINKS` set (email, GitHub, repository; no booking link in v1, by choice)
  - [x] `/release-check` passes (2026-12-06): approved commit `251f02286ce41114880451a2dae5cad83393b715`
  - [x] Repository public; Pages source "GitHub Actions"; `github-pages` environment limited to `main`; branch protection on `main` (PR, `checks`, strict, no force push or deletion); variable `PUBLISH_SITE=true` at repository level
  - [x] Dispatched `Pages` with `mode: publish` and `approved_sha` = 251f022; the served site checked (every page and the PDF 200, an unknown path 404, the CSP meta, no console error or CSP violation with or without JavaScript, no dead internal link, gzip, HSTS)
  - [ ] Decide `PUBLISH_AUTO` (pushes and the weekly build publish on their own) and record how each later revision meets the release gate. Unset for now: each revision is published by a dispatch with the SHA `/release-check` approved
- [x] `/release-check` → Launch v1 (2026-12-06, tag `v1.0.0`)

## F4 — Demos and signature features

The site stays static (ADR-0008); the live demos and the assistant run on separate hosting, decided before F4.

- [ ] QuizLive live demo (Channels + Redis, join by PIN, live leaderboard)
- [ ] nutriapp sandbox (synthetic data, daily reset, AI budget cap) — only after the partner agrees
- [ ] Interactive architecture diagrams in case studies
- [ ] `/engineering` live metrics page
- [ ] "Ask about my work" assistant grounded in facts.yaml (`ai-guardrails-reviewer`)

## F5 — QA and interview prep

- [ ] Load test of the demos; full security audit
- [ ] Antony walks through each module and records how it works; mock interview
- [ ] Demo videos (60–90 s each) → Launch v2

## Open decisions (Antony)

| Decision | Options | Status |
| --- | --- | --- |
| Domain name | e.g. `<name>.dev` | **Decided** — none for now: `antonywilms.github.io` (Antony, 2026-12-01; ADR-0008) |
| Hosting | GitHub Pages for the site; demos elsewhere in v2 | **Decided** — ADR-0008 (site at `antonywilms.github.io`, no custom domain for now); demo hosting open |
| nutriapp exposure | Case study only / + screenshots / + sandbox | Talk to partner |
| Internal Electrolux projects | Leave out / generic mention with permission | **Generic mention** (Antony, 2026-11-22): "internal tools at his engineering job", no name, data, format, image or figure (ADR-0010) |
| Code licence | All rights reserved (default) / MIT for code only | Open |
| Launch in two waves | v1 Dec 14 + v2 Jan 11 vs. single launch | Recommended two waves; v1 moved to Dec 14 (plan decision D1) |

## Decisions log

| ADR | Decision |
| --- | --- |
| [0001](docs/adr/0001-django-htmx-monolith.md) | Django 6.1 monolith with HTMX, Alpine.js and Tailwind v4 — no SPA |
| [0002](docs/adr/0002-facts-single-source-of-truth.md) | `content/facts.yaml` is the single source of truth for every claim |
| [0003](docs/adr/0003-english-only.md) | Site and repository in English only |
| [0004](docs/adr/0004-uv-for-python-dependencies.md) | uv for Python version and dependency management |
| [0005](docs/adr/0005-hosting-vps-docker-compose.md) | Hosting on one VPS with Docker Compose and Caddy (never accepted; superseded by 0008) |
| [0006](docs/adr/0006-visual-identity.md) | Visual identity: the combined direction, tokens, IBM Plex as AW Sans and AW Mono, no icons (superseded in part by 0010; fonts and measurement stay) |
| [0007](docs/adr/0007-claude-codex-cross-review.md) | Codex does the first review pass, critiques risky plans and takes small delegated tasks; Claude reviewers become the second layer; Opus only for taste and high-stakes judgement (30-day trial) |
| [0008](docs/adr/0008-static-build-github-pages.md) | Static build with Django, hosted on GitHub Pages at `antonywilms.github.io` |
| [0009](docs/adr/0009-copy-layer.md) | A copy layer in `content/copy/` between the facts and the templates: every sentence cites its facts; values that change with the facts are read from them |
| [0010](docs/adr/0010-visual-direction-c.md) | Visual direction C, "Blueprint to Product": navy blueprint hero with the drawing → code → product loop, large radii, logos on the experience cards, mobile-first; About and Contact absorbed into Home |
