"""The nutriapp case study in a browser, on the approved build (item 7d, reviews R2-5, AC-11).

The page is not in the real build until the partner approves it (D7), so these tests run on a
build where it is ready, from content whose every word about nutriapp is invented
(conftest.approved_build); the real build follows the same rules (last test).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import expect
from pypdf import PdfReader

from apps.core import services
from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy

from .test_a11y import RUN_AXE, TAGS, summary
from .test_layout import TARGETS, WIDTHS

pytestmark = pytest.mark.e2e

PAGES = ("/work/nutriapp/", "/")


@pytest.mark.parametrize("reduced", [False, True], ids=["motion", "reduced-motion"])
@pytest.mark.parametrize("width", [360, 1440])
@pytest.mark.parametrize("path", PAGES)
def test_no_axe_violation(visit_approved: Any, path: str, width: int, reduced: bool) -> None:
    watched = visit_approved(path, width=width, reduced=reduced)
    result = watched.page.evaluate(RUN_AXE, TAGS)
    assert result["violations"] == [], summary(result["violations"])


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_layout_holds_at_every_width(visit_approved: Any, path: str, width: int) -> None:
    page = visit_approved(path, width=width).page
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    targets = page.evaluate(TARGETS)
    assert [t for t in targets if t["w"] < 44 or t["h"] < 44] == []
    assert [t for t in targets if t["primary"] and t["h"] < 48] == []


@pytest.mark.parametrize("width", [360, 1440])
def test_the_replay_steps_at_one_height(visit_approved: Any, width: int) -> None:
    page = visit_approved("/work/nutriapp/", width=width, reduced=True).page
    stage = page.locator('[data-replay="nutri"]')
    stage.scroll_into_view_if_needed()
    expect(stage.get_by_role("button", name="Play replay")).to_be_hidden()
    step = stage.get_by_role("button", name="Step forward one moment")
    heights = {stage.bounding_box()["height"]}
    for _ in range(12):
        step.click()
        heights.add(stage.bounding_box()["height"])
    assert len(heights) == 1, heights


def test_without_javascript_the_replay_shows_its_last_state(visit_approved: Any) -> None:
    page = visit_approved("/work/nutriapp/", width=390, javascript=False).page
    stage = page.locator('[data-replay="nutri"]')
    expect(stage).to_be_visible()
    assert stage.locator("button").count() == 0
    expect(stage).to_contain_text("Test Patient")
    # The last steps, rendered by the server and visible (not only in a hidden copy): the
    # draft approved and the agenda's last appointment (review TEST-2).
    expect(stage.get_by_text("Invented approved").filter(visible=True).first).to_be_visible()
    expect(stage.get_by_text("Test Person 3").filter(visible=True).first).to_be_visible()


def test_the_approved_builds_inputs_never_reach_the_artifacts(approved_build: Path) -> None:
    """Review SEC-1: the fixture's inputs (an edited copy of the real copy) live outside
    e2e-artifacts; only built pages are there."""
    from .conftest import ARTIFACTS

    assert approved_build.is_relative_to(ARTIFACTS)
    assert list(ARTIFACTS.rglob("*.yaml")) == []
    assert not (ARTIFACTS / "approved-site" / "content").exists()


FOCUS = """
(() => {
  const s = getComputedStyle(document.activeElement);
  return { href: document.activeElement.getAttribute("href"),
           id: document.activeElement.id,
           outline: s.outlineStyle !== "none" && parseFloat(s.outlineWidth) > 0 };
})()
"""


def test_the_skip_link_works_from_the_keyboard_and_shows_its_focus(visit_approved: Any) -> None:
    page = visit_approved("/work/nutriapp/", width=390).page
    page.keyboard.press("Tab")
    focus = page.evaluate(FOCUS)
    assert focus["href"] == "#main"
    assert focus["outline"], "the focused skip link has no visible outline"
    page.keyboard.press("Enter")
    assert page.evaluate(FOCUS)["id"] == "main"
    back = page.get_by_role("link", name="Back to Work")
    assert back.get_attribute("href") == "/#work"


def test_the_replay_runs_from_the_keyboard(visit_approved: Any) -> None:
    """Tab reaches Step with a visible focus, and Enter moves the replay on."""
    page = visit_approved("/work/nutriapp/", width=1440, reduced=True).page
    stage = page.locator('[data-replay="nutri"]')
    step = stage.get_by_role("button", name="Step forward one moment")
    for _ in range(40):
        page.keyboard.press("Tab")
        if step.evaluate("b => b === document.activeElement"):
            break
    else:
        pytest.fail("Tab never reached the Step button")
    assert page.evaluate(FOCUS)["outline"], "the focused Step button has no visible outline"
    before = stage.inner_text()
    page.keyboard.press("Enter")
    expect(stage).not_to_have_text(before)


def test_nothing_real_about_nutriapp_reaches_the_approved_build(approved_build: Path) -> None:
    """Review AC-11: every word about nutriapp in this build is invented, so it may be an
    artifact. Pages, their JSON blocks and the résumé PDF's text are checked."""
    from apps.core.tests.content import real_nutriapp_texts

    texts = [p.read_text(encoding="utf-8") for p in approved_build.rglob("*.html")]
    texts += [page.extract_text() for page in PdfReader(approved_build / "resume.pdf").pages]
    built = " ".join(" ".join(text.split()) for text in texts)
    leaked = [real for real in real_nutriapp_texts() if real in built]
    assert leaked == [], f"{len(leaked)} real text(s) about nutriapp in the approved build"


def test_the_resume_pdf_links_to_a_page_in_the_build(approved_build: Path) -> None:
    """Review R2-2: the PDF's case-study link points at a page the build holds."""
    reader = PdfReader(approved_build / "resume.pdf")
    links = [
        annotation.get_object()["/A"]["/URI"]
        for pdf_page in reader.pages
        for annotation in pdf_page.get("/Annots", [])
        if "/A" in annotation.get_object() and "/URI" in annotation.get_object()["/A"]
    ]
    nutri = [link for link in links if link.endswith("/work/nutriapp/")]
    assert nutri, links
    assert (approved_build / "work" / "nutriapp" / "index.html").is_file()


def test_the_real_build_follows_the_same_rule(visit: Any, site: str) -> None:
    """The real build follows the rules, not today's state: the page, Home's panel and its link
    with case_study_ready; the stage and its JSON with nutri_ready as well (review AC-8)."""
    book = load_factbook()
    ready = services.case_study_ready(book, "nutriapp", show_drafts=False)
    staged = ready and services.nutri_ready(book, load_copy(book=book), show_drafts=False)
    home = visit("/", width=1440).page
    assert (home.locator("#project-nutriapp").count() == 1) is ready
    assert (home.locator('a[href="/work/nutriapp/"]').count() > 0) is ready
    assert (home.locator('[data-replay="nutri"]').count() == 1) is staged
    assert (home.locator("#nu-replay-data").count() == 1) is staged
    response = home.request.get(site + "/work/nutriapp/")
    assert (response.status == 200) is ready
