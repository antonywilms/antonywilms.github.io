# ADR-0012: Browser tests and Lighthouse CI on the published build

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

The site's promises that matter most to a reader happen in a browser: it works without
JavaScript, it reflows to a 320 px phone, every control is large enough to touch, the replays
never shift the page, and the Content Security Policy refuses anything inline (ADR-0001,
ADR-0008, ADR-0010). Until now these were checked by hand at the end of each V.7 item, from
scripts kept outside the repository (docs/qa). Nothing stopped a later change from breaking
them, and one did: the official logos (PR #19) made the Home scroll sideways at 320 px, which
the first run of these tests found.

## Decision

A `browser` job in `ci.yml` builds the site as the quality gate does, serves `build/` the way
GitHub Pages does (`scripts/serve_build.py`: gzip, 404.html with status 404, loopback only, no
path outside the root), and runs:

1. **Playwright for Python** (`pytest-playwright`), marked `e2e` and excluded from the default
   `pytest` run: axe-core (WCAG 2.2 A/AA and best practice, 0 violations; "incomplete" results
   saved for a person), no horizontal scroll from 320 to 1440 px, touch targets of 44 × 44 px
   (48 px high for a primary action), no console error, no uncaught exception, no CSP
   violation, the replays (Step, Play/Pause, reduced motion, one height in every state, the
   final state without JavaScript), the skip link and the hero's CSS-only pause.
2. **Lighthouse CI** (`@lhci/cli`, mobile, 3 runs per page, the median run), run by
   `scripts/lighthouse_ci.py`, which serves the build, asks each measured page for gzip on the very
   server Lighthouse will use and stops before the first run if one is uncompressed: accessibility,
   best practices and SEO must be 100; transferred bytes at most 200 KB in total, 20 KB of
   script and 100 KB of fonts; performance below 95 is a warning. Reports stay in the Actions
   artifact (`target: filesystem`), never in Lighthouse's temporary public storage.

`scripts/check.py` runs both when Chromium and the npm tools are installed; `--fast` skips them.
Because `pages.yml` calls `ci.yml`, nothing publishes unless this job passes.

## Alternatives considered

- **Playwright for Node** — the reference runner, but a second test runner and language; the
  Python one shares pytest, fixtures and the project's language. axe-core is injected from npm
  either way, and Lighthouse CI exists only for Node.
- **Pixel-snapshot comparison** — catches any visual change, but depends on fonts and OS
  rendering and raises false alarms in CI. The layout rules above catch the defects V.7 had;
  full-page screenshots go to the artifact for a person to look at.
- **Performance as an error** — the Home's local median is 93, and CI machines vary more. A gate
  that fails on noise gets ignored. It stays a warning until the production measurement (F3)
  decides.

## Consequences

- Each pull request waits a few more minutes (the browser download and twelve Lighthouse runs),
  in parallel with the `checks` job.
- New dev dependencies: `playwright`, `pytest-playwright`, `axe-core`, `@lhci/cli`; Chromium comes
  from `playwright install`, its version tied to `playwright`. `@lhci/cli` alone brings about 340
  npm packages (Lighthouse, puppeteer-core, a small Express server): accepted, since none of it
  ships in the site and it runs only in CI and the local check, where `npm audit` gates it; the
  alternative, a separate install only in CI, would put the tool outside the lock file. Lighthouse's
  own error reporting is turned off in `lighthouserc.json` (`enableErrorReporting: false`).
- A new interactive behaviour gets its browser test in `apps/core/tests/e2e/`.
- Lazy images the browser fetches count towards Lighthouse's byte budget; `build_static` keeps
  its own ADR-0008 budget, which leaves lazy images out.
