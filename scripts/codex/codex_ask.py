#!/usr/bin/env python3
"""Hand Codex the work that fills Claude's context without needing Claude's judgement.

    python scripts/codex/codex_ask.py investigate "Who calls services.criar_atendimento, and how?"
    python scripts/codex/codex_ask.py investigate --file .codex-tmp/ask/question.md
    python scripts/codex/codex_ask.py tests                    # the whole suite
    python scripts/codex/codex_ask.py tests -- apps/core -k slug   # extra runner arguments

investigate  Codex reads the repository in a read-only sandbox and answers the question in a short
             report with file:line evidence. Claude reads the report instead of the files.
tests        This script runs the test command from config.json "test_runner" itself. If the
             tests pass, it prints a short summary and Codex is never called. If they fail, Codex
             reads the log in a read-only sandbox and returns which tests failed and the likely
             cause. Claude gets the summary, not the whole log.

Both write to <work_dir>/ask/<time>-<mode>/ (prompt.md, codex.jsonl, answer.md, tests.log) and add
the run to <work_dir>/usage/codex.jsonl. Codex never writes: the sandbox is read-only and the
working tree is checked before and after.

Exit: 0 answered (investigate) or tests passed (tests), 1 tests failed (diagnosis printed),
      12 Codex gave no usable answer, 13 the working tree changed during the run,
      2 usage or setup error.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil

# Runs the configured test command and the Codex CLI with fixed argument lists; no shell.
import subprocess  # nosec B404
import sys
import time
from typing import Any

from codex_review import HERE, die, fill, git, log_usage, run_codex, tree_state

PRINT_LIMIT = 6000  # characters of Codex's answer printed for Claude; the rest stays in answer.md
LOG_TAIL = 60_000  # characters of the test log quoted in the prompt; Codex can read the full file


def answer(out: pathlib.Path) -> str:
    msgs = []
    for line in (out / "codex.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        item = ev.get("item", {}) if ev.get("type") == "item.completed" else {}
        if item.get("type") == "agent_message" and item.get("text"):
            msgs.append(item["text"])
    return msgs[-1].strip() if msgs else ""


def ask_codex(
    root: pathlib.Path,
    work: pathlib.Path,
    out: pathlib.Path,
    prompt: str,
    kind: str,
    a: argparse.Namespace,
) -> tuple[int, str]:
    prompt_file = out / "prompt.md"
    prompt_file.write_text(prompt, encoding="utf-8")
    if a.dry_run:
        print(json.dumps({"dry_run": True, "prompt": str(prompt_file)}, indent=2))
        sys.exit(0)
    codex = shutil.which("codex")
    if not codex:
        die("codex not found on PATH (npm install -g @openai/codex, then codex login)")
    before = tree_state(root)
    text = ""
    for label in ("codex", "codex-retry"):
        run_codex(codex, prompt_file, root, out, a.stall, a.max, label)
        text = answer(out)
        if text:
            break
        print(
            f"[{label}] no answer; {'retrying once' if label == 'codex' else 'giving up'}",
            file=sys.stderr,
        )
    touched = tree_state(root) != before
    (out / "answer.md").write_text(text + "\n", encoding="utf-8")
    code = 13 if touched else (0 if text else 12)
    log_usage(work, kind, out, {0: "ANSWERED", 12: "INCONCLUSIVE", 13: "TREE_CHANGED"}[code])
    if touched:
        print(
            "WARNING: the working tree changed during a read-only run; inspect `git status`.",
            file=sys.stderr,
        )
    return code, text


def show(text: str, out: pathlib.Path) -> None:
    rel = (out / "answer.md").as_posix()
    if len(text) > PRINT_LIMIT:
        print(text[:PRINT_LIMIT] + f"\n\n[... truncated; full answer in {rel}]")
    else:
        print(text or f"[no answer from Codex; see {out.as_posix()}/codex.err]")


def investigate(
    root: pathlib.Path,
    work: pathlib.Path,
    out: pathlib.Path,
    cfg: dict[str, Any],
    a: argparse.Namespace,
) -> int:
    if a.file:
        question = pathlib.Path(a.file).read_text(encoding="utf-8").strip()
    else:
        question = " ".join(a.question).strip()
    if not question:
        die("give the question as text or with --file")
    prompt = fill(
        (root / cfg.get("investigate_prompt", "docs/codex/investigate-prompt.md")).read_text(
            encoding="utf-8"
        ),
        {"QUESTION": question, "NEVER_SEND": ", ".join(cfg.get("never_send", [])) or "none"},
    )
    code, text = ask_codex(root, work, out, prompt, "investigate", a)
    show(text, out)
    return code


def tests(
    root: pathlib.Path,
    work: pathlib.Path,
    out: pathlib.Path,
    cfg: dict[str, Any],
    a: argparse.Namespace,
) -> int:
    # "suite_runner" runs the whole suite (e.g. Django's parallel runner); "test_runner" is the
    # per-test runner the mutation check also uses.
    configured = cfg.get("suite_runner") or cfg.get("test_runner") or ["{python}", "-m", "pytest"]
    runner = [sys.executable if p == "{python}" else p for p in configured]
    command = runner + a.extra
    log = out / "tests.log"
    start = time.time()
    with log.open("wb") as f:
        done = subprocess.run(  # noqa: S603  # nosec B603
            command, cwd=root, stdout=f, stderr=subprocess.STDOUT, check=False
        )
    secs = time.time() - start
    output = log.read_text(encoding="utf-8", errors="replace")
    tail = "\n".join(output.rstrip().splitlines()[-12:])
    shown = " ".join(command)
    if done.returncode == 0:
        print(f"TESTS PASSED in {secs:.0f}s ({shown}). Last lines:\n{tail}")
        return 0
    if a.no_codex:
        print(
            f"TESTS FAILED (exit {done.returncode}) in {secs:.0f}s ({shown}). "
            f"Full log: {log.as_posix()}\n{tail}"
        )
        return 1
    rel_log = log.relative_to(root).as_posix()
    changed = git(root, "diff", "--name-only", "HEAD").strip() or "none"
    prompt = fill(
        (root / cfg.get("tests_prompt", "docs/codex/tests-prompt.md")).read_text(encoding="utf-8"),
        {
            "COMMAND": shown,
            "EXIT": str(done.returncode),
            "LOG_PATH": rel_log,
            "LOG_TAIL": output[-LOG_TAIL:],
            "CHANGED": changed,
            "NEVER_SEND": ", ".join(cfg.get("never_send", [])) or "none",
        },
    )
    print(f"TESTS FAILED (exit {done.returncode}) in {secs:.0f}s ({shown}). Full log: {rel_log}\n")
    code, text = ask_codex(root, work, out, prompt, "tests", a)
    if code == 0:
        print("Codex diagnosis (verify before fixing):\n")
        show(text, out)
        return 1
    print(f"Codex gave no diagnosis. Last lines of the log:\n{tail}")
    return code


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    inv = sub.add_parser("investigate", help="read-only investigation of the repository")
    inv.add_argument("question", nargs="*")
    inv.add_argument("--file", help="read the question from this file")
    tst = sub.add_parser("tests", help="run the tests; Codex diagnoses failures")
    tst.add_argument("extra", nargs="*", help="extra arguments for the test runner (after --)")
    tst.add_argument("--no-codex", action="store_true", help="only run and summarise")
    for p in (inv, tst):
        p.add_argument("--config", default=str(HERE / "config.json"))
        p.add_argument("--stall", type=int, default=300)
        p.add_argument("--max", type=int, default=1200)
        p.add_argument("--dry-run", action="store_true", help="write the prompt and stop")
    a = ap.parse_args()

    root = pathlib.Path(git(pathlib.Path.cwd(), "rev-parse", "--show-toplevel").strip())
    cfg = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    work = root / cfg.get("work_dir", ".codex-tmp")
    out = work / "ask" / f"{time.strftime('%Y%m%d-%H%M%S')}-{a.mode}"
    out.mkdir(parents=True, exist_ok=True)
    sys.exit(
        investigate(root, work, out, cfg, a)
        if a.mode == "investigate"
        else tests(root, work, out, cfg, a)
    )


if __name__ == "__main__":
    main()
