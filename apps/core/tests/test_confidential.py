"""Nothing confidential about nutriapp in the portfolio's content (item 7d, plan AC-2 and R2-1).

The terms themselves are confidential, so the real list lives outside the repository
(``.codex-tmp/nutriapp-deny.txt``, ignored by git) and a finding names only the term's number
and the file. Where the list is absent (CI) the check is proven on a synthetic marker, and the
real scan is skipped with a note.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
import yaml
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


class _Text(HTMLParser):
    """The text a page shows: entities decoded, tags dropped, script data kept; and each
    attribute value, decoded, since ``alt`` and ``aria-label`` are read aloud too."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.values: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.values += [value for _, value in attrs if value]

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def html_holds(html: str, term: str) -> bool:
    """Whether a page holds ``term`` in its markup or in the text it shows, whatever the case
    and the spacing: an entity (``&amp;``) or a tag inside the term does not hide it (review
    7d-1 round 2, AC-3), nor an entity in an attribute value (review PR 1, round 2). The
    preview scan and the published-site scan both use it."""
    parser = _Text()
    parser.feed(html)
    parser.close()
    wanted = " ".join(term.split()).casefold()
    return any(
        wanted in " ".join(text.split()).casefold()
        for text in (html, "".join(parser.parts), *parser.values)
    )


def rendered_findings(client: Client, terms: list[str]) -> list[str]:
    """``term #N in <page>`` for each term on a rendered page that exists."""
    found = []
    for path in RENDERED:
        response = client.get(path)
        if response.status_code != 200:
            continue
        html = response.content.decode()
        found += [
            f"term #{n} in {path}" for n, term in enumerate(terms, 1) if html_holds(html, term)
        ]
    return found


def test_a_term_behind_an_entity_or_split_by_a_tag_is_found() -> None:
    assert html_holds("<p>ZZ &amp; SYNTHETIC</p>", "zz & synthetic")
    assert html_holds("<p>ZZ <strong>SYNTHETIC</strong></p>", "ZZ SYNTHETIC")
    assert html_holds(
        '<script type="application/json">{"a": "ZZ SYNTHETIC"}</script>', "ZZ SYNTHETIC"
    )
    assert not html_holds("<p>ZZ</p><p>OTHER</p>", "ZZ SYNTHETIC")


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


# A file path, a file name or a commit id from nutriapp's private code (review 7d-1 SEC-1,
# round 2 TEST-2): a path separator, any name.ext, or a run of 7 to 40 hex digits holding a
# digit, in any case. The project documents a ref may name are listed.
PRIVATE_REF = re.compile(
    r"[/\\]|\b[\w-]+\.[a-z0-9]{1,5}\b|\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b", re.IGNORECASE
)
PUBLIC_DOCS = ("README.md", "PLANNING.md")


def private_refs(facts: list[dict[str, Any]]) -> list[str]:
    def private(ref: str) -> bool:
        for doc in PUBLIC_DOCS:
            ref = ref.replace(doc, "")
        return bool(PRIVATE_REF.search(ref))

    return [
        fact["id"]
        for fact in facts
        if fact["id"].startswith("nutriapp") and private(fact["evidence"]["ref"])
    ]


def test_a_path_or_commit_in_a_nutriapp_ref_is_found() -> None:
    def fact(ref: str) -> dict[str, Any]:
        return {"id": "nutriapp-x", "evidence": {"ref": ref}}

    for ref in (
        "nutriapp private repository, ADR-0014",
        "nutriapp private repository, README.md and PLANNING.md",
        "Confirmed by Antony, 2026-11-25 (nutriapp private repository)",
        "nutriapp private repository, ADR-0001 to ADR-0036",
    ):
        assert private_refs([fact(ref)]) == [], ref
    for ref in (
        "ADR-0014; app/flow.py",
        "see core/",
        "commit 4763432",
        "commit ABCDEF1234",
        "package.json",
        "static\\x.js",
    ):
        assert private_refs([fact(ref)]) == ["nutriapp-x"], ref


def test_nutriapp_evidence_names_no_private_path_or_commit() -> None:
    """The facts file is public: its nutriapp evidence names ADRs and documents, not where the
    private code lives (the full references stay outside the repository)."""
    facts = yaml.safe_load((ROOT / "content" / "facts.yaml").read_text(encoding="utf-8"))
    assert private_refs(facts["facts"]) == []
