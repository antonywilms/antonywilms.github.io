---
name: run-tests
description: "Run the test suite through scripts/codex/codex_ask.py: a pass comes back as a short summary, and a failure comes back diagnosed by Codex (failing tests grouped by cause, with path:line) instead of the whole log. Use whenever the test output could be long - the full suite, several apps, a CI-like run - and when Antony types /run-tests. A single test file or test can run directly."
argument-hint: "[extra test-runner arguments]"
---

# Run the tests without flooding the context

Long test logs cost Claude a lot and say little. This script runs the configured test command
itself (`scripts/codex/config.json`, `test_runner`); only when tests fail does Codex read the log
in a read-only sandbox and summarise it.

```bash
uv run python scripts/codex/codex_ask.py tests                  # the whole suite
uv run python scripts/codex/codex_ask.py tests -- <paths or -k>  # a subset
uv run python scripts/codex/codex_ask.py tests --no-codex       # failures summarised without Codex
```

Arguments for this run: $ARGUMENTS

- **0, passed:** report the summary line and move on.
- **1, failed:** the diagnosis is a lead. Before fixing, apply "facts before fixing": read the
  failing test and the `path:line` named. The full log is in the path printed; open only the part
  you need.
- **12:** Codex gave no diagnosis: read the last lines printed, then the specific failure in the
  log.

To check a single test or file while you work, run the runner directly: its output is short.
