#!/usr/bin/env python3
"""Claude Code status line that also records plan usage per prompt.

Claude Code runs this after each response and passes session data as JSON on stdin
(https://code.claude.com/docs/en/statusline). It prints one line:

    Sonnet | ctx 34% | 5h 23% | 7d 41% | session US$0.42

and appends a sample to .codex-tmp/usage/claude-status.jsonl whenever the numbers change, tagged
with the prompt being processed. `scripts/usage/usage_report.py` turns those samples into usage per
task. Nothing here is sent anywhere; the file stays in the git-ignored .codex-tmp/.

Standard library only; it never fails: on any error it still prints a line.
"""

from __future__ import annotations

import json
import os
import pathlib
import sys
import time
from typing import Any

LOG = pathlib.Path(".codex-tmp") / "usage" / "claude-status.jsonl"


def dig(data: Any, *keys: str) -> Any:
    for key in keys:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def sample(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "ts": round(time.time(), 1),
        "session": data.get("session_id"),
        "prompt": data.get("prompt_id"),
        "model": dig(data, "model", "id") or dig(data, "model", "display_name"),
        "agent": dig(data, "agent", "name"),
        "cost_usd": dig(data, "cost", "total_cost_usd"),
        "ctx_pct": dig(data, "context_window", "used_percentage"),
        "ctx_tokens": dig(data, "context_window", "total_input_tokens"),
        "five_hour": dig(data, "rate_limits", "five_hour", "used_percentage"),
        "five_hour_resets": dig(data, "rate_limits", "five_hour", "resets_at"),
        "seven_day": dig(data, "rate_limits", "seven_day", "used_percentage"),
        "seven_day_resets": dig(data, "rate_limits", "seven_day", "resets_at"),
        "cache_hit": dig(data, "prompt_cache", "hit_ratio"),
        "transcript": data.get("transcript_path"),
    }


def record(root: pathlib.Path, row: dict[str, Any]) -> None:
    log = root / LOG
    log.parent.mkdir(parents=True, exist_ok=True)
    key = json.dumps({k: v for k, v in row.items() if k not in ("ts", "cache_hit")}, sort_keys=True)
    last = log.with_name(".last-status")
    if last.is_file() and last.read_text(encoding="utf-8") == key:
        return
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    last.write_text(key, encoding="utf-8")


def pct(value: Any) -> str:
    return f"{value:.0f}%" if isinstance(value, int | float) else "-"


def line(data: dict[str, Any]) -> str:
    parts = [str(dig(data, "model", "display_name") or "Claude")]
    parts.append(f"ctx {pct(dig(data, 'context_window', 'used_percentage'))}")
    if dig(data, "rate_limits", "five_hour") is not None:
        parts.append(f"5h {pct(dig(data, 'rate_limits', 'five_hour', 'used_percentage'))}")
    if dig(data, "rate_limits", "seven_day") is not None:
        parts.append(f"7d {pct(dig(data, 'rate_limits', 'seven_day', 'used_percentage'))}")
    cost = dig(data, "cost", "total_cost_usd")
    if isinstance(cost, int | float):
        parts.append(f"session US${cost:.2f}")
    return " | ".join(parts)


def main() -> None:
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    try:
        root = pathlib.Path(
            os.environ.get("CLAUDE_PROJECT_DIR")
            or dig(data, "workspace", "project_dir")
            or data.get("cwd")
            or "."
        )
        if (root / ".git").exists():
            record(root, sample(data))
    except OSError:
        pass
    print(line(data))


if __name__ == "__main__":
    main()
