# ADR-0003: Site and repository in English only

- **Status:** Accepted
- **Date:** 2026-10-26

## Context

The audience is recruiters and engineering managers at companies outside Brazil. Written English is one of the first things they evaluate for remote work.

## Decision

The site, the code, comments, commit messages, documentation and ADRs are in English. Antony and Claude Code talk in Portuguese; anything committed is English.

## Alternatives considered

- **Bilingual site (Django i18n)** — doubles the copy to write and fact-check before launch. It can be added later as a feature, since the facts file and templates are already centralised.

## Consequences

- Copy is reviewed for clarity by the `content-writer` and `recruiter-persona` agents.
- `LANGUAGE_CODE` is `en-us`; dates and numbers use US formats.
