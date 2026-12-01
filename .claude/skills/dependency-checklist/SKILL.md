---
name: dependency-checklist
description: "Dependency checklist (known vulnerabilities, licences, maintenance, necessity, pinning). Use when adding, removing or upgrading a dependency, and before a release."
user-invocable: false
paths:
  - "pyproject.toml"
  - "uv.lock"
  - "package.json"
  - "package-lock.json"
---

# Dependency checklist

Single source for this checklist: Claude applies it while writing the code, the `dependency-auditor` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## What you check

1. **Vulnerabilities**: `uv run pip-audit` and `uv run python scripts/npm_audit.py` (full `npm audit`, build tooling included, minus the entries of `scripts/npm-audit-allowlist.toml`). Report each CVE with severity and the fixed version. For each allowlist entry, confirm that no fixed version exists yet and that the reason still holds; recommend deleting it as soon as a fix is released.
2. **Licences**: list any copyleft licence (GPL, AGPL) and explain the implication for a public repository whose code may be reused by nutriapp, a commercial product.
3. **Maintenance**: packages without a release in 18 months, or more than one major version behind; Django must be a supported release.
4. **Necessity**: packages declared but never imported; front-end libraries that could be replaced by a few lines of code.
5. **Pinning**: `uv.lock` and `package-lock.json` are committed; vendored files in `static/vendor/` match the SHA-256 recorded in their ADR.

Run the tools for real; never infer vulnerabilities from memory. End with a short, prioritised action list.
