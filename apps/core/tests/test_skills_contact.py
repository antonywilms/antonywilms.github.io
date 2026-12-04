"""Skills, Contact and the footer (V.7 item 5): chips from the skills facts, hours from the
availability fact, and actions that wait for their destinations."""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path
from typing import Any

import pytest
from django.test import Client

from apps.core import services
from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy

ROOT = Path(__file__).resolve().parents[3]


def section(page: str, section_id: str) -> str:
    start = page.index(f'id="{section_id}"')
    return page[start : page.index("</section>", start)]


def home(client: Client) -> str:
    return client.get("/").content.decode()


# --- Skills -------------------------------------------------------------------------------


def test_the_skills_section_follows_experience(client: Client) -> None:
    page = home(client)
    order = [page.index(f'id="{name}"') for name in ("experience", "skills", "contact")]
    assert order == sorted(order)
    skills = section(page, "skills")
    names = re.findall(r'<h3 class="skills-name">([^<]+)</h3>', skills)
    assert names == ["Back end", "Front end", "AI", "Languages"]


def chip_backed(part: str, claim: str) -> bool:
    """The part is written in the claim as whole words: "Red" is not in "Redis"."""
    return re.search(rf"(?<![\w.-]){re.escape(part.lower())}(?![\w-])", claim.lower()) is not None


def skill_claims() -> dict[str, str]:
    """The approved, public skills facts a chip may cite."""
    return {
        f.id: f.claim
        for f in load_factbook().facts
        if f.id.startswith("skills-") and f.status == "approved" and f.public
    }


def test_every_chip_says_only_what_its_fact_says() -> None:
    """Each part of a chip ("English · full professional") is written in a skills fact it cites."""
    claims = skill_claims()
    home_copy = load_copy().group("home")
    chips = [entry for key, entry in home_copy.items() if re.fullmatch(r"skills_\w+_chip_\d+", key)]
    assert len(chips) >= 15
    for entry in chips:
        assert entry.text is not None, entry.key
        cited = [claims[ref] for ref in entry.facts if ref in claims]
        assert cited, entry.key
        for part in entry.text.split(" · "):
            assert any(chip_backed(part, claim) for claim in cited), (entry.key, part)


def test_a_chip_must_be_whole_words_of_its_fact() -> None:
    """Review round 1, AC-1: the check refuses a fragment of a word."""
    backend = skill_claims()["skills-backend"]
    assert chip_backed("Redis", backend)
    assert chip_backed("Channels", backend)
    assert not chip_backed("Red", backend)
    assert not chip_backed("Postgre", backend)
    assert chip_backed("full professional", skill_claims()["skills-language-english"])


def test_the_chips_are_the_approved_ones(client: Client) -> None:
    skills = section(home(client), "skills")
    chips = re.findall(r'<li class="chip">([^<]+)</li>', skills)
    for word in ("Python", "Django", "pytest", "Alpine.js", "OpenAI API", "Portuguese · native"):
        assert word in chips
    # Antony's decisions (plan, 2026-11-24): no Claude Code chip, no nutriapp chip, no German.
    for word in ("Claude Code", "Transcript", "German"):
        assert word not in skills


def test_a_chip_whose_fact_is_a_draft_is_left_out() -> None:
    real = load_factbook()
    book = dataclasses.replace(
        real,
        facts=tuple(
            dataclasses.replace(f, status="draft") if f.id == "skills-tooling" else f
            for f in real.facts
        ),
    )
    context = services.home_context(book, load_copy(book=book), show_drafts=False)
    backend = next(card for card in context["skills"] if str(card.name) == "Back end")
    assert "pytest" not in [str(chip) for chip in backend.chips]
    assert "Django" in [str(chip) for chip in backend.chips]


# --- Contact ------------------------------------------------------------------------------


def test_the_contact_hours_are_read_from_the_availability_fact(client: Client) -> None:
    contact = section(home(client), "contact")
    for words in ("18:00", "00:00", "Saturdays", "07:00", "12:00", "UTC-3", "25"):
        assert words in contact


def test_other_hours_in_the_fact_change_the_contact_text() -> None:
    """The hours are never typed into the copy: a different fact gives a different sentence."""
    real = load_factbook()
    profile = dataclasses.replace(
        real.profile,
        availability=real.profile.availability.replace("18:00", "19:00").replace("25", "20"),
    )
    book = dataclasses.replace(real, profile=profile)
    context = services.home_context(book, load_copy(book=book), show_drafts=False)
    body = str(context["c"]["contact_body"])
    assert "19:00" in body
    assert "18:00" not in body
    assert "20 hours" in body


@pytest.mark.usefixtures("no_contact_links")
def test_the_contact_actions_wait_for_their_destinations(client: Client, settings: Any) -> None:
    contact = section(home(client), "contact")
    # No address yet (Antony, 2026-11-24): a dashed control, never a link to "#".
    assert "mailto:" not in contact
    assert 'href="#"' not in contact
    assert '<span class="btn btn-amber is-unset">Email me' in contact
    assert re.search(
        r'<a href="https://www\.linkedin\.com/[^"]+" class="btn btn-outline-on-navy">', contact
    )
    settings.SITE_LINKS = {**settings.SITE_LINKS, "email": "someone@example.com"}
    contact = section(home(client), "contact")
    assert '<a href="mailto:someone@example.com" class="btn btn-amber">Email me</a>' in contact


def drafted(*fact_ids: str) -> dict[str, Any]:
    real = load_factbook()
    book = dataclasses.replace(
        real,
        facts=tuple(
            dataclasses.replace(f, status="draft") if f.id in fact_ids else f for f in real.facts
        ),
    )
    return services.home_context(book, load_copy(book=book), show_drafts=False)


def test_a_draft_skill_keeps_the_section_and_its_other_cards() -> None:
    """Review round 1, AC-4: the heading is a label, so one draft fact hides one card only."""
    context = drafted("skills-ai")
    assert "skills" in context["sections"]
    assert [str(card.name) for card in context["skills"]] == ["Back end", "Front end", "Languages"]


def test_a_draft_language_keeps_the_other_two() -> None:
    """Review round 2, F-2: card names are labels, so a card lives while one chip may show."""
    context = drafted("skills-language-english")
    languages = next(card for card in context["skills"] if str(card.name) == "Languages")
    assert [str(chip) for chip in languages.chips] == [
        "Portuguese · native",
        "Spanish · limited working",
    ]
    context = drafted(*(f"skills-language-{n}" for n in ("english", "portuguese", "spanish")))
    assert "Languages" not in [str(card.name) for card in context["skills"]]


def test_the_header_links_only_to_sections_the_home_draws() -> None:
    """With every skills fact a draft there is no section, so no header link to it."""
    skill_ids = [f.id for f in load_factbook().facts if f.id.startswith("skills-")]
    context = drafted(*skill_ids)
    assert "skills" not in context["sections"]
    links = {name: services.Destination(name, f"/#{name}") for name in services.DESTINATIONS}
    shared = {key: key for _, key in services.HEADER_NAV}
    nav = services.header_nav(links, shared, context["sections"])  # type: ignore[arg-type]
    assert [target.name for target, _ in nav] == ["work", "experience"]


def test_work_with_me_is_gone_and_contact_is_the_target() -> None:
    assert services.DESTINATIONS["contact"] == "page:home#contact"
    assert {"skills", "contact"} <= services.HOME_SECTIONS
    template = (ROOT / "templates" / "core" / "home.html").read_text(encoding="utf-8")
    assert "work-with-me" not in template


def test_the_contact_grid_stays_still() -> None:
    """The contact panel reuses the band's grid without its pan (plan, item 5; ADR-0010)."""
    css = (ROOT / "assets" / "css" / "layout.css").read_text(encoding="utf-8")
    assert "&:has(.motion-toggle) .band:not(.band-still)::before {" in css
    adr = (ROOT / "docs" / "adr" / "0010-visual-direction-c.md").read_text(encoding="utf-8")
    assert "the contact panel that ends home is a navy band" in " ".join(adr.lower().split())


def test_the_contact_panel_keeps_an_edge_in_forced_colors() -> None:
    """High-contrast mode drops the navy fill: an edge keeps the panel one group."""
    css = (ROOT / "assets" / "css" / "layout.css").read_text(encoding="utf-8")
    pattern = (
        r"@media \(forced-colors: active\) \{\s*\.contact-panel \{"
        r"[^}]*border: var\(--rule\) solid CanvasText;[^}]*\}"
    )
    assert re.search(pattern, css)  # review round 2, TEST-1: the edge itself, not only the rule


# --- Footer -------------------------------------------------------------------------------


def test_the_footer_is_one_line_of_real_data(client: Client, settings: Any) -> None:
    page = home(client)
    footer = page[page.index('<footer class="site-footer') : page.index("</footer>")]
    assert re.search(r"© 20\d\d Antony Wilms", footer)
    assert "Built with Django, published as a static site" in footer
    assert "Source on GitHub" not in footer  # the repository is not public yet (D8)
    assert "How this site is built" not in footer  # the About page is gone (ADR-0010)
    settings.SITE_LINKS = {**settings.SITE_LINKS, "repo": "https://example.com/repo"}
    page = home(client)
    footer = page[page.index('<footer class="site-footer') : page.index("</footer>")]
    assert '<a href="https://example.com/repo" class="link link-tap">Source on GitHub</a>' in footer
