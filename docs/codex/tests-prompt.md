The project's tests failed. Diagnose the failures for Claude, who wrote the code and will fix it.
Claude will read your report instead of the log, so it must be short and exact.

Rules:
- Read-only: do not modify, create or delete any file, and do not re-run the whole suite. You may
  read the code and the full log at `{{LOG_PATH}}`.
- Do not open files matching these patterns: {{NEVER_SEND}}.
- Group failures that share one cause. For each group give: the failing tests (names), the error in
  one line, the most likely cause with `path:line`, and whether it looks like a bug in the code, a
  test that is now wrong, or the environment (missing service, setting, dependency).
- Say "unclear" rather than guess. Do not write the fix; one line on where to look is enough.
- At most 40 lines.

Command: `{{COMMAND}}` (exit {{EXIT}})

Files changed in the working tree:
{{CHANGED}}

End of the log:

```
{{LOG_TAIL}}
```
