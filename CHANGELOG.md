# Changelog

All notable changes are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Django 6.1 project managed with uv; settings split into base, dev, test and prod.
- `content/facts.yaml` as the single source of truth, with a validating loader, a start-up system check and tests (ADR-0002).
- Scaffold home page rendering facts, with draft badges in development only.
- Built-in Content Security Policy and security headers; `/healthz` endpoint.
- Tailwind CSS v4 build with provisional light and dark tokens.
- Claude Code setup: 7 builder agents, 13 reviewer agents, lint-on-save hook, `/phase`, `/review` and `/release-check` commands.
- CI: ruff, format check, mypy strict, bandit, pip-audit, pytest (≥ 90% coverage), `check --deploy`, CSS build.
- ADRs 0001–0004 accepted, 0005 proposed.
- Private GitHub repository with CI on every push; pre-commit hooks (ruff, gitleaks, file hygiene) verified on Windows.
- `content/facts.yaml` v2: career, education, CS50 certificates, skills, languages and QuizLive, approved by Antony; nutriapp kept as draft until the partner agrees.
- Visual-identity plan for phase F2 (`docs/visual-identity-plan.md`) and the `portfolio-strategist` agent.
- V.1 research in `docs/research/`: 16 reference sites with measured page weight and mobile LCP, 20 job postings with a keyword ranking and a gap table against approved facts; findings consolidated in section 11 of the plan.
- V.2 strategy in section 6 of the plan: the direct buyer as first reader, positioning and message hierarchy tied to fact ids, proofs, objections and voice; decisions D1–D14 recorded in section 14.
- Three facts about how this repository is built, approved by Antony: the CI pipeline, the pull-request workflow and the AI-assisted workflow.
- V.3 page script in section 7 of the plan and the copy for Home, the QuizLive case study, About, Contact and the résumé in `docs/copy/`, each sentence tied to a fact id; the home replay uses invented quiz content.
- Six facts about the 2026 QuizLive rebuild (role, game state in PostgreSQL, two trade-offs, how it was built, next steps), written from its repository and approved by Antony; the case-study copy cites them.
- V.4 visual identity base: colour, type, spacing and motion tokens in `assets/css/input.css` for light and dark; self-hosted subsets of IBM Plex Sans and IBM Plex Mono with metric-matched fallbacks; an SVG monogram and favicon; `docs/design-system.md` with the contrast table (32 pairs, both themes) and a static specimen page with screenshots; section 8 of the plan rewritten as the decided brief.
- V.5 prototypes in `docs/prototypes/visual-identity/`: three directions (drawing sheet, reduced product console, editorial), each with the home page and the QuizLive case study, rendered by a generator that only accepts reviewed copy backed by approved facts; a scripted replay with invented players; measurements and screenshots in the folder's README. The generator's guarantees are tested in pytest and its `--check` runs in `scripts/check.py` and CI.
- ADR-0006 (visual identity): the combined direction, the tokens, IBM Plex as AW Sans and AW Mono under the OFL, no icons; V.6 is closed, and the tests with three real people and Safari move to F3 on the final domain.
- Social card (1200 × 630) and favicon fallbacks (ICO 16/32/48, PNG 32, 180, 192 and 512), generated from the tokens and the approved `profile` facts by `docs/design-system/raster-assets.mjs`; V.7 adds the tags that use them.
- `manage.py build_static` (ADR-0008): renders every published route and a `404.html` with Django's test client under `config.settings.static` (approved facts only), collects hashed static files into `build/`, writes the Content Security Policy as a `<meta>` tag and fails on a non-200 route, a broken internal link or resource, a page over 200 KB compressed (HTML plus the CSS, JS, fonts and non-lazy images it loads), an unclassified URL pattern, or any `testserver` in the output. Lazy images are outside the page budget but limited to 150 KB each. Run by `scripts/check.py` and CI.
- V.7 part 1a: the base layout and the Home page in Django, in the combined direction (ADR-0006). Header with the wordmark and four text links, footer as a title block with the build date from `manage.py build_static`; the hero, the QuizLive replay panel in its final state (question 3 revealed, final leaderboard, the 29-message server log as a keyboard-scrollable region), Work, How I work, Background and Work with me. Works without JavaScript; no inline script or style. Destinations not decided yet (email, booking, GitHub, About, Résumé, the case study) render as dashed placeholders, never as links. Home weighs 93.9 KB gzip with fonts and portrait (budget 200 KB).
- ADR-0009 and `content/copy/`: a copy layer between the facts and the templates (`apps.core.page_copy`). Every sentence cites its facts and renders only when all of them may be shown; the weekly hours, the UTC offset and the location are read from the facts when the page renders; a sentence must cite the fact behind each placeholder, and every other number it says must be a whole number of a cited fact; evidence links come only from approved, public facts with an https URL that has a host; a test checks each sentence word for word against `docs/copy/home.md`; system checks `core.E003` and `core.E004`.
- `apps.core.availability`: one parser for `profile.availability`, shared by the site and the prototypes' build.

### Changed

- `profile.availability` revised and approved by Antony: Monday to Friday, 18:00–00:00, and Saturdays, 07:00–12:00, Brasília time (UTC-3), up to 25 hours a week (was weekdays only, up to 20 hours). Home now shows "Remote contract work · up to 25 h a week" and the UTC offset beside the location, without clock hours and without "part-time" wording; the clock hours move to Contact, in the reader's time zone in a later item. The ET/PT conversion is retired from Home, Contact, the résumé and the prototypes (plan decision D11; ADR-0008 amended).
- The repository moved to `antonywilms/antonywilms.github.io` with a rewritten history (ADR-0008, decision 3): checked for private text across every blob, path, message and identity, with gitleaks, and with a tip tree identical to the old `main`; PR numbers were dropped from commit messages because they pointed to the old repository. The evidence of `skills-code-ownership` points to the new repository.
- `@tailwindcss/cli` aligned with `tailwindcss` at 4.3.5 (the CLI was left at 4.3.3); the prototype CSS rebuilt.
- Hosting decided (ADR-0008): Django generates the site ahead of time and GitHub Pages serves it at `antonywilms.github.io`, from a new public repository with a clean history; ADR-0005 (VPS) is superseded. The plan gains rule 11 (a generated site, no server); the real QuizLive demo and the AI assistant move to v2, hosted elsewhere.
- Employer logos allowed on the career timeline only (plan decision D17, ADR-0006), for Volvo Group and Electrolux Group; the `fact-checker` and `ui-consistency-reviewer` check its rules.
- Codex review and plan critique run through `scripts/codex/codex_review.py` in a read-only sandbox Codex enforces, with a fixed four-gate prompt (`docs/codex/review-prompt.md`), the approved plan and a round history; new `scripts/codex/mutation_check.py` checks that new tests fail against the old code; plans gain "Side effects" and "What I am most likely wrong about"; optional RTK for Claude Code (ADR-0007, revision 2).
- Review in two layers (ADR-0007): Codex, through the `openai/codex-plugin-cc` plugin, does the first pass on every change with the reviewer agents' checklists; Claude reviewers run for browser checks, fact-checking, AI guardrails and when Codex is unavailable. New `AGENTS.md`, `docs/codex-workflow.md`, `/plan-review` and `/delegate`; `/review`, `/release-check` and `/phase` updated. Agent models rebalanced: Opus only for the content writer, design system architect, strategist, recruiter persona and AI guardrails reviewer; Haiku for the dependency auditor; Sonnet for the rest.
- V.6 prototype round 2: one combined direction in `docs/prototypes/visual-identity/combined/` (Home and the QuizLive case study), with B's hero made lighter, B's panel with the host drawn as a laptop and the player as a phone, A's sections below and the CS50 row in Work. New tokens `--color-correct-fill`, `--color-correct-on` and `--color-choice`, measured in both themes. The player pane follows Kofi, so it shows a right and a wrong answer; the player's choice keeps the words "Your answer" after the reveal. The portrait (192 px WebP, no metadata) sits beside the name with empty alt text. Copy: "Remote contract work" opens the availability line instead of the location line; the "How I work" process sentences name this site; the case study's Limits add that the replay screens are redrawn, not QuizLive's own interface. Plan decisions D3 (photo on Home and About), D15 (no icons) and D16 (combined direction) recorded.
- New fact `skills-code-ownership`, approved by Antony: he owns this portfolio's code and decides its architecture. The README states it between the AI-assisted sentence and the workflow steps; it still does not say he reviews every change.
- README: the status is the design phase (F2), not F0; the AI-assisted workflow is described in the words of the approved `skills-ai-assisted-workflow` fact, replacing a sentence no fact backed; builder and reviewer agents are told apart; the quality-check list matches `scripts/check.py`.
- V.6 copy round 2 (`docs/copy/`, prototype `copy.yaml`):
  - English level next to availability; a one-line bridge to the replay.
  - Device labels on the replay panes; the replay quiz now asks about Python and the web instead of geography, with the same scoring; the quiz title and redundant captions are removed.
  - "How I work" opens with the process; the hours appear once.
  - "No React" states its cost from ADR-0001; one repeated sentence is removed.
  - QuizLive is called a real-time quiz app, never "live", next to the simulated replay.
  - New `docs/copy/work-cs50.md` and a CS50 row for the Home Work section.
  - `quizlive-state-in-postgres` is reworded (polling multiplied database reads, not writes) and approved again by Antony.
  - `education-cs50-final-projects` names the course of each final project, approved by Antony; the CS50 page lists them by course.
- Tailwind no longer scans test files (`@source not "../../apps/*/tests"`): words in test prose such as "table" or "hidden" had been shipping as utility classes that no template uses.
- The npm audit gate runs through `scripts/npm_audit.py` in CI and `scripts/check.py`. It still fails on any advisory, except those listed in `scripts/npm-audit-allowlist.toml`, each with a reason and a review date at most 30 days ahead. It also fails once that date passes and when a listed advisory is no longer reported. The first entry is GHSA-fc5q-39xc-vjpf (picomatch ReDoS, build-time only, no patched release), which was failing every pull request. On 2026-11-18 npm audit stopped reporting it, so the gate asked for its removal and the entry was deleted; the allowlist is empty.
- The QuizLive stack no longer names HTMX and Alpine.js, which it does not use, and gains DaisyUI. `skills-frontend` drops HTMX until a repository uses it and cites a private repository for Alpine.js. The copy describes this site as using HTMX and Alpine.js only once it ships an interaction built with them.
- `quizlive-what` now says the questions, the remaining time and the leaderboard reach every screen over WebSockets; the countdown itself is drawn by the browser.
- Headlines B and C approved as prototype variants; the Domain Manager title is limited to About and the résumé.
- `content-writer` agent instructions aligned with the approved strategy (no years of software experience, AI assistance in the words of the facts, the partner is never named).
- `profile.availability` now states the weekday hours in Brasília time and the weekly capacity (plan decision D11) instead of "overlapping US afternoons".
- Launch v1 moved from Dec 7 to Dec 14 (plan decision D1); phase dates in `PLANNING.md` follow.
- The `fact-checker` no longer requires copy to mention AI assistance, but still forbids any claim that implies unassisted work.
- The production-mode view test uses its own facts file instead of assuming every real fact is a draft.
- The facts loader refuses any key it does not read, at every level of `content/facts.yaml`, and any value that is not plain text where text is expected, so unrendered content or a misspelt key stops the site from starting instead of being ignored.

### Removed

- The `internal` section of `content/facts.yaml`: the repository becomes public at launch, so private context now lives outside it; the loader refuses the section and a test refuses hidden entries in the real file.
