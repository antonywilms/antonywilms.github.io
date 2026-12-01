---
name: adr
description: "Write or revise an Architecture Decision Record in docs/adr/ (next number, docs/adr/0000-template.md, the PLANNING.md decision table, \"Do not\" rules in CLAUDE.md). Use when a non-obvious decision has just been made or approved (a library, hosting, a security or privacy trade-off, a rejected approach), when a decision changes, or when Antony types /adr."
argument-hint: "[decision in a few words]"
---

# Writing an ADR

A non-obvious decision gets an ADR in `docs/adr/` (`CLAUDE.md`, "Workflow rules"). Everything in the
repository is in English (ADR-0003); talk to Antony in Portuguese. Requested decision: $ARGUMENTS

## Is it worth an ADR?

Yes: a choice someone could reasonably make differently later (a library, hosting, where logic
lives, a security, privacy or truthfulness trade-off, an approach evaluated and rejected). No:
anything already obvious from Django's defaults. If it is not worth one, say so in one line and
stop.

## New decision

1. Find the next number: the highest `docs/adr/NNNN-*.md` plus one, four digits.
2. Create `docs/adr/NNNN-<short-kebab-title>.md` with the structure of `docs/adr/0000-template.md`:
   title, status and date (today) first.
3. Fill each section from what was actually discussed and decided, not from what sounds complete:
   - **Context:** the problem and the constraints, with numbers when something was measured
     (link `docs/research/` or `docs/qa/` when the evidence lives there).
   - **Decision:** specific enough that a reviewer can tell whether code follows it.
   - **Alternatives considered:** only the ones seriously discussed, and why each lost.
   - **Consequences:** what gets easier, what gets harder, what must be done now, and what would
     make us revisit it.
   A gap only Antony can fill (a measurement, the real reason): ask, do not guess.
4. If `PLANNING.md` has a decision table, add a row (decision, link, why); update `CLAUDE.md` where
   the decision changes the stack, a convention or a "Do not" rule, citing the ADR.
5. Status **Proposed** until Antony accepts it, then **Accepted**.

## Changed decision

An accepted ADR is never rewritten to say something else:

- a small adjustment: add `## Revision N (YYYY-MM-DD): <summary>` at the end, saying what changed
  and why;
- a reversal: write a new ADR, set the old one's status to "Superseded by ADR-NNNN", and update the
  references.

Show Antony the ADR before marking it Accepted, with a short explanation in Portuguese.
