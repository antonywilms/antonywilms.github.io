#!/usr/bin/env bash
# Runs after Claude Code edits or creates a file (PostToolUse, see .claude/settings.json).
# Formats and auto-fixes Python files with ruff; any other file type is ignored.
set -euo pipefail

INPUT=$(cat)
FILE_PATH=$(printf '%s' "$INPUT" | uv run --quiet python -c \
  "import json,sys; print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" \
  2>/dev/null | tr -d '\r' || echo "")

[[ "$FILE_PATH" == *.py && -f "$FILE_PATH" ]] || exit 0

uv run --quiet ruff check --fix "$FILE_PATH" || true
uv run --quiet ruff format "$FILE_PATH" || true
exit 0
