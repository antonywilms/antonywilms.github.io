---
description: Run the right reviewer agents in parallel on the current changes and consolidate their findings.
---

Review the changes on this branch (`git diff main...HEAD`, plus uncommitted changes).

1. List the changed files and classify them: Python, templates/CSS, interactive JS, content (`content/facts.yaml` or copy), AI (`apps/ask`, prompts), infrastructure (Docker, CI, settings), dependencies.
2. Choose reviewers from the table in `CLAUDE.md` ("Who reviews what"). Always include `quality-reviewer` and `test-guardian` when Python changed, and `fact-checker` whenever content changed.
3. Launch the chosen reviewer agents **in parallel**, each with the list of files relevant to it.
4. Consolidate: one table of blocking findings (agent, file:line, issue, fix), then suggestions. Remove duplicates.
5. Do not fix anything yet. Present the table in Portuguese and ask Antony which fixes to apply.
