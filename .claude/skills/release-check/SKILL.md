---
name: release-check
description: Run the full pre-release gate (Codex review of everything since the last tag in a read-only sandbox, the browser and truthfulness reviewers, then release-readiness).
disable-model-invocation: true
---

Pre-release gate from ADR-0007. Talk to Antony in Portuguese.

1. Run `uv run python scripts/check.py` and report the result.
2. Find the last release tag (`git describe --tags --abbrev=0`; if there is none, use the first
   commit).
3. Run in the background and wait for it:
   `uv run python scripts/codex/codex_review.py --scope branch --base <tag> --level 2 --focus "security: apply .claude/skills/security-checklist/SKILL.md" --focus "AI guardrails: apply .claude/agents/ai-guardrails-reviewer.md" --round 1`
   Handle the exit code as in `/review` section 2 (13 = stop and show Antony). If Codex cannot run,
   add `security-reviewer` and `test-guardian` to step 4.
4. Run in parallel: `fact-checker`, `accessibility-reviewer`, `performance-reviewer`,
   `responsive-visual-qa`, `interaction-qa` (and `ai-guardrails-reviewer` if `apps/ask` or any
   prompt changed since the tag).
5. Then run `release-readiness` with all the findings (Codex and Claude).
6. Report the verdict in Portuguese: CLEARED or BLOCKED, with what Antony must do himself.
