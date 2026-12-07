"""The nutriapp case study: a page that exists only once its required facts may be shown.

Two kinds of content: the synthetic pair from apps.core.tests.content (no real claim), and the
real facts and copy with a synthetic page copy, to see Home's nutriapp replay on the page. The
real page copy enters only after the business partner approves it.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from django.test import Client
from django.urls import reverse

from apps.core import services
from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy
from apps.core.tests.content import (
    NUTRI_COPY,
    NUTRI_READY_FACTS,
    REAL_PAGE_COPY,
    use_content,
)

# nutriapp shows from the real facts only with nutriapp-problem (apps/conftest.py).
pytestmark = pytest.mark.usefixtures("nutriapp_problem_placeholder")

ROOT = Path(__file__).resolve().parents[3]
URL = "/work/nutriapp/"
REPLAY_FACTS = (
    "nutriapp-what",
    "nutriapp-ai",
    "nutriapp-role",
    "nutriapp-transcription",
    "nutriapp-ai-sources",
    "nutriapp-dose-flag",
    "nutriapp-meal-plan-totals",
    "nutriapp-agenda",
)
REQUIRED = services.CASE_STUDY_REQUIRED["nutriapp"]


def page(client: Client) -> str:
    response = client.get(URL)
    assert response.status_code == 200
    return response.content.decode()


@pytest.fixture
def production(settings: Any) -> Any:
    settings.FACTS_SHOW_DRAFTS = False
    return settings


def with_status(settings: Any, tmp_path: Path, **changes: dict[str, Any]) -> None:
    """The facts in use (synthetic or real) with some facts changed, ``nutriapp_ai={...}``."""
    raw = yaml.safe_load(Path(settings.FACTS_FILE).read_text(encoding="utf-8"))
    wanted = {key.replace("_", "-"): value for key, value in changes.items()}
    for fact in raw["facts"]:
        fact.update(wanted.get(fact["id"], {}))
    target = tmp_path / "changed-facts.yaml"
    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = target


# --- the route --------------------------------------------------------------------------------


def test_the_route_is_named_as_the_destination_expects() -> None:
    assert reverse("work_nutriapp") == URL
    assert services.DESTINATIONS["case_nutriapp"] == "page:work_nutriapp"
    assert services.CASE_STUDY_DESTINATIONS == {"case_nutriapp": "nutriapp"}
    assert set(REQUIRED) == {"nutriapp-what", "nutriapp-problem", "nutriapp-role"}


def test_the_page_accepts_only_safe_methods(client: Client) -> None:
    assert client.post(URL).status_code == 405


def test_the_real_content_has_no_page_while_a_required_fact_is_a_draft(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """The negative state built on purpose, so the test holds before and after the partner's
    approval."""
    with_status(production, tmp_path, nutriapp_problem={"status": "draft"})
    assert client.get(URL).status_code == 404


def test_every_sentence_is_quoted_from_the_script() -> None:
    """Every sentence is quoted word for word from the fact-checked page script (ADR-0009)."""
    script = " ".join(
        (ROOT / "docs" / "copy" / "work-nutriapp.md").read_text(encoding="utf-8").split()
    )
    entries = load_copy(book=load_factbook()).group("work_nutriapp")
    assert entries, "the work_nutriapp group is missing"
    for key, entry in entries.items():
        if entry.verbatim is None:
            assert entry.text in script, f"work_nutriapp.{key}: {entry.text!r} is not in the script"


# --- synthetic content ------------------------------------------------------------------------


@pytest.fixture
def synthetic(production: Any, tmp_path: Path) -> Any:
    use_content(production, tmp_path, facts=NUTRI_READY_FACTS, nutri=NUTRI_COPY)
    return production


def test_a_ready_case_study_is_a_page(client: Client, synthetic: Any) -> None:
    html = page(client)
    assert "<title>Test Nutri case study · Test Person</title>" in html
    assert '<h1 class="case-name" id="case-name">Test Nutri</h1>' in html
    order = ["case-problem", "case-role", "case-decisions"]
    positions = [html.index(f'id="{name}"') for name in order]
    assert positions == sorted(positions)
    assert "Synthetic decision text." in html
    assert "draft-badge" not in html


def test_the_page_follows_the_page_rules(client: Client, synthetic: Any) -> None:
    html = page(client)
    assert 'style="' not in html
    # No replay here (synthetic copy has none), so no script element without a src.
    assert re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>", html) == []
    assert 'href="#"' not in html


@pytest.mark.parametrize("required", REQUIRED)
def test_one_required_draft_means_no_page_and_no_link(
    client: Client, synthetic: Any, tmp_path: Path, required: str
) -> None:
    with_status(synthetic, tmp_path, **{required.replace("-", "_"): {"status": "draft"}})
    assert client.get(URL).status_code == 404
    book = load_factbook()
    assert not services.case_study_ready(book, "nutriapp", show_drafts=False)
    assert services.resolve_destination("case_nutriapp", book, show_drafts=False).href is None


def test_the_preview_shows_a_required_draft_with_its_badge(
    client: Client, synthetic: Any, tmp_path: Path
) -> None:
    with_status(synthetic, tmp_path, nutriapp_problem={"status": "draft"})
    synthetic.FACTS_SHOW_DRAFTS = True
    html = page(client)
    assert "draft-badge" in html


def test_a_private_required_fact_means_no_page_even_in_the_preview(
    client: Client, synthetic: Any, tmp_path: Path
) -> None:
    with_status(synthetic, tmp_path, nutriapp_role={"public": False})
    synthetic.FACTS_SHOW_DRAFTS = True
    assert client.get(URL).status_code == 404


def test_a_withdrawn_decision_drops_alone(client: Client, synthetic: Any, tmp_path: Path) -> None:
    """An optional fact takes only its sentence (and here its section) with it."""
    with_status(synthetic, tmp_path, nutri_decision_fact={"status": "draft"})
    html = page(client)
    assert 'id="case-problem"' in html
    assert 'id="case-decisions"' not in html
    assert "Synthetic decision" not in html


def test_without_its_copy_a_ready_case_study_has_no_page(
    client: Client, production: Any, tmp_path: Path
) -> None:
    use_content(production, tmp_path, facts=NUTRI_READY_FACTS)
    assert client.get(URL).status_code == 404


def test_back_to_work_goes_home_when_home_draws_no_work_section(
    client: Client, synthetic: Any
) -> None:
    assert '<a href="/" class="link link-tap">Back to Work</a>' in page(client)


# --- the real facts and copy, with a test page copy -------------------------------------------


@pytest.fixture
def real(settings: Any, tmp_path: Path) -> Any:
    """The real copy plus REAL_PAGE_COPY; the facts are the real ones (with apps/conftest.py's
    placeholder for nutriapp-problem while the real fact does not exist)."""
    copy_dir = tmp_path / "copy"
    shutil.copytree(ROOT / "content" / "copy", copy_dir)
    (copy_dir / "work-nutriapp.yaml").write_text(REAL_PAGE_COPY, encoding="utf-8")
    settings.COPY_DIR = copy_dir
    return settings


def approve(settings: Any, tmp_path: Path, *ids: str, **extra: dict[str, Any]) -> None:
    with_status(
        settings,
        tmp_path,
        **{i.replace("-", "_"): {"status": "approved"} for i in ids},
        **extra,
    )
    settings.FACTS_SHOW_DRAFTS = False


def test_the_preview_draws_homes_replay_on_the_page(client: Client, real: Any) -> None:
    real.FACTS_SHOW_DRAFTS = True
    html = page(client)
    assert '<div class="stage stage-nutri" data-replay="nutri"' in html
    assert 'id="nu-replay-data" type="application/json"' in html
    assert '<script src="/static/js/replay.js' in html
    # The page's own words and Home's replay words, side by side.
    assert "Test replay heading" in html
    assert "Emma R." in html


def test_replay_facts_approved_but_a_required_draft_shows_nutriapp_nowhere(
    client: Client, real: Any, tmp_path: Path
) -> None:
    """The replay's facts alone never put nutriapp on the public site."""
    # The problem fact a draft, built on purpose: the real one is approved since 2026-12-02.
    approve(real, tmp_path, *REPLAY_FACTS, nutriapp_problem={"status": "draft"})
    assert client.get(URL).status_code == 404
    home = client.get("/").content.decode()
    assert "project-nutriapp" not in home
    assert "nu-replay-data" not in home
    assert URL not in home
    resume = client.get("/resume/").content.decode()
    assert "nutriapp" not in resume
    assert URL not in resume
    # The PDF renders from the same context as the résumé page.
    book = load_factbook()
    context = services.resume_context(book, load_copy(book=book), show_drafts=False)
    assert all("nutriapp" not in entry.name.plain for entry in context["work"])


def test_every_required_fact_approved_puts_nutriapp_everywhere(
    client: Client, real: Any, tmp_path: Path
) -> None:
    approve(real, tmp_path, *REPLAY_FACTS, "nutriapp-problem")
    html = page(client)
    assert 'data-replay="nutri"' in html
    assert "draft-badge" not in html
    home = client.get("/").content.decode()
    assert "project-nutriapp" in home
    assert f'<a href="{URL}" class="link link-tap">' in home
    resume = client.get("/resume/").content.decode()
    assert f'<a href="{URL}" class="link resume-link">Case study</a>' in resume


@pytest.mark.parametrize("withdrawn", ["nutriapp-agenda", "nutriapp-ai"])
def test_a_withdrawn_replay_fact_takes_the_replay_but_not_the_page(
    client: Client, real: Any, tmp_path: Path, withdrawn: str
) -> None:
    """The inverse case: the page and Home's panel stand without the replay, its JSON
    and its limits."""
    keep = [f for f in REPLAY_FACTS if f != withdrawn]
    approve(
        real,
        tmp_path,
        *keep,
        "nutriapp-problem",
        **{withdrawn.replace("-", "_"): {"status": "draft"}},
    )
    html = page(client)
    assert 'data-replay="nutri"' not in html
    assert "nu-replay-data" not in html
    assert "replay.js" not in html
    assert "Test replay limit." not in html
    home = client.get("/").content.decode()
    assert "project-nutriapp" in home
    assert f'<a href="{URL}" class="link link-tap">' in home
    assert 'data-replay="nutri"' not in home
    assert "nu-replay-data" not in home


# --- the app's screens ----------------------------------------------------------

SHOT_FACTS = {
    "meal-plan": "nutriapp-screen-meal-plan",
    "dashboard": "nutriapp-screen-dashboard",
    "assessment": "nutriapp-screen-assessment",
    "finances": "nutriapp-screen-finances",
    "ai-proposal": "nutriapp-screen-ai-proposal",
}


def shots_in(html: str) -> list[str]:
    return re.findall(r' src="[^"]*img/nutriapp/nutriapp-([a-z-]+)-720\.[0-9a-f.]*webp"', html)


def test_the_screens_follow_their_facts_in_page_order(client: Client, settings: Any) -> None:
    """Every screen whose fact may be shown, in order, the first drawn large, each image with
    its description and a link to its full-size file; the section sits after the replay."""
    settings.FACTS_SHOW_DRAFTS = True
    html = page(client)
    assert shots_in(html) == list(SHOT_FACTS)
    assert html.index('id="case-screens"') < html.index('id="case-decisions"')
    assert html.count('class="shot shot-lead"') == 1
    figures = re.findall(
        r'<a href="([^"]+)" class="shot-link" data-viewer-link aria-label="([^"]+)">'
        r'<img [^>]*alt="([^"]+)"',
        html,
    )
    assert len(figures) == len(SHOT_FACTS)
    # Each link is named short and says it opens the full-size image; the alt describes it.
    assert [label for _, label, _ in figures] == [
        "Meal plan, full-size image",
        "Dashboard, full-size image",
        "Physical assessment, full-size image",
        "Finances, full-size image",
        "AI proposal, full-size image",
    ]
    for href, _, alt in figures:
        assert re.search(r"nutriapp-[a-z-]+-1440\.[0-9a-f.]*webp$", href), href
        assert len(alt) > 40
    assert 'loading="lazy"' in html
    assert 'width="1440" height="900"' in html


def test_a_screen_whose_fact_is_a_draft_is_left_out(
    client: Client, production: Any, tmp_path: Path
) -> None:
    approved = {fact: {"status": "approved"} for fact in SHOT_FACTS.values()}
    approved["nutriapp-screens"] = {"status": "approved"}
    approved["nutriapp-screen-finances"] = {"status": "draft"}
    with_status(production, tmp_path, **{k.replace("-", "_"): v for k, v in approved.items()})
    html = page(client)
    assert shots_in(html) == ["meal-plan", "dashboard", "assessment", "ai-proposal"]
    assert "draft-badge" not in html


def test_without_any_screen_the_section_is_not_drawn(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """The screens show with their facts approved; every screen's fact a draft, no image and no
    section, the rest of the page unchanged (seen first, then withdrawn)."""
    before = page(client)
    assert shots_in(before) == list(SHOT_FACTS)
    assert "data-viewer" in before
    assert "js/viewer/viewer.js" in before
    drafts = {fact.replace("-", "_"): {"status": "draft"} for fact in SHOT_FACTS.values()}
    with_status(production, tmp_path, **drafts)
    html = page(client)
    assert shots_in(html) == []
    assert 'id="case-screens"' not in html
    # Nothing to open: no viewer dialog and no viewer script.
    assert "data-viewer" not in html
    assert "js/viewer/viewer.js" not in html
    assert 'id="case-decisions"' in html


def test_no_screen_shows_without_the_note_that_the_data_is_invented(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """The images show invented people and figures; without the note saying
    so, none is drawn, and the rest of the page stands."""
    assert 'class="case-shots-note"' in page(client)
    with_status(production, tmp_path, nutriapp_screens={"status": "draft"})
    html = page(client)
    assert shots_in(html) == []
    assert 'id="case-screens"' not in html
    assert 'id="case-decisions"' in html


def test_each_image_offers_three_widths_sized_to_its_column(client: Client, settings: Any) -> None:
    """720, 960 and 1440 px, and ``sizes`` from the real column (the page less
    its padding; half of it less the gap in the grid), so a phone takes 720 or 960."""
    settings.FACTS_SHOW_DRAFTS = True
    html = page(client)
    srcsets = re.findall(r'srcset="([^"]+)"', html)
    assert len(srcsets) == len(SHOT_FACTS)
    for srcset in srcsets:
        assert [part.split()[-1] for part in srcset.split(", ")] == ["720w", "960w", "1440w"]
    sizes = re.findall(r'sizes="([^"]+)"', html)
    # The page's padding is 1rem a side, 1.5rem from 40rem; the grid's gap 1.5rem.
    assert (
        sizes[0]
        == "(min-width: 76rem) 73rem, (min-width: 40rem) calc(100vw - 3rem), calc(100vw - 2rem)"
    )
    assert set(sizes[1:]) == {
        "(min-width: 76rem) 35.75rem, (min-width: 40rem) calc(50vw - 2.25rem), calc(100vw - 2rem)"
    }


def test_the_screen_files_are_light_webp_of_the_declared_size() -> None:
    from PIL import Image

    for name in SHOT_FACTS:
        for width, height in ((1440, 900), (960, 600), (720, 450)):
            path = ROOT / "static" / "img" / "nutriapp" / f"nutriapp-{name}-{width}.webp"
            with Image.open(path) as image:
                assert image.format == "WEBP"
                assert image.size == (width, height), path.name
            assert path.stat().st_size < 150_000, path.name


def test_both_case_studies_link_the_github_profile(client: Client, settings: Any) -> None:
    """Recruiter review, 2026-12-04: the GitHub profile one tap away on each case study; the
    nutriapp label never says "code" (its code is private)."""
    settings.FACTS_SHOW_DRAFTS = False
    for url in (URL, "/work/quizlive/"):
        html = client.get(url).content.decode()
        assert (
            '<a href="https://github.com/antonywilms" class="btn btn-secondary">GitHub profile</a>'
            in html
        ), url
    assert ">View the code</a>" in client.get("/work/quizlive/").content.decode()
