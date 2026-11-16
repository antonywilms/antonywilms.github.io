# ADR-0002: `content/facts.yaml` is the single source of truth for every claim

- **Status:** Accepted
- **Date:** 2026-10-26

## Context

The portfolio's value depends on trust. One overstated or invented claim found during an interview undoes everything else. The same information also appears in several places — pages, the PDF résumé, the "Ask about my work" assistant — and drifts when it is copied.

## Decision

Every statement about Antony lives in `content/facts.yaml`, read only through `apps.core.facts`. Each fact has an id, a section, the claim text, **evidence** (`self`, `link`, `repo`, `document` or `measurement` plus a reference), a `public` flag and a `status` (`draft` or `approved`).

The loader enforces the rules and refuses an invalid file (a Django system check fails at start-up):

- evidence is mandatory;
- a claim stating a result with a number (`40%`, `3x`, `$12k`) needs `measurement`, `link` or `document` evidence;
- ids and project slugs are unique, and projects reference existing facts.

Production renders only `public` and `approved` facts. Development shows drafts with a visible badge so Antony can review them in context. `public: false` facts never render anywhere. The flag is a second line of defence, not a vault: the file is part of a public repository, so confidential material (internal work at his employer, for example) is kept outside the repository, and a test refuses hidden entries in the real file.

## Alternatives considered

- **Database models edited in the admin** — convenient, but loses version history and review in pull requests, and the AI assistant would need its own copy.
- **Markdown files per page** — easy to write, impossible to validate claim by claim.

## Consequences

- Copy changes go through Git and the `fact-checker` reviewer.
- The résumé, the pages and the assistant can never disagree.
- Antony must approve each fact before it appears in production — intentional friction.
