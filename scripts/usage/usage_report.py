#!/usr/bin/env python3
"""Where did the tokens go? Usage per task for Claude Code and Codex in this project.

    python scripts/usage/usage_report.py              # last 7 days
    python scripts/usage/usage_report.py --days 1 --tasks 30
    python scripts/usage/usage_report.py --md .codex-tmp/usage/report.md

Sources, all local:
  .codex-tmp/usage/claude-status.jsonl  samples written by scripts/usage/statusline.py: plan usage
                                        (5-hour and 7-day %), estimated session cost, context use,
                                        per prompt.
  Claude Code transcripts               the session files named in those samples, plus their
                                        subagent files: token classes, subagents, the biggest tool
                                        results (files read, command output, skills loaded).
  .codex-tmp/usage/codex.jsonl          one line per codex_review.py / codex_ask.py run.
  ~/.codex/sessions/                    Codex sessions started in this folder (delegations).

The plan percentages are the real measure of the limit. Dollar figures are Claude Code's estimate at
API list price: use them to compare tasks, not as a bill. "Weighted" tokens count a cache read as
0.1, a cache write as 1.25 and an output token as 5 input tokens, roughly how API prices weigh them.

Standard library only. Nothing is sent anywhere; prompts are shown only in your terminal or in the
git-ignored file you choose with --md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import shutil
import subprocess  # nosec B404
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any

STATUS = pathlib.Path(".codex-tmp") / "usage" / "claude-status.jsonl"
CODEX_LOG = pathlib.Path(".codex-tmp") / "usage" / "codex.jsonl"
WEIGHTS = {"input": 1.0, "cache_write": 1.25, "cache_read": 0.1, "output": 5.0}


@dataclass
class Tokens:
    input: int = 0
    cache_write: int = 0
    cache_read: int = 0
    output: int = 0

    def add(self, usage: dict[str, Any]) -> None:
        self.input += int(usage.get("input_tokens") or 0)
        self.cache_write += int(usage.get("cache_creation_input_tokens") or 0)
        self.cache_read += int(usage.get("cache_read_input_tokens") or 0)
        self.output += int(usage.get("output_tokens") or 0)

    @property
    def weighted(self) -> float:
        return float(sum(getattr(self, k) * w for k, w in WEIGHTS.items()))


@dataclass
class Task:
    session: str
    prompt_id: str
    start: float
    end: float
    model: str = ""
    cost_start: float | None = None
    cost_end: float | None = None
    h5_start: float | None = None
    h5_end: float | None = None
    h5_reset_changed: bool = False
    ctx_end: float | None = None
    h5_resets: Any = None
    transcript: str | None = None
    text: str = ""
    main: Tokens = field(default_factory=Tokens)
    sub: dict[str, Tokens] = field(default_factory=lambda: defaultdict(Tokens))
    tools: Counter[str] = field(default_factory=Counter)

    @property
    def cost(self) -> float | None:
        if self.cost_start is None or self.cost_end is None:
            return None
        return max(self.cost_end - self.cost_start, 0.0)

    @property
    def h5(self) -> float | None:
        if self.h5_start is None or self.h5_end is None or self.h5_reset_changed:
            return None
        return self.h5_end - self.h5_start


def read_jsonl(path: pathlib.Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return rows
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def ts_of(entry: dict[str, Any]) -> float | None:
    raw = entry.get("timestamp")
    if isinstance(raw, int | float):
        return float(raw)
    if isinstance(raw, str):
        try:
            return dt.datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None
    return None


def project_root() -> pathlib.Path:
    out = subprocess.run(  # noqa: S603  # nosec B603
        [shutil.which("git") or "git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    return pathlib.Path(out.stdout.strip() or ".")


# ---------------------------------------------------------------- tasks from status-line samples


def build_tasks(samples: list[dict[str, Any]], since: float) -> list[Task]:
    """One task per prompt_id, from the plan and cost numbers seen before and during it."""
    samples = sorted(
        (s for s in samples if isinstance(s.get("ts"), int | float)), key=lambda s: s["ts"]
    )
    tasks: dict[tuple[str, str], Task] = {}
    last_before: dict[str, dict[str, Any]] = {}  # session -> last sample before the current prompt
    last_h5: dict[str, Any] | None = None  # last sample from any session: the plan is shared
    models: dict[str, str] = {}  # session -> last model seen
    for s in samples:
        session, prompt = str(s.get("session") or "?"), str(s.get("prompt") or "")
        key = (session, prompt)
        if prompt and key not in tasks and s["ts"] >= since:
            prev = last_before.get(session)
            t = Task(session, prompt, s["ts"], s["ts"])
            t.cost_start = prev.get("cost_usd") if prev else 0.0
            t.model = models.get(session, "")
            if last_h5 and last_h5.get("five_hour") is not None:
                t.h5_start = last_h5["five_hour"]
                t.h5_resets = last_h5.get("five_hour_resets")
            tasks[key] = t
        if key in tasks:
            t = tasks[key]
            t.end = s["ts"]
            t.model = str(s.get("model") or t.model)
            if s.get("cost_usd") is not None:
                t.cost_end = s["cost_usd"]
            if s.get("ctx_pct") is not None:
                t.ctx_end = s["ctx_pct"]
            if s.get("five_hour") is not None:
                if t.h5_start is None:
                    t.h5_start = s["five_hour"]
                    t.h5_resets = s.get("five_hour_resets")
                t.h5_end = s["five_hour"]
                t.h5_reset_changed = s.get("five_hour_resets") != t.h5_resets
            if s.get("transcript"):
                t.transcript = str(s["transcript"])
        last_before[session] = s
        if s.get("model"):
            models[session] = str(s["model"])
        if s.get("five_hour") is not None:
            last_h5 = s
    return sorted(tasks.values(), key=lambda t: t.start)


# ---------------------------------------------------------------- transcripts


def text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(
            c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"
        )
    return ""


def is_prompt(entry: dict[str, Any]) -> bool:
    msg = entry.get("message")
    if entry.get("type") != "user" or entry.get("isSidechain") or not isinstance(msg, dict):
        return False
    content = msg.get("content")
    if isinstance(content, list) and any(
        isinstance(c, dict) and c.get("type") == "tool_result" for c in content
    ):
        return False
    return bool(text_of(content).strip()) and not entry.get("isMeta")


def target_of(name: str, args: Any) -> str:
    if not isinstance(args, dict):
        return ""
    for key in (
        "file_path",
        "path",
        "command",
        "pattern",
        "skill",
        "subagent_type",
        "url",
        "query",
    ):
        if args.get(key):
            return str(args[key]).replace("\n", " ")[:70]
    return ""


def result_size(content: Any) -> int:
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        return sum(
            result_size(c.get("text") or c.get("content") or "")
            for c in content
            if isinstance(c, dict)
        )
    return 0


def subagent_files(transcript: pathlib.Path) -> list[pathlib.Path]:
    folder = transcript.with_suffix("")
    return sorted(folder.rglob("*.jsonl")) if folder.is_dir() else []


def owner_of(ts: float | None, bounds: list[tuple[float, str]], group: list[Task]) -> Task | None:
    """The task of the last prompt at or before ts (its first status sample comes after it)."""
    if ts is None:
        return None
    start = max((b for b, _ in bounds if b <= ts + 1), default=None)
    if start is None:
        return None
    best = None
    for t in group:
        if t.start >= start - 5 and (best is None or t.start < best.start):
            best = t
    return best


def attribute(tasks: list[Task]) -> None:
    """Add transcript token counts and tool results to each task, by session and time."""
    by_transcript: dict[str, list[Task]] = defaultdict(list)
    for t in tasks:
        if t.transcript:
            by_transcript[t.transcript].append(t)
    for path, group in by_transcript.items():
        main_file = pathlib.Path(path)
        entries = read_jsonl(main_file)
        group.sort(key=lambda t: t.start)
        prompts = [
            (ts_of(e), text_of(e["message"].get("content"))) for e in entries if is_prompt(e)
        ]
        bounds = [(p[0], p[1]) for p in prompts if p[0] is not None]

        def task_at(
            ts: float | None, bounds: list[tuple[float, str]] = bounds, group: list[Task] = group
        ) -> Task | None:
            return owner_of(ts, bounds, group)

        for t in group:
            texts = [txt for b, txt in bounds if b <= t.start + 1]
            if texts:
                t.text = " ".join(texts[-1].split())[:80]

        names: dict[str, tuple[str, str]] = {}
        agent_prompts: dict[str, str] = {}
        seen: set[str] = set()
        for e in entries:
            msg = e.get("message")
            if not isinstance(msg, dict):
                continue
            ts = ts_of(e)
            content = msg.get("content")
            if e.get("type") == "assistant":
                for c in content if isinstance(content, list) else []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        args = c.get("input")
                        names[str(c.get("id"))] = (
                            str(c.get("name")),
                            target_of(str(c.get("name")), args),
                        )
                        if (
                            isinstance(args, dict)
                            and args.get("subagent_type")
                            and args.get("prompt")
                        ):
                            agent_prompts[str(args["prompt"]).strip()[:200]] = str(
                                args["subagent_type"]
                            )
                usage = msg.get("usage")
                uid = f"{msg.get('id')}:{e.get('requestId')}"
                if isinstance(usage, dict) and uid not in seen:
                    seen.add(uid)
                    owner = task_at(ts)
                    if owner:
                        (owner.sub["(sidechain)"] if e.get("isSidechain") else owner.main).add(
                            usage
                        )
            elif e.get("type") == "user" and isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "tool_result":
                        name, tgt = names.get(str(c.get("tool_use_id")), ("?", ""))
                        owner = task_at(ts)
                        if owner:
                            owner.tools[f"{name} {tgt}".strip()] += result_size(c.get("content"))

        for sub in subagent_files(main_file):
            sub_entries = read_jsonl(sub)
            first = next(
                (
                    text_of(e["message"].get("content"))
                    for e in sub_entries
                    if e.get("type") == "user" and isinstance(e.get("message"), dict)
                ),
                "",
            )
            label = agent_prompts.get(first.strip()[:200]) or str(
                next(
                    (
                        e.get("agentType") or e.get("subagent_type")
                        for e in sub_entries
                        if e.get("agentType") or e.get("subagent_type")
                    ),
                    "subagent",
                )
            )
            seen_sub: set[str] = set()
            for e in sub_entries:
                msg = e.get("message")
                if e.get("type") != "assistant" or not isinstance(msg, dict):
                    continue
                usage = msg.get("usage")
                uid = f"{msg.get('id')}:{e.get('requestId')}"
                if isinstance(usage, dict) and uid not in seen_sub:
                    seen_sub.add(uid)
                    owner = task_at(ts_of(e))
                    if owner:
                        owner.sub[label].add(usage)


# ---------------------------------------------------------------- Codex


def codex_runs(root: pathlib.Path, since: float) -> list[dict[str, Any]]:
    runs = [r for r in read_jsonl(root / CODEX_LOG) if float(r.get("ts") or 0) >= since]
    home = pathlib.Path(os.environ.get("CODEX_HOME") or pathlib.Path.home() / ".codex") / "sessions"
    if not home.is_dir():
        return runs
    want = os.path.normcase(str(root.resolve()))
    for f in home.rglob("rollout-*.jsonl"):
        try:
            if f.stat().st_mtime < since:
                continue
        except OSError:
            continue
        entries = read_jsonl(f)
        cwd = next(
            (
                str((e.get("payload") or {}).get("cwd"))
                for e in entries
                if e.get("type") == "session_meta"
            ),
            "",
        )
        if not cwd or os.path.normcase(str(pathlib.Path(cwd).resolve())) != want:
            continue
        total: dict[str, Any] = {}
        for e in entries:
            info = (
                (e.get("payload") or {}).get("info") if isinstance(e.get("payload"), dict) else None
            )
            if isinstance(info, dict) and isinstance(info.get("total_token_usage"), dict):
                total = info["total_token_usage"]
        if total:
            row = {
                "ts": f.stat().st_mtime,
                "kind": "session (delegate)",
                "outcome": "",
                "out": f.name,
            }
            row.update(
                {
                    k: total.get(k, 0)
                    for k in (
                        "input_tokens",
                        "cached_input_tokens",
                        "output_tokens",
                        "reasoning_output_tokens",
                    )
                }
            )
            runs.append(row)
    return sorted(runs, key=lambda r: float(r.get("ts") or 0))


# ---------------------------------------------------------------- output


def k(n: float) -> str:
    return f"{n / 1000:.0f}k" if n >= 10_000 else f"{n / 1000:.1f}k" if n >= 1000 else f"{n:.0f}"


def render(
    root: pathlib.Path, tasks: list[Task], runs: list[dict[str, Any]], days: int, top: int
) -> str:
    out: list[str] = [f"# Usage report: {root.name}, last {days} day(s)", ""]
    if not tasks:
        out += [
            "No Claude samples yet. Is the status line configured (.claude/settings.json)",
            "and the folder trusted? Samples land in .codex-tmp/usage/claude-status.jsonl.",
            "",
        ]
    else:
        total_cost = sum(t.cost or 0 for t in tasks)
        total_h5 = sum(t.h5 or 0 for t in tasks)
        sessions = len({t.session for t in tasks})
        main_w = sum(t.main.weighted for t in tasks)
        sub_w = sum(s.weighted for t in tasks for s in t.sub.values())
        out += [
            "## Claude",
            "",
            f"- {len(tasks)} prompts in {sessions} sessions; estimated cost US${total_cost:.2f}; "
            f"5-hour limit used by these prompts: {total_h5:.0f} percentage points "
            "(summed across windows).",
            f"- Weighted tokens: main conversation {k(main_w)}, subagents {k(sub_w)}"
            + (f" ({sub_w / (main_w + sub_w):.0%} of the total)." if main_w + sub_w else "."),
        ]
        cr = sum(t.main.cache_read for t in tasks)
        fresh = sum(t.main.input + t.main.cache_write for t in tasks)
        if cr + fresh:
            out.append(
                f"- Main conversation input: {k(cr)} read from cache, {k(fresh)} new or re-cached "
                f"({fresh / (cr + fresh):.0%} new). A high 'new' share means long pauses or a "
                "changing prefix (tools, MCP servers, CLAUDE.md) keep invalidating the cache."
            )
        agents: dict[str, float] = defaultdict(float)
        for t in tasks:
            for name, tok in t.sub.items():
                agents[name] += tok.weighted
        if agents:
            out.append(
                "- Subagents by weighted tokens: "
                + ", ".join(
                    f"{n} {k(w)}" for n, w in sorted(agents.items(), key=lambda x: -x[1])[:8]
                )
                + "."
            )
        tools: Counter[str] = Counter()
        for t in tasks:
            tools.update(t.tools)
        if tools:
            out += [
                "",
                "### Biggest tool results (what entered the context; ~4 characters per token)",
                "",
            ]
            out += [f"- ~{k(n / 4)} tokens: `{name}`" for name, n in tools.most_common(top)]
        out += [
            "",
            f"### Prompts (most recent {min(len(tasks), top * 2)})",
            "",
            "| When | Prompt | Model | US$ | 5h pp | Ctx end | Main | Subagents |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for t in tasks[-top * 2 :]:
            when = dt.datetime.fromtimestamp(t.start).strftime("%m-%d %H:%M")
            sub = sum(s.weighted for s in t.sub.values())
            txt = (t.text or t.prompt_id[:8]).replace("|", "/")
            cost = "-" if t.cost is None else f"{t.cost:.2f}"
            h5 = "-" if t.h5 is None else f"{t.h5:.1f}"
            ctx = "-" if t.ctx_end is None else f"{t.ctx_end:.0f}%"
            model = t.model.replace("claude-", "")[:18] or "-"
            out.append(
                f"| {when} | {txt[:60]} | {model} | {cost} | {h5} | {ctx} | "
                f"{k(t.main.weighted)} | {k(sub)} |"
            )
        out.append("")
    out += ["## Codex", ""]
    if not runs:
        out += ["No Codex runs in this period.", ""]
    else:
        by_kind: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in runs:
            by_kind[str(r.get("kind"))].append(r)
        out += ["| Kind | Runs | Input | Cached | Output |", "| --- | ---: | ---: | ---: | ---: |"]
        for kind, rs in sorted(by_kind.items()):
            out.append(
                f"| {kind} | {len(rs)} | {k(sum(int(r.get('input_tokens') or 0) for r in rs))} | "
                f"{k(sum(int(r.get('cached_input_tokens') or 0) for r in rs))} | "
                f"{k(sum(int(r.get('output_tokens') or 0) for r in rs))} |"
            )
        out.append("")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument(
        "--tasks", type=int, default=10, help="rows in the top lists (prompts: twice this)"
    )
    ap.add_argument("--md", help="also write the report to this file (keep it in .codex-tmp/)")
    a = ap.parse_args()
    root = project_root()
    since = dt.datetime.now().timestamp() - a.days * 86400
    tasks = build_tasks(read_jsonl(root / STATUS), since)
    attribute(tasks)
    report = render(
        root, tasks, codex_runs(root, since), int(a.days) if a.days >= 1 else 1, a.tasks
    )
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        report = report.encode("ascii", "replace").decode()
    print(report)
    if a.md:
        pathlib.Path(a.md).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(a.md).write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
