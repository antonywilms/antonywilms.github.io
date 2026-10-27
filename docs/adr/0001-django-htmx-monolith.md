# ADR-0001: Django 6.1 monolith with HTMX, Alpine.js and Tailwind CSS v4

- **Status:** Accepted
- **Date:** 2026-10-26

## Context

The portfolio targets remote Python/Django contract roles. It has to be highly interactive (tabs, command palette, live demos, interactive diagrams), fast on mobile, and its code is reviewed by hiring managers. Antony maintains it in his evenings, alongside two other Django products (nutriapp and QuizLive).

## Decision

A single server-rendered **Django 6.1** project, with **HTMX** for partial updates, **Alpine.js** for local UI state, TypeScript only for isolated islands, and **Tailwind CSS v4** for styling.

Django 6 adds two features this stack uses directly:

- **Template partials** (`{% partialdef %}`) — HTMX endpoints render a named fragment of the same template instead of duplicating markup.
- **Built-in Content Security Policy** middleware — a strict, nonce-based CSP without a third-party package.

## Alternatives considered

- **Next.js / React SPA with a Django API** — the market default for portfolios, but it doubles the codebase, moves the showcase away from the Django skills Antony is hiring for, and adds a second deploy target.
- **Django 5.2 LTS** — supported until April 2028 and a safe choice for a product, but 6.1 is the current release, runs on Python 3.14 (Antony's environment) and brings partials and CSP. The portfolio upgrades with each feature release.
- **Static site generator** — cannot host the live demos or the AI assistant.

## Consequences

- One language and one deploy for the whole site; the code proves the exact skills being sold.
- Interactivity quality depends on disciplined front-end work (progressive enhancement, keyboard support, designed states), enforced by the interaction, accessibility and performance reviewers.
- Django feature releases have ~16 months of support: plan an upgrade to each new release.
