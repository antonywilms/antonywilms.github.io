"""The nutriapp case study (item 7d): a page that exists only once its required facts may be shown.

Two kinds of content: the synthetic pair from apps.core.tests.content (no real claim), and the
real facts and copy with a synthetic page copy, to see Home's nutriapp replay on the page. The
real page copy enters only after the business partner approves it (D7).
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

# nutriapp shows from the real facts only with nutriapp-problem (apps/conftest.py, item 7d).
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
    """The negative state built on purpose, so the test holds before and after D7."""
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
    """Review round 2 (R2-2): the replay's facts alone never put nutriapp on the public site."""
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
    assert f'<a href="{URL}" class="link">Case study</a>' in resume


@pytest.mark.parametrize("withdrawn", ["nutriapp-agenda", "nutriapp-ai"])
def test_a_withdrawn_replay_fact_takes_the_replay_but_not_the_page(
    client: Client, real: Any, tmp_path: Path, withdrawn: str
) -> None:
    """The inverse case (R2-2): the page and Home's panel stand without the replay, its JSON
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
