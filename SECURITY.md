# Security

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private vulnerability reporting on this repository ("Security" tab → "Report a vulnerability"). You will get a reply within 7 days.

## Baseline (verified in CI or by the `security-reviewer` agent)

- [x] No secrets in the repository (gitleaks in pre-commit; settings read from the environment).
- [x] `manage.py check --deploy --fail-level WARNING` passes with production settings.
- [x] Content Security Policy without `unsafe-inline`, `unsafe-eval` or third-party origins. `frame-ancestors 'none'` applies under Django (local preview); the published static site carries the policy in a `<meta>` tag, which cannot set it, so the pages can be framed (accepted in ADR-0008).
- [x] HSTS with subdomains and preload directive (1 hour at first, raised to 1 year once HTTPS is stable), secure and HTTP-only cookies, SSL redirect behind the proxy.
- [x] Admin on a non-default path, required in production (`ADMIN_URL`).
- [x] Dependency audit (`pip-audit`) in CI; Dependabot enabled.
- [ ] Rate limiting and bot protection on every public form, WebSocket and AI endpoint (F3/F4).
- [ ] AI spend caps and prompt-injection tests for the assistant (F4).
- [ ] Encrypted daily backups with a monthly restore test (F3).
- [ ] Security headers grade A on securityheaders.com after launch.

## Data

The site stores no visitor accounts. Analytics are cookie-less. Demos use synthetic data only and reset daily.
