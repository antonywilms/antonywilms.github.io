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

### Changed

- `profile.availability` now states the weekday hours in Brasília time and the weekly capacity (plan decision D11) instead of "overlapping US afternoons".
- Launch v1 moved from Dec 7 to Dec 14 (plan decision D1); phase dates in `PLANNING.md` follow.
- The `fact-checker` no longer requires copy to mention AI assistance, but still forbids any claim that implies unassisted work.
- The production-mode view test uses its own facts file instead of assuming every real fact is a draft.
- The facts loader refuses any key it does not read, at every level of `content/facts.yaml`, and any value that is not plain text where text is expected, so unrendered content or a misspelt key stops the site from starting instead of being ignored.

### Removed

- The `internal` section of `content/facts.yaml`: the repository becomes public at launch, so private context now lives outside it; the loader refuses the section and a test refuses hidden entries in the real file.
