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
from apps.core.tests.test_confidential import MARKER, PRIVATE_LIST, html_holds, terms_from

from .conftest import BUILD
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


# The share of the recording's timeline still behind the cover (1: nothing recorded yet).
COVER = """w => parseFloat(getComputedStyle(w, '::after').width) / w.clientWidth"""


def step_to_the_recording(stage: Any) -> None:
    step = stage.get_by_role("button", name="Step forward one moment")
    for _ in range(30):
        step.click()
        if "is-recording" in (stage.get_attribute("class") or ""):
            return
    pytest.fail("Step never reached the recording")


def test_the_recording_timeline_follows_the_replay_clock(visit_approved: Any) -> None:
    """Review 7d-1 AC-7 (rounds 1 and 2): the timeline follows the replay's clock. Step lands on
    the recording just begun; Play from there never goes back; a pause, even mid-glide, holds
    the playhead within one tick of where it was, and a resume goes on instead of restarting."""
    page = visit_approved("/work/nutriapp/", width=1440).page
    stage = page.locator('[data-replay="nutri"]')
    stage.scroll_into_view_if_needed()
    wave = stage.locator('[data-nu="wave"]')
    step_to_the_recording(stage)
    page.wait_for_timeout(400)  # past the glide into the recording
    assert wave.evaluate(COVER) == pytest.approx(1, abs=0.01)

    stage.get_by_role("button", name="Play replay").click()
    covers = []
    for _ in range(9):
        page.wait_for_timeout(100)
        covers.append(wave.evaluate(COVER))
    assert covers == sorted(covers, reverse=True), f"Play after Step went back: {covers}"

    stage.get_by_role("button", name="Pause replay").click()
    at_pause = wave.evaluate(COVER)
    page.wait_for_timeout(400)
    held = wave.evaluate(COVER)
    assert 0.1 < held < 0.9, held
    assert at_pause - held <= 0.11, "the pause jumped more than one tick"
    page.wait_for_timeout(600)
    assert wave.evaluate(COVER) == pytest.approx(held, abs=0.01), "the pause did not hold"

    stage.get_by_role("button", name="Play replay").click()
    page.wait_for_timeout(300)
    assert wave.evaluate(COVER) < held, "the resume started the fill again"


def test_the_timeline_stands_still_under_reduced_motion(visit_approved: Any) -> None:
    """Without motion: whole when the page opens (the recording stopped), just begun at once
    when Step reaches the recording, with no glide."""
    page = visit_approved("/work/nutriapp/", width=1440, reduced=True).page
    stage = page.locator('[data-replay="nutri"]')
    stage.scroll_into_view_if_needed()
    wave = stage.locator('[data-nu="wave"]')
    assert wave.evaluate(COVER) == 0
    step_to_the_recording(stage)
    # The site's reduced-motion reset turns every transition into 0.01 ms: one frame later the
    # timeline stands where it is.
    page.wait_for_timeout(50)
    assert wave.evaluate(COVER) == pytest.approx(1, abs=0.01)
    # No glide to see.
    glide = wave.evaluate("w => parseFloat(getComputedStyle(w, '::after').transitionDuration)")
    assert glide < 0.001, glide


def test_without_javascript_the_recording_is_whole(visit_approved: Any) -> None:
    page = visit_approved("/work/nutriapp/", width=1440, javascript=False).page
    assert page.locator('[data-nu="wave"]').evaluate(COVER) == 0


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
    # The hero's tests tile is there, invented (review PR 1, TEST-1).
    assert "Invented stat tests value" in built
    assert "Invented stat tests label" in built
    # The real app's screenshots show its real interface: this build draws none, so it ships
    # none (review 7d-3 F-2).
    assert not (approved_build / "static" / "img" / "nutriapp").exists()


def build_findings(build: Path, terms: list[str]) -> list[str]:
    """``term #N in <file>`` for each private term in the published files (pages, scripts,
    data) or the résumé PDF's text: never the term itself (review 7d-1 AC-3)."""
    texts = {
        path.relative_to(build).as_posix(): path.read_text(encoding="utf-8", errors="ignore")
        for pattern in ("*.html", "*.js", "*.json", "*.txt", "*.xml")
        for path in build.rglob(pattern)
    }
    if (build / "resume.pdf").is_file():
        pdf = PdfReader(build / "resume.pdf")
        texts["resume.pdf"] = " ".join(page.extract_text() for page in pdf.pages)
    return [
        f"term #{n} in {name}"
        for name, text in sorted(texts.items())
        for n, term in enumerate(terms, 1)
        if html_holds(text, term)
    ]


def test_a_marker_in_a_published_file_is_found(tmp_path: Path, approved_build: Path) -> None:
    """The scan reads the published files and the PDF's text, and names the term by number."""
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "index.html").write_text(f"<p>{MARKER}</p>", encoding="utf-8")
    assert build_findings(tmp_path, ["unrelated", MARKER]) == ["term #2 in work/index.html"]
    # A term the page shows, written with an entity and split by a tag (round 2, AC-3).
    (tmp_path / "work" / "index.html").write_text("<p>ZZ &amp; <b>SYN</b></p>", encoding="utf-8")
    assert build_findings(tmp_path, ["ZZ & SYN"]) == ["term #1 in work/index.html"]
    # A word only the PDF holds is found there (the approved build's PDF names its person).
    words = PdfReader(approved_build / "resume.pdf").pages[0].extract_text().split()
    assert "term #1 in resume.pdf" in build_findings(approved_build, [words[0]])


def test_no_confidential_term_in_the_published_site() -> None:
    if not PRIVATE_LIST.is_file():
        pytest.skip("the private term list is not here (CI); the marker test proves the check")
    terms = terms_from(PRIVATE_LIST.read_text(encoding="utf-8"))
    assert build_findings(BUILD, terms) == []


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


def real_case_study(visit: Any, width: int) -> Any:
    if not (BUILD / "work" / "nutriapp" / "index.html").is_file():
        pytest.skip("the real build has no nutriapp case study (test_the_real_build_follows...)")
    page = visit("/work/nutriapp/", width=width).page
    gallery = page.locator("#case-screens")
    if gallery.count() == 0:
        pytest.skip("the real case study draws no screens: their facts may not be shown")
    return page


def loaded_src(page: Any, image: Any) -> str:
    """The file a lazy image took, once scrolled to (polled: the page's CSP refuses eval)."""
    image.scroll_into_view_if_needed()
    for _ in range(50):
        if image.evaluate("img => img.complete && img.currentSrc !== ''"):
            break
        page.wait_for_timeout(100)
    return str(image.evaluate("img => img.currentSrc"))


def test_a_grid_screen_takes_half_the_column_and_its_file(visit: Any) -> None:
    """Review 7d-3 TEST-2: on a wide screen a grid screen is half the column (less the gap) and
    takes the 720 file; a CSS change that put it across the column would fail here."""
    page = real_case_study(visit, 1440)
    lead = page.locator(".shot img").first
    second = page.locator(".shot img").nth(1)
    lead_width = lead.evaluate("img => img.getBoundingClientRect().width")
    width = second.evaluate("img => img.getBoundingClientRect().width")
    assert width < lead_width / 2, (width, lead_width)
    assert "-720." in loaded_src(page, second)


def test_every_screen_link_takes_the_keyboard_with_a_visible_focus(visit: Any) -> None:
    """Review 7d-3 AC-5: Tab reaches each of the screens' links, each shows its focus, and each
    is named by its image's description."""
    page = real_case_study(visit, 1440)
    links = page.locator(".shot-link")
    count = links.count()
    assert count == 5
    reached = 0
    for _ in range(80):
        page.keyboard.press("Tab")
        if page.evaluate("document.activeElement.classList.contains('shot-link')"):
            reached += 1
            assert page.evaluate(FOCUS)["outline"], "a screen link has no visible focus"
            label = page.evaluate("document.activeElement.getAttribute('aria-label')")
            assert label.endswith(", full-size image"), label
            alt = page.evaluate("document.activeElement.querySelector('img').alt")
            assert len(alt) > 40
            if reached == count:
                break
    assert reached == count


@pytest.mark.parametrize(("width", "expected"), [(390, "720"), (1440, "1440")])
def test_the_browser_takes_the_width_the_column_needs(
    visit: Any, width: int, expected: str
) -> None:
    """Review 7d-3 F-1: at 390 px (density 1) the 720 px files; on a wide screen the large one
    takes 1440. Images are lazy, so each is scrolled to before it is read."""
    page = real_case_study(visit, width)
    assert f"-{expected}." in loaded_src(page, page.locator(".shot img").first)
