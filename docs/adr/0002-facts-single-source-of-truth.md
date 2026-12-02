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

## Addendum: dates for the timeline (V.7 item 4, 2026-11-24)

The experience timeline (ADR-0010) places each bar from fact dates, so a fact may carry an
optional `period: {from: YYYY, to: YYYY | now}`. The loader refuses a period whose years are not
written in the claim as whole numbers, a period to `now` whose claim does not say "since <from>",
one that ends before it starts, and anything but whole years: the bar can
never say something the sentence does not. Years are the precision the facts have, so a bar runs
from the start of its first year to the start of its last (a single year fills its year; "now"
runs to the end of the track), and `apps/core/experience.py` refuses two bars that overlap in one
lane. Parsing the years out of the claim was rejected: a claim can name several years for
different things.

## Consequences

- Copy changes go through Git and the `fact-checker` reviewer.
- The résumé, the pages and the assistant can never disagree.
- Antony must approve each fact before it appears in production — intentional friction.

## Amendment (2026-12-01): a case study that depends on someone else's approval (item 7d)

nutriapp's material needs its business partner's approval as well as Antony's (plan decision
D7). One rule decides where it may appear, in one function (`services.case_study_ready`):

- A case study page exists only when the facts it needs are public and approved: for nutriapp,
  what it is, the problem and Antony's role (`CASE_STUDY_REQUIRED`). Until then the view answers
  404, the build leaves the route out (`static_build.CONDITIONAL_ROUTES`; a ready page that does
  not answer 200 still fails), the published-tree check refuses the file, and the destination
  resolver returns no link, so Home, the résumé (HTML and PDF) and the copy never point at it.
- Every other sentence on the page is optional and drops alone, as on QuizLive's page.
- nutriapp's replay needs its own facts as well (`nutri_ready`), all or nothing, its JSON with it.
  Home's nutriapp panel shows whenever the page may exist; its stage and JSON only with the
  replay's facts too.
- Words about nutriapp enter the repository only after the partner approves them: a draft fact
  hides a sentence from the site, not from the repository's history. Such facts are committed as
  `approved` directly, an explicit exception to "new claims start as draft". A private list of
  terms that must never appear is checked by `test_confidential.py` in the sources and in the
  rendered preview, naming only a term's number, never the term.
- Before the partner's approval, the browser tests and Lighthouse measure the page on a build
  whose every word about nutriapp is invented (`content.invented_nutriapp`), checked to hold none
  of the real ones, so it may be a CI artifact.
