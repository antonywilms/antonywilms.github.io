# ADR-0008: Static build with Django, hosted on GitHub Pages

- **Status:** Accepted
- **Date:** 2026-11-21
- **Supersedes:** ADR-0005 for the portfolio site (the live demos keep their own hosting decision)

## Context

ADR-0005 proposed a small VPS with Docker Compose and Caddy, for the site and the live demos
together. It was never accepted. The site itself needs no server: every page renders from approved
facts in `content/facts.yaml`, contact is a `mailto:` and a booking link (D6), there is no form and
no login, and the QuizLive panel is a scripted simulation with invented data (plan, section 9).
Only the planned v2 features need a running server: the real QuizLive demo over WebSockets and the
"Ask about my work" assistant.

A static site removes the server, its patching, its monthly cost and its attack surface for v1,
and GitHub Pages serves it over HTTPS at no cost.

## Decision

1. **Django stays the base, as a static-site generator.** A management command,
   `manage.py build_static`, renders every public route with Django's test client under production
   settings (approved facts only) into `build/<route>/index.html`, runs `collectstatic` with hashed
   file names into `build/static/`, and writes the `404.html` that GitHub Pages serves. The build
   fails on a non-200 response, a broken internal link or a page over the 200 KB budget. No new
   dependency: django-distill solves the same problem, but the site has a handful of routes without
   parameters, and a short command under test is easier to explain than another package.
2. **Hosting: GitHub Pages at `antonywilms.github.io`**, from a new public repository with that
   exact name (GitHub serves a user site from the root only from that repository). It holds the
   code and the site. A GitHub Actions workflow runs the same checks as CI, runs `build_static`
   and publishes with `actions/upload-pages-artifact` and `actions/deploy-pages`, from `main` only.
   No custom domain for now (D10 stays open).
3. **A clean history before going public.** The current `portfolio` repository stays private.
   GitHub keeps every pull request's diff (`refs/pull/N`) even after a history rewrite, and early
   pull requests show text that was later removed from `content/facts.yaml`. The new repository
   receives a rewritten history, scanned before and after the rewrite; Antony pushes it and decides
   when to archive the old one.

## Consequences

- **No HTTP headers of our own.** GitHub Pages sets the headers. The Content Security Policy moves
  to a `<meta http-equiv="Content-Security-Policy">` tag, which cannot carry `frame-ancestors`,
  `report-uri` or `report-to`, and nonces disappear because there is no request to issue them for.
  The policy becomes `'self'` only, which the rule against inline scripts and styles already
  allows. Clickjacking protection by header is not available; the site has no action a framing
  attack could trigger. Data a script needs travels in a `<script type="application/json">` block
  (Django's `json_script`): the browser never runs it, so `script-src` does not apply, and it is
  not an inline script under that rule (V.7 item 6, the replay's states). The replay script
  itself is a same-origin file; it moves rows and reserves each block's tallest height with
  `element.style` (CSSOM), which `style-src` does not restrict, and never writes a `style`
  attribute as markup.
- **No server-side code at request time.** Anything computed per request is computed at build
  time. A scheduled weekly build keeps the "last deploy" date honest. *Amended on 2026-11-21:*
  the availability line no longer converts to US time. Home shows the weekly capacity and the
  UTC offset only; Contact shows the hours in Brasília time in the HTML, and a later script adds
  them in the reader's own time zone (plan decision D11). `/healthz` and the admin
  are not part of the published site.
- **No WebSockets and no AI on the site.** In v1 the QuizLive panel stays the scripted simulation
  with invented data and is never called a demo. The real QuizLive demo and the assistant move to
  v2, hosted elsewhere, with their own decision.
- **Cost and operations:** no server to run in v1; backups, Sentry, uptime checks and the VPS
  items leave F3.
- **Repository visibility:** the code becomes public at launch as planned (D8), in the new
  repository.

## Amendment (2026-12-01): the publishing workflow and its gate

- `pages.yml` calls `ci.yml` (`workflow_call`) for its checks, so there is one definition of
  them; CI's concurrency group carries the workflow's name, so the two never share a queue.
- Whether a run publishes is decided by `scripts/pages_gate.py`, under test, not by a workflow
  expression: `main` only, the repository public (asked of the GitHub API; any doubt means no),
  the variable `PUBLISH_SITE`, and either a dispatch whose `approved_sha` is the commit
  `/release-check` approved or, once `PUBLISH_AUTO` is set, a push or the weekly schedule. A
  push or scheduled deployment is skipped when `main` has moved on since its build.
  The gate's answer names its run attempt, so re-running build or deploy alone goes through the
  gate again; the API is asked only once the local conditions hold. Before packing,
  `scripts/check_publish_tree.py` requires the expected pages and refuses symbolic and hard
  links, which would put another file's bytes into the published site.
- Every action is pinned to a full commit SHA with its version as a comment; Dependabot updates
  them after a seven-day cooldown. `apps/core/tests/test_workflows.py` checks the pins, the
  permissions (only `deploy` may write to Pages or ask for an OIDC token) and the wiring.
- Making the repository public is a launch step with its own gate (`PLANNING.md`). GitHub keeps
  every pull request's diff (`refs/pull/*`) after a history rewrite, so material that must stay
  private (D7) cannot be removed from this repository by a rewrite alone: if any remains, the
  code moves to a fresh public repository with a clean history, or GitHub Support purges the
  references first.
