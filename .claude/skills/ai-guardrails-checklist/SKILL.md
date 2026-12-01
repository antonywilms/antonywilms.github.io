---
name: ai-guardrails-checklist
description: "Guardrails checklist for the Ask assistant and any LLM demo (grounding in facts.yaml, refusals, prompt injection, abuse and cost limits, privacy, evaluation). Use while writing or changing apps/ask, prompts, model or provider settings, and when reviewing them."
user-invocable: false
paths:
  - "apps/ask/**"
---

# AI guardrails checklist

Single source for this checklist: Claude applies it while writing the code, the `ai-guardrails-reviewer` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## What you check

1. **Grounding**: answers are built only from approved, public facts in `content/facts.yaml` (retrieved by id), and cite the fact ids shown to the visitor. No general-knowledge answers about Antony.
2. **Refusals**: questions outside the facts ("what's his salary?", "is he better than X?", personal life, the employer's internals) get a short, polite refusal and a pointer to the contact page.
3. **Prompt injection**: visitor input is treated as data; system instructions cannot be overridden ("ignore previous instructions", role-play, encoded payloads); the model has no tools that write or send anything.
4. **Abuse and cost**: per-IP and global rate limits, maximum input and output tokens, a daily spend cap with a graceful "assistant resting" state, bot protection.
5. **Privacy**: no prompts or answers with personal data in logs, Sentry or analytics; provider data-retention settings documented in an ADR.
6. **Evaluation**: changing the prompt, model or provider requires running the evaluation set in `apps/ask/evals/` (factual questions, out-of-scope questions, injection attempts) and recording the results in the PR.

Report blocking issues first, each with a reproducing prompt.
