"""The résumé page (docs/copy/resume.md).



Every statement is a fact rendered word for word, so these tests check what the page draws from

the facts: each section, a draft fact's line hidden in production, a section left empty not drawn,

and contact links that exist only when their destination does.

"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any
from unittest import mock

import pytest
import yaml
from django.test import Client
from django.urls import reverse

from apps.core import services
from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy

ROOT = Path(__file__).resolve().parents[3]

FACTS_FILE = ROOT / "content" / "facts.yaml"

COPY_DIR = ROOT / "content" / "copy"

RESUME_MD = ROOT / "docs" / "copy" / "resume.md"


def resume(client: Client) -> str:

    response = client.get(reverse("resume"))

    assert response.status_code == 200

    return response.content.decode()


def article(page: str) -> str:

    return page[page.index('<article class="resume"') : page.index("</article>")]


def facts_with(tmp_path: Path, settings: Any, **changes: dict[str, Any]) -> None:
    """The real facts, with some changed (``skills_backend={"status": "draft"}``)."""

    # settings.FACTS_FILE: the real facts, or apps/conftest.py's copy with nutriapp-problem.
    raw = yaml.safe_load(Path(settings.FACTS_FILE).read_text(encoding="utf-8"))

    wanted = {key.replace("_", "-"): value for key, value in changes.items()}

    for fact in raw["facts"]:
        fact.update(wanted.get(fact["id"], {}))

    target = tmp_path / "facts.yaml"

    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")

    settings.FACTS_FILE = target


def words(page: str) -> str:
    """The page's text as a reader sees it: no tags, plain spaces and apostrophes."""

    text = html.unescape(re.sub(r"<[^>]+>", "", page))

    return " ".join(text.replace(chr(0x00A0), " ").replace(chr(0x2019), "'").split())


def claim(fact_id: str) -> str:
    """A fact's claim, the way the page sets it: the start of it, before any typography."""

    fact = next(f for f in load_factbook(FACTS_FILE).facts if f.id == fact_id)

    return " ".join(fact.claim.split())[:30]


def test_the_copy_is_quoted_from_the_script() -> None:
    """Every sentence the résumé writes itself is word for word in the fact-checked script."""

    script = " ".join(RESUME_MD.read_text(encoding="utf-8").split())

    copy = load_copy(COPY_DIR, load_factbook(FACTS_FILE))

    entries = copy.group("resume")

    assert entries

    for key, entry in entries.items():
        if entry.verbatim is None:
            assert entry.text in script, f"resume.{key}: {entry.text!r} is not in resume.md"


def test_every_section_renders_in_order(client: Client, settings: Any) -> None:

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    headings = ["Availability", "Skills", "Projects", "Career", "Education", "Languages"]

    positions = [page.index(f">{heading}</h2>") for heading in headings]

    assert positions == sorted(positions)

    assert "<h1" in page

    for fact_id in ("skills-backend", "quizlive-what", "career-volvo", "education-ufpr"):
        assert claim(fact_id) in words(page), fact_id


def test_quizlive_reads_in_order_of_time_with_its_author(client: Client, settings: Any) -> None:
    """The 2023 prototype, then the 2026 rebuild, then whose rebuild it is (fact-checker)."""

    settings.FACTS_SHOW_DRAFTS = False

    page = words(article(resume(client)))

    order = [page.index(claim(f)) for f in ("quizlive-origin", "quizlive-rebuild", "quizlive-role")]

    assert order == sorted(order)


def test_a_draft_fact_hides_its_line_in_production(
    client: Client, settings: Any, tmp_path: Path
) -> None:

    facts_with(tmp_path, settings, skills_backend={"status": "draft"})

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    assert claim("skills-backend") not in words(page)

    assert claim("skills-frontend") in words(page)

    assert "draft-badge" not in page


def test_the_preview_shows_a_draft_with_its_badge(
    client: Client, settings: Any, tmp_path: Path
) -> None:

    facts_with(tmp_path, settings, skills_backend={"status": "draft"})

    settings.FACTS_SHOW_DRAFTS = True

    page = article(resume(client))

    assert claim("skills-backend") in words(page)

    assert "draft-badge" in page


def test_a_section_without_a_line_is_not_drawn(
    client: Client, settings: Any, tmp_path: Path
) -> None:

    languages = ("english", "portuguese", "spanish", "german")

    hidden = {f"skills_language_{name}": {"status": "draft"} for name in languages}

    facts_with(tmp_path, settings, **hidden)

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    assert ">Languages</h2>" not in page

    assert ">Education</h2>" in page


def test_a_role_without_a_line_is_not_drawn(client: Client, settings: Any, tmp_path: Path) -> None:

    facts_with(tmp_path, settings, career_volvo={"status": "draft"})

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    assert ">Volvo Group" not in page

    assert ">Electrolux Group" in page


@pytest.mark.usefixtures("no_contact_links")
def test_contacts_exist_only_with_their_destination(client: Client, settings: Any) -> None:
    """A résumé holds no dashed placeholder: an unset email or GitHub is left out."""

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    assert "mailto:" not in page

    assert ">GitHub</a>" not in page

    assert "https://www.linkedin.com/in/antony-wilms/" in page

    assert "is-unset" not in page

    settings.SITE_LINKS = {**settings.SITE_LINKS, "email": "someone@example.com"}

    assert 'href="mailto:someone@example.com"' in article(resume(client))


def test_the_case_study_is_linked_once_its_page_exists(client: Client, settings: Any) -> None:
    """QuizLive's entry links to its case study."""
    settings.FACTS_SHOW_DRAFTS = False

    link = '<a href="/work/quizlive/" class="link resume-link">Case study</a>'
    assert link in article(resume(client))


@pytest.mark.usefixtures("nutriapp_hidden")
def test_a_link_to_a_page_that_does_not_exist_yet_is_left_out(
    client: Client, settings: Any
) -> None:
    """Without the route, the résumé holds no dashed placeholder: the line is left out."""
    settings.FACTS_SHOW_DRAFTS = False

    with mock.patch.dict(services.DESTINATIONS, {"case_quizlive": "page:no_such_page"}):
        assert "Case study" not in article(resume(client))


def test_the_page_offers_the_pdf(client: Client, settings: Any) -> None:
    """A real link, no JavaScript needed."""
    settings.FACTS_SHOW_DRAFTS = False
    page = article(resume(client))
    assert (
        '<p class="resume-pdf"><a href="/resume.pdf" class="btn btn-primary">Download PDF</a></p>'
        in page
    )
    assert "resume-generated" not in page  # the PDF's own last line stays in the PDF


def test_each_certificate_links_to_its_own_evidence(client: Client, settings: Any) -> None:

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    book = load_factbook(FACTS_FILE)

    courses = {"education-cs50x": "CS50x", "education-cs50p": "CS50P", "education-cs50w": "CS50W"}

    for fact_id, course in courses.items():
        url = next(f for f in book.facts if f.id == fact_id).evidence.ref

        # Each link names its course, so a screen reader's list of links tells them apart.

        assert f'<a href="{url}" class="link">{course} certificate</a>' in page, fact_id


# --- the two entries that cite drafts (Codex review) ------------------------------------


NUTRI_FACTS = (
    "nutriapp-what",
    "nutriapp-ai",
    "nutriapp-role",
    "nutriapp-transcription",
    "nutriapp-ai-sources",
    "nutriapp-dose-flag",
    "nutriapp-meal-plan-totals",
    "nutriapp-agenda",
)


@pytest.mark.usefixtures("nutriapp_problem_placeholder")
def test_the_preview_shows_nutriapp_first_and_the_yellow_belt_with_badges(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    # The Yellow Belt is approved since 2026-12-06: made a draft here, the example of one.
    facts_with(tmp_path, settings, education_lean_six_sigma_yellow_belt={"status": "draft"})
    settings.FACTS_SHOW_DRAFTS = True

    page = article(resume(client))

    text = words(page)

    assert text.index(claim("nutriapp-what")) < text.index(claim("quizlive-what"))

    belt = next(
        item for item in re.findall(r"<li>.*?</li>", page, re.S) if "Yellow Belt, Seta" in item
    )

    assert "draft-badge" in belt

    projects = page[page.index('id="resume-projects"') : page.index('id="resume-experience"')]

    nutriapp = projects[: projects.index(claim("quizlive-what")[:20])]

    # Approved since 2026-12-02: the entry carries no draft badge.
    assert "draft-badge" not in nutriapp


@pytest.mark.usefixtures("nutriapp_hidden")
def test_production_shows_neither_draft_entry(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    facts_with(tmp_path, settings, education_lean_six_sigma_yellow_belt={"status": "draft"})
    settings.FACTS_SHOW_DRAFTS = False

    text = words(article(resume(client)))

    assert "nutriapp" not in text

    assert claim("education-lean-six-sigma-yellow-belt") not in text


@pytest.mark.usefixtures("nutriapp_problem_placeholder")
def test_one_approved_nutriapp_fact_does_not_let_the_entry_through(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """nutriapp's entry waits for its case study: what it is, the problem and the role
    approved, or no entry."""

    approved = {f.replace("-", "_"): {"status": "approved"} for f in NUTRI_FACTS[:3]}

    # The problem fact a draft: the case study not ready, whatever else is approved.
    facts_with(tmp_path, settings, nutriapp_problem={"status": "draft"}, **approved)

    settings.FACTS_SHOW_DRAFTS = False

    assert "nutriapp" not in words(article(resume(client)))

    everything = {f.replace("-", "_"): {"status": "approved"} for f in NUTRI_FACTS}
    everything["nutriapp_problem"] = {"status": "approved"}

    facts_with(tmp_path, settings, **everything)

    assert claim("nutriapp-what") in words(article(resume(client)))


def test_the_header_links_to_the_resume_and_marks_it_current(client: Client, settings: Any) -> None:

    settings.FACTS_SHOW_DRAFTS = False

    page = resume(client)

    header = page[page.index('<header class="site-header') : page.index("</header>")]

    assert 'href="/resume/" class="site-nav-link" aria-current="page">Résumé<' in header

    home = client.get("/").content.decode()

    assert 'href="/resume/" class="site-nav-link">Résumé<' in home


def test_the_page_holds_no_script_and_no_inline_style(client: Client, settings: Any) -> None:

    settings.FACTS_SHOW_DRAFTS = False

    page = resume(client)

    assert "<script" not in page

    assert "style=" not in page


def test_a_draft_profile_leaves_a_heading_but_no_name(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """The page's h1 is never empty."""

    raw = yaml.safe_load(FACTS_FILE.read_text(encoding="utf-8"))

    raw["profile"]["status"] = "draft"

    target = tmp_path / "facts.yaml"

    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")

    settings.FACTS_FILE = target

    settings.FACTS_SHOW_DRAFTS = False

    page = article(resume(client))

    assert '<h1 class="resume-name" id="resume-name">Résumé</h1>' in page

    assert "Antony Wilms" not in page


def test_home_contact_leads_to_the_resume(client: Client, settings: Any) -> None:
    """On a phone the header's links are hidden (ADR-0010): Contact is the way there."""

    settings.FACTS_SHOW_DRAFTS = False

    home = client.get("/").content.decode()

    contact = home[
        home.index('id="contact"') : home.index("</section>", home.index('id="contact"'))
    ]

    assert '<a href="/resume/" class="btn btn-outline-on-navy">Résumé</a>' in contact
