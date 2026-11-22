# ADR-0009: A copy layer between the facts and the templates

- **Status:** Accepted
- **Date:** 2026-11-21
- **Refines:** ADR-0002 (it does not replace it)

## Context

ADR-0002 makes `content/facts.yaml` the only source of every claim. A page, though, does not say
the facts as they are written. The fact `career-volvo` reads "Analyst in Product Development at
Volvo Group (2012–2014): developed and validated repair methods …, working with teams in Sweden
and Mexico." The Home page says one part of it: "At Volvo Group, I worked with teams in Sweden
and Mexico." The page scripts in `docs/copy/` hold these sentences, each tied to the fact ids it
relies on, and the `fact-checker` reviews them. The V.5 prototypes already rendered them from a
`copy.yaml` with the same rule.

Writing those sentences in templates would put claims where no check reaches them. Rendering
only the fact text would make every page read like the facts file. A sentence also goes stale in
a way a test can miss: if the weekly hours in `profile.availability` change, a copy sentence that
typed "25" and a page script that typed "25" still agree with each other (Codex plan review,
round 1, P2).

## Decision

The sentences the pages say live in `content/copy/*.yaml`, loaded by `apps.core.page_copy`.

1. **Every sentence cites its facts.** An entry is `{text, facts, links}`, a `{verbatim: ref}`
   or a bare string for interface text (`ui`). `facts` lists fact ids, `profile.<field>` or
   `projects.<slug>`. The loader refuses an unknown id, an unknown placeholder, `ui` mixed with
   facts, and a link to a fact the sentence does not cite. A Django system check (`core.E003`)
   stops the site from starting with invalid copy.
2. **Visibility is the facts' rule, unchanged.** A sentence renders only when every fact it cites
   may be shown: approved and public in production; public in the local preview, with the draft
   badge if any cited fact is a draft. `public: false` never renders. Evidence links come only
   from approved, public facts whose `link` is an https URL with a host
   (`page_copy.evidence_href`); the preview shows a draft's sentence, never its evidence.
3. **What changes with the facts is never typed.** The weekly hours and the UTC offset are read
   from `profile.availability` (`apps.core.availability`, also used by the prototypes' build),
   and the location from `profile.location`, when the page renders. A sentence names them as
   placeholders (`{weekly_hours}`, `{utc_offset}`, `{location}`), and must cite the fact each
   one is read from. If the fact changes shape, the parser fails, and so do the system check
   (`core.E004`) and the build. Any other number a sentence says (a year, a count) must be a
   whole number of a fact it cites (a project backs only its name and status; interface text
   backs none), as in the prototypes' rule 2, so a corrected year in a fact
   stops the site until the sentence follows. A sentence that cites `profile.name` must contain
   the name. Names and verbatim fields (`profile.headline`, a
   project's name and status, a fact's claim) render from the facts.
4. **Sentences are quoted, not written, here.** A test checks that every sentence of a page
   appears word for word in its fact-checked script in `docs/copy/` (whitespace normalised). New
   wording starts in the script and passes the `fact-checker` first.

The prototypes keep their own `copy.yaml` as the record of round 1 (ADR-0006). They share the
facts loader and the availability parser with the site, so the values that drift are read the
same way in both.

## Alternatives considered

- **Sentences in templates** — the shortest path, but no test could tie a sentence to a fact,
  and ADR-0002 forbids it.
- **Only verbatim facts on pages** — the rule would be trivial to check, but the pages would read
  like a database dump, and the facts would bend toward page copy.
- **One copy file shared by the site and the prototypes** (suggested by Codex) — it would remove
  a copy of the text, but it ties the site to a record that also carries round-1 variants and
  prototype toolbar strings. The drift it guards against is covered by point 3.

## Consequences

- A sentence on the site has three homes that must agree: the fact, the page script and the copy
  file. Tests enforce the second pair and the system check the first; the `fact-checker` reviews
  the meaning.
- Changing a number in a fact changes every page on the next render; changing the shape of
  `profile.availability` needs a code change in `apps/core/availability.py`, on purpose.
- Test fixtures come in pairs (`apps/core/tests/content.py`): synthetic facts with synthetic copy,
  never the real copy against invented facts.
