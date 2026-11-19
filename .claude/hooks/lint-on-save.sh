#!/usr/bin/env bash
# Runs after Claude Code edits or creates a file (PostToolUse, see .claude/settings.json).
# Formats and auto-fixes Python files with ruff; any other file type is ignored.
# Only files inside this project are touched: a session started here can also edit other
# repositories, which have their own style (QuizLive uses single quotes, for example).
set -euo pipefail

INPUT=$(cat)
FILE_PATH=$(printf '%s' "$INPUT" | uv run --quiet python -I -X utf8 -c '
import json, os, sys

path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
if path:
    path, root = (os.path.normcase(os.path.realpath(p)) for p in (path, root))
    try:
        inside = os.path.commonpath([path, root]) == root
    except ValueError:  # different drives on Windows
        inside = False
    print(path if inside else "")
' 2>/dev/null | tr -d '\r' || echo "")

[[ "$FILE_PATH" == *.py && -f "$FILE_PATH" ]] || exit 0

uv run --quiet ruff check --fix "$FILE_PATH" || true
uv run --quiet ruff format "$FILE_PATH" || true
exit 0
