#!/usr/bin/env python3
"""Mutation check: do the new tests fail when the production change is taken away?

    python scripts/codex/mutation_check.py --tests app/tests/test_services.py::test_duplicate
    python scripts/codex/mutation_check.py --scope branch --tests apps/core/tests/test_facts.py

A regression test that still passes without its fix proves nothing. This script:
  1. creates a throwaway git worktree at the BASE (HEAD for uncommitted changes, the merge base
     for --scope branch), so it holds the old production code;
  2. copies the test files you name (plus --also files, e.g. a changed conftest) from your working
     tree into it, and the local-only files in config.json "mutation_copy" (e.g. .env);
  3. runs those tests there with the runner in config.json "test_runner";
  4. removes the worktree and proves your working tree did not change.

Every named test must FAIL on the base. Exit: 0 all failed (good), 1 at least one passed on the
base (weak test), 3 inconclusive (collection/import errors only, or nothing ran: narrow the
selection), 2 setup error. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil

# Runs git and the project test runner with fixed argument lists; no shell.
import subprocess  # nosec B404
import sys
import tempfile

# Parses only the JUnit report that this script just had pytest write locally.
import xml.etree.ElementTree as ET  # nosec B405

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from codex_review import git, tree_state  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tests", nargs="+", required=True, help="pytest node ids or test files")
    ap.add_argument(
        "--also", nargs="*", default=[], help="extra files to copy from the working tree"
    )
    ap.add_argument("--scope", choices=["uncommitted", "branch"], default="uncommitted")
    ap.add_argument("--base", default=None)
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument("--timeout", type=int, default=1200, help="seconds (time-box: 20 minutes)")
    a = ap.parse_args()

    root = pathlib.Path(git(pathlib.Path.cwd(), "rev-parse", "--show-toplevel").strip())
    cfg = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    base = a.base or cfg.get("base_branch", "main")
    base_sha = (
        git(root, "rev-parse", "HEAD").strip()
        if a.scope == "uncommitted"
        else git(root, "merge-base", base, "HEAD").strip()
    )
    runner = [
        sys.executable if part == "{python}" else part
        for part in cfg.get("test_runner", ["{python}", "-m", "pytest"])
    ]

    before = tree_state(root)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="mutation-"))
    wt = tmp / "wt"
    git(root, "worktree", "add", "--detach", str(wt), base_sha)
    report = {"base": base_sha[:10], "tests": a.tests, "results": {}, "outcome": None}
    try:
        files = sorted({t.split("::")[0] for t in a.tests} | set(a.also))
        for rel in files + [f for f in cfg.get("mutation_copy", []) if (root / f).is_file()]:
            src, dst = root / rel, wt / rel
            if not src.is_file():
                sys.exit(f"not a file in the working tree: {rel}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        xml_path = tmp / "junit.xml"
        cmd = [*runner, "-p", "no:cacheprovider", f"--junitxml={xml_path}", *a.tests]
        try:
            p = subprocess.run(  # noqa: S603  # nosec B603
                cmd, cwd=wt, capture_output=True, timeout=a.timeout, check=False
            )
        except subprocess.TimeoutExpired:
            report["outcome"] = "NOT_RUN (time-box reached)"
            print(json.dumps(report, indent=2))
            sys.exit(3)
        tail = p.stdout.decode("utf-8", "replace")[-3000:]
        if not xml_path.is_file():
            report.update(outcome="INCONCLUSIVE (pytest produced no report)", output_tail=tail)
            print(json.dumps(report, indent=2))
            sys.exit(3)
        passed, failed, errored = [], [], []
        tree = ET.parse(xml_path)  # noqa: S314  # nosec B314
        for case in tree.getroot().iter("testcase"):
            name = f"{case.get('classname')}::{case.get('name')}"
            if case.find("failure") is not None:
                failed.append(name)
            elif case.find("error") is not None:
                errored.append(name)
            elif case.find("skipped") is None:
                passed.append(name)
        collection_errors = "error" in tail.lower() and not (passed or failed)
        report["results"] = {
            "failed_on_base (good)": failed,
            "passed_on_base (weak)": passed,
            "errors (narrow the selection)": errored,
        }
        if passed:
            report["outcome"], code = "WEAK_TESTS", 1
        elif failed and not errored:
            report["outcome"], code = "PASS", 0
        elif failed:
            report["outcome"], code = "PARTIAL (some tests only errored)", 3
        else:
            report["outcome"], code = "INCONCLUSIVE (collection or import errors only)", 3
            if collection_errors:
                report["output_tail"] = tail
    finally:
        git(root, "worktree", "remove", "--force", str(wt), check=False)
        git(root, "worktree", "prune", check=False)
        shutil.rmtree(tmp, ignore_errors=True)
    if tree_state(root) != before:
        report["warning"] = "PRIMARY TREE CHANGED during the mutation check: inspect git status"
        code = 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    sys.exit(code)


if __name__ == "__main__":
    main()
