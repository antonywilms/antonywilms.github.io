# ADR-0004: uv for Python version and dependency management

- **Status:** Accepted
- **Date:** 2026-10-26

## Context

Builds must be reproducible on Antony's Windows machine, in CI and in the Docker image, with the same Python version and exact dependency versions.

## Decision

Use **uv**: `pyproject.toml` declares dependencies (runtime and a `dev` group), `uv.lock` pins every package with hashes, and `.python-version` pins Python 3.14. Commands run through `uv run`.

## Alternatives considered

- **pip + requirements.txt** (used in nutriapp) — familiar, but without a lock file transitive versions drift between machines.
- **Poetry** — solid, but slower and less common in new projects in 2026.

## Consequences

- One tool installs Python, creates the virtualenv and syncs dependencies (`uv sync`).
- Antony needs uv installed once (`winget install astral-sh.uv` or `pip install uv`).
- CI uses `astral-sh/setup-uv` with caching.
