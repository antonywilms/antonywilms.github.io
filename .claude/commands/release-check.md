---
description: Run the full pre-release gate (all blocking reviewers in parallel, then release-readiness).
---

1. Run `uv run python scripts/check.py` and report the result.
2. In parallel, run: `security-reviewer`, `test-guardian`, `accessibility-reviewer`, `performance-reviewer`, `responsive-visual-qa`, `interaction-qa`, `fact-checker` (and `ai-guardrails-reviewer` if `apps/ask` or any prompt changed since the last tag).
3. Then run `release-readiness` with their findings.
4. Report the verdict in Portuguese: CLEARED or BLOCKED, with what Antony must do himself.
