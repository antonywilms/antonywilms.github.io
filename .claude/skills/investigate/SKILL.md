---
name: investigate
description: "Ask Codex to investigate the codebase in a read-only sandbox and get back a short report with path:line evidence, instead of reading many files yourself. Use when answering a question about the code would mean reading more than about five files or long output - who calls what, how a flow works, where a rule lives, what a planned change would affect (the plan's side effects) - or when Antony types /investigate."
argument-hint: "<question>"
---

# Investigate with Codex

Reading files is what fills Claude's context fastest. Codex has its own usage limit: let it read,
and read only its report. Question: $ARGUMENTS

## When

- **Yes:** "who calls X and with what", "how does flow Y work end to end", "where is rule Z
  enforced", "what would break if I change W", "which tests cover V", surveying an unfamiliar app
  before planning.
- **No:** one `grep` or one file answers it; you are about to edit that exact file (read it); the
  question is about a decision, not about the code.

## Steps

1. Write one precise question: what you need to know, the scope (apps, folders) and what you will
   do with the answer. Several related questions can go in one run; unrelated ones are separate
   runs.
2. Run it (for a long question, write it to `.codex-tmp/ask/question.md` and use `--file`):

   ```bash
   uv run python scripts/codex/codex_ask.py investigate "<question>"
   ```

3. Read the report. **Facts before fixing still applies:** before you change code because of it,
   confirm the specific `path:line` claims you will act on (a `grep` or a short `Read` of those
   lines). Claims marked "(inferred)" or listed under "Uncertain" are leads, not facts.
4. Exit codes: 0 answered; 12 no usable answer (Codex out of usage or stuck): investigate yourself,
   narrowly; 13 the working tree changed: stop and tell Antony.
