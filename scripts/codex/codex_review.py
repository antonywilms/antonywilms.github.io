#!/usr/bin/env python3
"""Run one Codex review (or plan critique) in a sandbox Codex itself enforces as read-only.

    python scripts/codex/codex_review.py --scope uncommitted --level 2 --focus "security" --round 1
    python scripts/codex/codex_review.py --scope branch --base main --level 2 --round 1
    python scripts/codex/codex_review.py --mode plan --plan .codex-tmp/plano.md
    python scripts/codex/codex_review.py ... --dry-run      # write the prompt, do not call Codex

What it does, in order:
  1. Builds the patch itself (uncommitted changes, untracked files included, or the branch against
     its merge base), leaving out the paths in config.json "never_send".
  2. Fills the prompt template (config.json "review_prompt" / "plan_prompt") in a single pass:
     a {{KEY}} written inside the patch, the plan or the history is never expanded.
  3. Runs `codex exec - --sandbox read-only --ephemeral --json` with the prompt on stdin, under a
     watchdog (kills after --stall seconds without output or --max seconds in total; retries once).
     Never `codex exec review`: it rejects --sandbox and has returned clean reviews that dropped
     real findings.
  4. Parses the findings and the last `VERDICT:` line, checks the working tree did not change, and
     writes OUT/review.md, OUT/result.json, OUT/prompt.md, OUT/codex.jsonl, OUT/codex.err.

Exit: 0 LGTM (no blocking finding), 10 CHANGES_REQUESTED, 11 BLOCKED,
      12 INCONCLUSIVE (empty, partial, killed, or the verdict contradicts its own findings),
      13 the working tree changed during the read-only run, 2 usage or setup error.

Standard library only; works on Windows, macOS and Linux. Adapted from run_codex.py and
assemble_prompt.py in edwardwilms/ai-skills (MIT).
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import pathlib
import re
import shutil

# Runs git and the Codex CLI with fixed argument lists; no shell, no user text in the command.
import subprocess  # nosec B404
import sys
import time
from typing import NoReturn

HERE = pathlib.Path(__file__).resolve().parent
GIT = shutil.which("git") or "git"
SEVERITIES = {
    "BLOCKER": "BLOCKER",
    "CRITICAL": "BLOCKER",
    "CRÍTICO": "BLOCKER",
    "CRITICO": "BLOCKER",
    "HIGH": "HIGH",
    "ALTO": "HIGH",
    "MEDIUM": "MEDIUM",
    "MÉDIO": "MEDIUM",
    "MEDIO": "MEDIUM",
    "LOW": "LOW",
    "BAIXO": "LOW",
}
FINDING_RE = re.compile(r"^#{2,4}\s*\[(\w+)\]\s*\[(\w+)\]\s*(.*)$", re.M)
VERDICTS = "LGTM|CHANGES_REQUESTED|BLOCKED|APPROVE|APPROVE_WITH_CHANGES|REDO"
VERDICT_RE = re.compile(rf"^\s*\**\s*VERDICT:\s*({VERDICTS})\s*\**\s*$", re.M)


def die(message: str) -> NoReturn:
    """Usage or setup error: exit code 2, as documented."""
    print(message, file=sys.stderr)
    sys.exit(2)


def git(root: pathlib.Path, *args: str, check: bool = True) -> str:
    p = subprocess.run(  # noqa: S603  # nosec B603
        [GIT, "-C", str(root), *args], capture_output=True, check=False
    )
    if check and p.returncode != 0:
        die(f"git {' '.join(args)} failed: {p.stderr.decode('utf-8', 'replace').strip()}")
    return p.stdout.decode("utf-8", "replace")


def tree_state(root: pathlib.Path) -> str:
    """Hash of what a read-only run must not change: status, tracked diff, untracked files."""
    h = hashlib.sha256()
    h.update(git(root, "status", "--porcelain").encode())
    h.update(git(root, "diff", "HEAD", "--binary", check=False).encode())
    for rel in git(root, "ls-files", "--others", "--exclude-standard").splitlines():
        f = root / rel
        if f.is_file():
            h.update(rel.encode())
            h.update(f.read_bytes())
    return h.hexdigest()


def excluded(path: str, patterns: list[str], keep: tuple[str, ...] = (".env.example",)) -> bool:
    path = path.replace("\\", "/")
    if path in keep or path.rsplit("/", 1)[-1] in keep:
        return False
    return any(
        fnmatch.fnmatch(path, p) or path.startswith(p.rstrip("*").rstrip("/") + "/")
        for p in patterns
    )


def build_patch(
    root: pathlib.Path, scope: str, base: str, never_send: list[str], max_file_kb: int
) -> tuple[str, list[str], list[str], str]:
    if scope == "branch":
        mb = git(root, "merge-base", base, "HEAD").strip()
        files = git(root, "diff", "--name-only", f"{mb}...HEAD").splitlines()
        files += git(root, "diff", "--name-only", "HEAD").splitlines()
        rng = [mb]  # merge base -> working tree: commits on the branch plus anything uncommitted
        label = f"branch vs {base} (merge base {mb[:10]}) plus uncommitted changes"
    else:
        files = git(root, "diff", "--name-only", "HEAD").splitlines()
        rng = ["HEAD"]
        label = "uncommitted changes against HEAD"
    files = sorted(set(f for f in files if f))
    untracked = [
        f for f in git(root, "ls-files", "--others", "--exclude-standard").splitlines() if f
    ]
    kept = [f for f in files if not excluded(f, never_send)]
    kept_untracked = [f for f in untracked if not excluded(f, never_send)]
    left_out = sorted(set(files + untracked) - set(kept + kept_untracked))
    parts = []
    if kept:
        parts.append(git(root, "diff", "--no-color", "--no-ext-diff", *rng, "--", *kept))
    for rel in kept_untracked:
        f = root / rel
        if not f.is_file():
            continue
        if f.stat().st_size > max_file_kb * 1024:
            size = f.stat().st_size
            parts.append(
                f"diff --git a/{rel} b/{rel}\n"
                f"new file (too large to inline: {size} bytes; read it in the repo)\n"
            )
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            parts.append(f"diff --git a/{rel} b/{rel}\nnew binary file\n")
            continue
        body = "".join("+" + line + "\n" for line in text.splitlines())
        parts.append(
            f"diff --git a/{rel} b/{rel}\nnew file mode 100644\n--- /dev/null\n+++ b/{rel}\n{body}"
        )
    return "\n".join(p for p in parts if p.strip()), kept + kept_untracked, left_out, label


def fill(template: str, values: dict[str, str]) -> str:
    missing = sorted(set(re.findall(r"\{\{([A-Z_]+)\}\}", template)) - values.keys())
    if missing:
        die(f"template placeholders without values: {missing}")
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values[m.group(1)], template)


def run_codex(
    codex: str,
    prompt: pathlib.Path,
    root: pathlib.Path,
    out: pathlib.Path,
    stall: int,
    max_secs: int,
    label: str,
) -> str:
    cmd = [codex, "exec", "-", "--sandbox", "read-only", "--ephemeral", "--json", "--cd", str(root)]
    jsonl, err = out / "codex.jsonl", out / "codex.err"
    with open(prompt, "rb") as fin, open(jsonl, "wb") as fout, open(err, "wb") as ferr:
        p = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr)  # noqa: S603  # nosec B603
        start = last_change = time.time()
        last_size = 0
        while p.poll() is None:
            time.sleep(5)
            size = jsonl.stat().st_size
            if size > last_size:
                last_size, last_change = size, time.time()
            now = time.time()
            if now - last_change >= stall or now - start >= max_secs:
                idle, total = now - last_change, now - start
                print(
                    f"[{label}] watchdog kill: {idle:.0f}s without output, {total:.0f}s total",
                    file=sys.stderr,
                )
                p.kill()
                p.wait()
                return "killed"
    return "exited"


def parse(out: pathlib.Path) -> tuple[str, str]:
    msgs = []
    for line in (out / "codex.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        item = ev.get("item", {}) if ev.get("type") == "item.completed" else {}
        if item.get("type") == "agent_message" and item.get("text"):
            msgs.append(item["text"])
    if not msgs:
        return "empty", "NO_REVIEW_OUTPUT"
    final = [m for m in msgs if VERDICT_RE.search(m)]
    if final:
        return "ok", final[-1]
    return "partial", "PARTIAL_REVIEW (no VERDICT line):\n\n" + "\n\n---\n\n".join(msgs)


def usage_totals(jsonl: pathlib.Path) -> dict[str, int]:
    """Sum the token counts Codex reports (`turn.completed` events of `codex exec --json`)."""
    keys = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
    total = dict.fromkeys(keys, 0)
    if not jsonl.is_file():
        return total
    for line in jsonl.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        usage = ev.get("usage") if isinstance(ev, dict) else None
        if isinstance(usage, dict):
            for k in keys:
                if isinstance(usage.get(k), int):
                    total[k] += usage[k]
    return total


def log_usage(work: pathlib.Path, kind: str, out: pathlib.Path, outcome: str) -> None:
    """Append this run's token counts to <work_dir>/usage/codex.jsonl for usage_report.py."""
    row = {"ts": round(time.time(), 1), "kind": kind, "outcome": outcome, "out": out.name}
    row.update(usage_totals(out / "codex.jsonl"))
    log = work / "usage" / "codex.jsonl"
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mode", choices=["review", "plan"], default="review")
    ap.add_argument("--scope", choices=["uncommitted", "branch"], default="uncommitted")
    ap.add_argument(
        "--base", default=None, help="base branch for --scope branch (default: config base_branch)"
    )
    ap.add_argument(
        "--level",
        choices=["1", "2"],
        default="2",
        help="1 = general pass only; 2 = general pass plus focus areas",
    )
    ap.add_argument("--focus", action="append", default=[], help="risk focus area (at most 2)")
    ap.add_argument(
        "--plan", default=None, help="approved plan file (default: config plan_file, if it exists)"
    )
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument(
        "--out", default=None, help="output folder (default: <work_dir>/review/round-N)"
    )
    ap.add_argument("--stall", type=int, default=420)
    ap.add_argument("--max", type=int, default=1800)
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="write the prompt and stop: see exactly what would be sent",
    )
    a = ap.parse_args()

    if len(a.focus) > 2:
        die("at most 2 --focus areas per run (usage limit)")
    root = pathlib.Path(git(pathlib.Path.cwd(), "rev-parse", "--show-toplevel").strip())
    cfg = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    work = root / cfg.get("work_dir", ".codex-tmp")
    base = a.base or cfg.get("base_branch", "main")
    out = (
        pathlib.Path(a.out)
        if a.out
        else work / ("plan" if a.mode == "plan" else "review") / f"round-{a.round}"
    )
    out.mkdir(parents=True, exist_ok=True)
    history_file = work / "review" / "history.md"

    plan_path = (
        pathlib.Path(a.plan) if a.plan else root / cfg.get("plan_file", ".codex-tmp/plano.md")
    )
    plan_text = (
        plan_path.read_text(encoding="utf-8")
        if plan_path.is_file()
        else cfg.get("no_plan_text", "NO PLAN PROVIDED")
    )
    if a.mode == "plan" and not plan_path.is_file():
        die(f"plan file not found: {plan_path}")

    if a.mode == "review":
        patch, sent, left_out, scope_label = build_patch(
            root, a.scope, base, cfg.get("never_send", []), cfg.get("max_untracked_kb", 200)
        )
        if not patch.strip():
            die("nothing to review: the patch is empty (after never_send exclusions)")
        (out / "patch.diff").write_text(patch, encoding="utf-8")
        values = {
            "SCOPE": scope_label,
            "LEVEL": a.level,
            "FOCUS": (
                "; ".join(a.focus)
                if (a.focus and a.level == "2")
                else cfg.get("no_focus_text", "none (general pass only)")
            ),
            "PATCH_PATH": str((out / "patch.diff").relative_to(root)).replace("\\", "/"),
            "PATCH": patch,
            "FILES": "\n".join(f"- {f}" for f in sent),
            "LEFT_OUT": "\n".join(f"- {f}" for f in left_out) or "none",
            "PLAN": plan_text,
            "HISTORY": (
                history_file.read_text(encoding="utf-8")
                if history_file.is_file()
                else "none (first round)"
            ),
            "ROUND": str(a.round),
        }
        template = root / cfg["review_prompt"]
    else:
        values = {
            "PLAN": plan_text,
            "ROUND": str(a.round),
            "FOCUS": "; ".join(a.focus) or cfg.get("no_focus_text", "general risks"),
        }
        template = root / cfg["plan_prompt"]

    prompt = fill(template.read_text(encoding="utf-8"), values)
    prompt_file = out / "prompt.md"
    prompt_file.write_text(prompt, encoding="utf-8")
    if a.dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "prompt": str(prompt_file),
                    "bytes": len(prompt.encode()),
                    "left_out": values.get("LEFT_OUT", "n/a"),
                },
                indent=2,
            )
        )
        return

    codex = shutil.which("codex")
    if not codex:
        die("codex not found on PATH (npm install -g @openai/codex, then codex login)")

    before = tree_state(root)
    status, text, run_state = "empty", "NO_REVIEW_OUTPUT", "exited"
    for i, label in enumerate(("codex", "codex-retry")):
        run_state = run_codex(codex, prompt_file, root, out, a.stall, a.max, label)
        status, text = parse(out)
        if status == "ok":
            break
        print(
            f"[{label}] {status} output; {'retrying once' if i == 0 else 'giving up'}",
            file=sys.stderr,
        )
    touched = tree_state(root) != before

    (out / "review.md").write_text(text + "\n", encoding="utf-8")
    findings = []
    for sev, axis, title in FINDING_RE.findall(text):
        norm = SEVERITIES.get(sev.upper())
        if norm:
            findings.append({"severity": norm, "axis": axis.upper(), "title": title.strip()})
    blocking = [f for f in findings if f["severity"] in ("BLOCKER", "HIGH")]
    verdicts = VERDICT_RE.findall(text)
    verdict = verdicts[-1] if verdicts else None

    if touched:
        outcome, code = "TREE_CHANGED", 13
    elif status != "ok" or verdict is None:
        outcome, code = "INCONCLUSIVE", 12
    elif verdict in ("BLOCKED", "REDO"):
        outcome, code = "BLOCKED", 11
    elif verdict in ("LGTM", "APPROVE") and blocking:
        # The verdict contradicts its own findings: never approve on it.
        outcome, code = "INCONCLUSIVE", 12
    elif verdict in ("LGTM", "APPROVE"):
        outcome, code = "LGTM", 0
    else:
        outcome, code = "CHANGES_REQUESTED", 10

    result = {
        "mode": a.mode,
        "round": a.round,
        "outcome": outcome,
        "verdict_line": verdict,
        "parse_status": status,
        "run_state": run_state,
        "blocking": len(blocking),
        "findings": findings,
        "worktree_touched": touched,
        "review": str(out / "review.md"),
        "stderr_tail": (
            (out / "codex.err").read_text(encoding="utf-8", errors="replace")[-1500:]
            if code >= 12
            else ""
        ),
    }
    log_usage(work, a.mode, out, outcome)
    (out / "result.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "stderr_tail"}, indent=2, ensure_ascii=False
        )
    )
    if touched:
        print(
            "WARNING: the working tree changed during a read-only run; "
            "inspect `git status` and `git diff`",
            file=sys.stderr,
        )
    sys.exit(code)


if __name__ == "__main__":
    main()
