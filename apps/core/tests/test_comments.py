"""The code explains itself to a reader of the public repository: comments say why in words,
never by an internal planning id (a phase item, a review round, a finding's code). Those ids
belong to PLANNING.md, CHANGELOG.md and docs/, which keep them."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FOLDERS = ("apps", "config", "scripts", "static/js", "assets/css", "templates")
SUFFIXES = {".py", ".js", ".css", ".html"}

PLANNING_ID = re.compile(
    r"V\.7"
    r"|\bitem [3-7][a-d]?[0-9]?\b"
    r"|\b7[a-d]-[0-9]\b"
    r"|\b(?:AC|TEST|SEC)-[0-9]+\b"
    r"|\bF-[0-9]+\b"
    r"|\bR[0-9]-[0-9]\b"
    r"|\bD(?:[4-9]|1[01])\b"
    r"|\b[Rr]eview (?:round|PR|7)"
    r"|(?<!-)\bround [0-9]\b"
    r"|\bPR [0-9]\b"
)


def planning_ids(text: str) -> list[str]:
    return [m.group(0) for m in PLANNING_ID.finditer(text)]


def test_the_pattern_finds_each_kind_of_id() -> None:
    sample = "(V.7 item 6b) (item 7d) (review 7d-3 F-2) (AC-5) (round 2) (D7) (R2-5) (PR 1)"
    assert len(planning_ids(sample)) >= 8
    # A command-line flag and ordinary words are not ids.
    assert planning_ids("codex_review.py --round 1; the first item; ADR-0006; AC power") == []


def test_no_code_comment_names_an_internal_planning_id() -> None:
    found = [
        f"{path.relative_to(ROOT)}:{n}: {', '.join(ids)}"
        for folder in FOLDERS
        for path in sorted((ROOT / folder).rglob("*"))
        if path.suffix in SUFFIXES and path != Path(__file__).resolve()
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if (ids := planning_ids(line))
    ]
    assert found == [], "\n".join(found)
