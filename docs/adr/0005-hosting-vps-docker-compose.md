# ADR-0005: Hosting on one VPS with Docker Compose and Caddy

- **Status:** Superseded by ADR-0008 for the portfolio site (2026-11-21); never accepted
- **Date:** 2026-10-26

## Context

The site needs a custom domain, HTTPS, PostgreSQL, Redis and WebSockets (QuizLive demo), plus room for a nutriapp sandbox on a subdomain — at low monthly cost.

## Decision (proposed)

A small VPS (e.g. Hetzner, a few euros per month) running Docker Compose: Caddy (automatic HTTPS, headers, subdomain routing), the Django web container (gunicorn/uvicorn), PostgreSQL, Redis and a worker. GitHub Actions builds the image and deploys on every green push to `main`.

## Alternatives considered

- **Railway or Render** — no server to maintain, but each service (web, Postgres, Redis, demos) is billed separately and WebSockets/background workers cost more; less to show in the DevOps story.
- **Fly.io** — good WebSocket support; more moving parts for the same result.

## Consequences

- One bill and one place for the portfolio and all demos; the deploy pipeline becomes part of the portfolio.
- Antony owns server updates, backups and monitoring (scripted by the `devops-engineer` agent, documented in `docs/operations.md`).
