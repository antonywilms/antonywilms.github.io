---
name: security-checklist
description: "Application-security checklist for this site (secrets, injection, production settings, headers and CSP, abuse of public features, authorization, data exposure, dependencies). Use while writing or changing views, URLs, forms, settings, middleware, CI, the build or publishing, and when reviewing them."
user-invocable: false
paths:
  - "**/views*.py"
  - "**/urls.py"
  - "**/forms*.py"
  - "**/middleware*.py"
  - "config/**"
  - ".github/workflows/**"
---

# Security checklist

Single source for this checklist: Claude applies it while writing the code, the `security-reviewer` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## Checklist, in order

1. **Secrets**: nothing secret in code, settings defaults, fixtures, logs or git history (`gitleaks detect` if available).
2. **Injection**: raw SQL, `subprocess`/`os.system` with user input, template injection, `mark_safe` on user data, unsafe YAML (`yaml.load` instead of `safe_load`).
3. **Django settings** in `config/settings/prod.py`: `DEBUG=False`, strict `ALLOWED_HOSTS`, HSTS, secure cookies, SSL redirect behind the proxy header. Run `python manage.py check --deploy --fail-level WARNING` with the CI's fictitious production environment.
4. **Headers and CSP**: no `unsafe-inline`/`unsafe-eval`, no third-party origins, `frame-ancestors 'none'`, nonces only where needed.
5. **Abuse of public features**: rate limits and size limits on every form, WebSocket and AI endpoint; captcha or proof-of-work where bots could burn money (AI) or spam (contact form); AI spend caps.
6. **AuthZ**: admin on a non-guessable path with strong auth; demo accounts cannot reach real admin or other tenants.
7. **Data exposure**: no personal data in responses, logs, Sentry events or analytics; `public: false` facts never rendered.
8. **Dependencies**: `pip-audit` and `scripts/npm_audit.py` clean; every entry of `scripts/npm-audit-allowlist.toml` has a reason that holds and a review date at most 30 days ahead.
