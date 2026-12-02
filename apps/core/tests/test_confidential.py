"""Nothing confidential about nutriapp in the portfolio's content (item 7d, plan AC-2 and R2-1).

The terms themselves are confidential, so the real list lives outside the repository
(``.codex-tmp/nutriapp-deny.txt``, ignored by git) and a finding names only the term's number
and the file. Where the list is absent (CI) the check is proven on a synthetic marker, and the
real scan is skipped with a note.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from django.test import Client

from apps.core.tests.content import FACTS, use_content

ROOT = Path(__file__).resolve().parents[3]
PRIVATE_LIST = ROOT / ".codex-tmp" / "nutriapp-deny.txt"
SCANNED = (
    "content/facts.yaml",
    "content/copy/*.yaml",
    "docs/copy/*.md",
    "templates/**/*.html",
)
MARKER = "ZZ-SYNTHETIC-CONFIDENTIAL-MARKER"
# The pages as the local preview renders them, drafts included, with the replays' JSON blocks:
# words put together at render time are checked too (review AC-2).
RENDERED = ("/", "/resume/", "/work/quizlive/", "/work/nutriapp/")


def terms_from(text: str) -> list[str]:
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def scanned_files(root: Path) -> list[Path]:
    return sorted({path for pattern in SCANNED for path in root.glob(pattern) if path.is_file()})


def findings(root: Path, terms: list[str]) -> list[str]:
    """``term #N in <file>`` for each term found, case-insensitive: never the term itself."""
    found = []
    for path in scanned_files(root):
        text = path.read_text(encoding="utf-8").casefold()
        for number, term in enumerate(terms, start=1):
            if term.casefold() in text:
                found.append(f"term #{number} in {path.relative_to(root).as_posix()}")
    return found


def test_a_planted_marker_is_found_and_named_by_number_only(tmp_path: Path) -> None:
    (tmp_path / "content" / "copy").mkdir(parents=True)
    (tmp_path / "content" / "facts.yaml").write_text("facts: []\n", encoding="utf-8")
    (tmp_path / "content" / "copy" / "work.yaml").write_text(
        f"a: text with {MARKER.lower()} inside\n", encoding="utf-8"
    )
    result = findings(tmp_path, ["unrelated", MARKER])
    assert result == ["term #2 in content/copy/work.yaml"]
    assert MARKER not in " ".join(result)


def test_comments_and_blank_lines_are_not_terms() -> None:
    assert terms_from("# a comment\n\n  one  \n# another\ntwo\n") == ["one", "two"]


def test_the_scan_covers_facts_copy_scripts_and_templates() -> None:
    files = {path.relative_to(ROOT).as_posix() for path in scanned_files(ROOT)}
    assert "content/facts.yaml" in files
    assert "content/copy/home.yaml" in files
    assert "docs/copy/work-quizlive.md" in files
    assert "templates/work/nutriapp.html" in files


def test_no_confidential_term_in_the_content() -> None:
    if not PRIVATE_LIST.is_file():
        pytest.skip("the private term list is not here (CI); the marker test proves the check")
    terms = terms_from(PRIVATE_LIST.read_text(encoding="utf-8"))
    assert terms, "the private term list is empty"
    assert findings(ROOT, terms) == []


def rendered_findings(client: Client, terms: list[str]) -> list[str]:
    """``term #N in <page>`` for each term on a rendered page that exists."""
    found = []
    for path in RENDERED:
        response = client.get(path)
        if response.status_code != 200:
            continue
        text = response.content.decode().casefold()
        found += [
            f"term #{n} in {path}" for n, term in enumerate(terms, 1) if term.casefold() in text
        ]
    return found


def test_a_marker_only_in_the_rendered_page_is_found(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """No source file under the repository holds the marker; the rendered Home does."""
    # Home's eyebrow fills {location} from the profile at render time: the marker exists only
    # in the rendered page, put together there (review AC-2).
    use_content(
        settings, tmp_path, facts=FACTS.replace("location: Testville", f"location: {MARKER}")
    )
    settings.FACTS_SHOW_DRAFTS = True
    assert findings(ROOT, [MARKER]) == []
    assert rendered_findings(client, ["unrelated", MARKER]) == ["term #2 in /"]


@pytest.mark.usefixtures("nutriapp_problem_placeholder")
def test_no_confidential_term_in_the_rendered_preview(client: Client, settings: Any) -> None:
    if not PRIVATE_LIST.is_file():
        pytest.skip("the private term list is not here (CI); the marker test proves the check")
    settings.FACTS_SHOW_DRAFTS = True
    terms = terms_from(PRIVATE_LIST.read_text(encoding="utf-8"))
    assert rendered_findings(client, terms) == []
