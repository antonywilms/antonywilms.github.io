"""Page assembly: facts and copy in, template context out. Views stay thin."""

from __future__ import annotations

import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from zoneinfo import ZoneInfo

from django.conf import settings
from django.urls import NoReverseMatch, reverse

from . import drawing_sheet, experience
from .availability import parse_availability
from .facts import FactBook
from .page_copy import CopyBook, Rendered, Renderer, evidence_href, typeset_plain
from .replay import (
    final_state,
    finished_text,
    nutri_data,
    nutri_final,
    nutri_states,
    replay_data,
    replay_states,
)

# Where every action and navigation link goes. ``page:`` is a URL name (with an optional
# fragment), ``fact:`` an approved fact's https evidence (``evidence_href``), ``setting:`` a
# key of ``settings.SITE_LINKS`` (mailto for ``email``). A destination that does not exist yet
# renders as a dashed placeholder, never as a link to "#" (docs/prototypes/visual-identity/).
DESTINATIONS: dict[str, str] = {
    "home": "page:home",
    "work": "page:home#work",
    "experience": "page:home#experience",
    "skills": "page:home#skills",
    "contact": "page:home#contact",
    "about": "page:about",
    "how_built": "page:about#how-this-site-is-built",
    "resume": "page:resume",
    "resume_pdf": "page:resume_pdf",
    "case_nutriapp": "page:work_nutriapp",
    "case_quizlive": "page:work_quizlive",
    "cs50": "page:work_cs50",
    "linkedin": "fact:career-product-development-since-2011",
    "email": "setting:email",
    "booking": "setting:booking",
    "github": "setting:github",
    "repo": "setting:repo",
}


@dataclass(frozen=True)
class Destination:
    name: str
    href: str | None


# The header's anchors on Home, in order: (destination, shared copy key). One appears only once
# its section is built (HOME_SECTIONS), so the header never links to a section that is not there.
HEADER_NAV: tuple[tuple[str, str], ...] = (
    ("work", "nav_work"),
    ("experience", "nav_experience"),
    ("skills", "nav_skills"),
)
# The ids of the sections templates/core/home.html can render; home_sections says which of them
# a given Home draws, so the header never links to one that is not there.
HOME_SECTIONS: frozenset[str] = frozenset({"work", "experience", "skills", "contact"})


def work_panels(c: Mapping[str, Rendered], *, nutri: bool = False) -> tuple[str, ...]:
    """The project panels Selected work draws, in order. QuizLive's needs its name and title
    line. nutriapp's is drawn first, and only beside QuizLive's (Antony, 2026-11-26): it needs
    its name and title and ``nutri``, which says its replay may be shown (nutri_ready)."""
    if "quizlive_name" not in c or "ql_title" not in c:
        return ()
    if nutri and "nutriapp_name" in c and "nu_title" in c:
        return ("nutriapp", "quizlive")
    return ("quizlive",)


def nutri_ready(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> bool:
    """The nutriapp replay shows what nutriapp does, so it is drawn only where every fact it
    names may be shown; one fact approved (the title's, say) never lets the rest through."""
    if copy.nutri is None:
        return False
    visible = {fact.id for fact in book.visible_facts(show_drafts=show_drafts)}
    return set(copy.nutri["facts"]) <= visible


def work_heading(c: Mapping[str, Rendered], panels: tuple[str, ...]) -> Rendered | None:
    """Selected work's h2 follows the panels drawn, not the facts: "Two products" only when two
    panels show; otherwise the one-project heading (item 6, AC-12)."""
    if len(panels) > 1 and "work_h2_two" in c:
        return c["work_h2_two"]
    return c.get("work_h2")


def home_sections(c: Mapping[str, Rendered]) -> frozenset[str]:
    """The sections this Home draws: the same conditions as templates/core/home.html."""
    drawn = {"experience"}
    panels = work_panels(c)
    if panels and work_heading(c, panels) is not None:
        drawn.add("work")
    if "skills_h2" in c and skill_cards(c):
        drawn.add("skills")
    if "contact_h2" in c:
        drawn.add("contact")
    return frozenset(drawn)


def header_nav(
    links: Mapping[str, Destination],
    shared: Mapping[str, Rendered],
    sections: frozenset[str] = HOME_SECTIONS,
) -> list[tuple[Destination, Rendered]]:
    """The header's section links whose section Home draws and whose word may be shown."""
    return [
        (links[name], shared[key])
        for name, key in HEADER_NAV
        if name in sections and key in shared and links[name].href
    ]


def build_day() -> dt.date:
    """The day the page is rendered for: the build date, else today in Brasília."""
    deploy: dt.date | None = settings.DEPLOY_DATE
    return deploy or dt.datetime.now(ZoneInfo(settings.TIME_ZONE)).date()


def _page_href(spec: str) -> str | None:
    name, _, fragment = spec.partition("#")
    try:
        path = reverse(name)
    except NoReverseMatch:
        return None
    return f"{path}#{fragment}" if fragment else path


def resolve_destination(name: str, book: FactBook, *, show_drafts: bool) -> Destination:
    kind, _, ref = DESTINATIONS[name].partition(":")
    href: str | None = None
    if kind == "page":
        href = _page_href(ref)
    elif kind == "fact":
        href = evidence_href(book, ref)
    else:
        value: str | None = settings.SITE_LINKS.get(ref)
        if value:
            href = f"mailto:{value}" if ref == "email" else value
    return Destination(name=name, href=href)


def destinations(book: FactBook, *, show_drafts: bool) -> dict[str, Destination]:
    return {name: resolve_destination(name, book, show_drafts=show_drafts) for name in DESTINATIONS}


def page_values(book: FactBook, day: dt.date) -> dict[str, str]:
    """Placeholder values read from the facts when the page renders (ADR-0009)."""
    availability = parse_availability(book.profile.availability, book.profile.timezone, day)
    values = {
        "weekly_hours": str(availability.weekly_hours),
        "utc_offset": availability.utc_offset,
        "weekday_hours": availability.weekday_hours,
        "saturday_hours": availability.saturday_hours,
        "location": book.profile.location,
        "current_year": str(day.year),
    }
    return values


def renderer(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> Renderer:
    def page_href(name: str) -> str | None:
        return resolve_destination(name, book, show_drafts=show_drafts).href

    return Renderer(
        book=book,
        show_drafts=show_drafts,
        values=page_values(book, build_day()),
        page_href=page_href,
        draft_label=copy.interface.get("page", {}).get("draft", "draft"),
    )


# --------------------------------------------------------------------------- pages


def home_context(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> dict[str, Any]:
    render = renderer(book, copy, show_drafts=show_drafts)
    projects = {p.slug: p for p in book.visible_projects(show_drafts=show_drafts)}
    c = render.group(copy, "home")
    shared = render.group(copy, "shared")
    labels = copy.interface.get("replay", {})
    controls: dict[str, str] = {
        key: shared[key].plain for key in ("pause", "play", "step") if key in shared
    }
    quiz = quiz_data = None
    if copy.replay is not None and "ql_title" in c and "quizlive" in projects:
        finished = finished_text(labels, c["ql_summary"].plain if "ql_summary" in c else "")
        quiz = final_state(copy.replay, labels, finished=finished)
        states = replay_states(copy.replay, labels, finished=finished)
        quiz_data = replay_data(states, labels, controls)
    nutri = "nutriapp" in projects and nutri_ready(book, copy, show_drafts=show_drafts)
    panels = work_panels(c, nutri=nutri)
    nu = nu_data = None
    if "nutriapp" in panels and copy.nutri is not None:
        nu_labels = copy.interface.get("nutri", {})
        finished = finished_text(labels, c["nu_summary"].plain if "nu_summary" in c else "")
        nu = nutri_final(copy.nutri, nu_labels, finished=finished)
        engine = {key: typeset_plain(labels[key]) for key in ("controls", "step_name", "restarted")}
        nu_data = nutri_data(
            nutri_states(copy.nutri, nu_labels, finished=finished), nu_labels, engine | controls
        )
    return {
        "c": c,
        "panels": panels,
        "work_h2": work_heading(c, panels),
        "quizlive_stack": projects["quizlive"].stack if "quizlive" in projects else (),
        "ql_legend": legend(c, "ql"),
        "ql_marks": legend_marks(legend(c, "ql")),
        "quiz": quiz,
        "quiz_data": quiz_data,
        "nutriapp_stack": projects["nutriapp"].stack if "nutriapp" in panels else (),
        "nu_legend": legend(c, "nu"),
        "nu_marks": legend_marks(legend(c, "nu")),
        "nu": nu,
        "nu_data": nu_data,
        "nu_ui": copy.interface.get("nutri", {}),
        "sheet": sheet_context(c, shared),
        "stats": hero_stats(c),
        "timeline": experience.timeline(c, copy.group("home"), book),
        "mba_chips": chips(c, "card_mba"),
        "skills": skill_cards(c),
        "sections": home_sections(c),
    }


@dataclass(frozen=True)
class LegendItem:
    """One item of a project panel's numbered legend: a bold lead and the rest."""

    key: int  # N in the copy keys: the stage's marker for this item is placed by it
    number: int  # the number shown, in order among the items that show
    lead: Rendered
    tail: Rendered


MAX_LEGEND = 6


def legend(c: Mapping[str, Rendered], prefix: str) -> list[LegendItem]:
    """``<prefix>_legend_N_lead`` and ``_tail``, numbered in the order they show. Both halves
    cite the same facts, so an item shows whole or not at all."""
    shown = [
        (n, c[f"{prefix}_legend_{n}_lead"], c[f"{prefix}_legend_{n}_tail"])
        for n in range(1, MAX_LEGEND + 1)
        if f"{prefix}_legend_{n}_lead" in c and f"{prefix}_legend_{n}_tail" in c
    ]
    return [LegendItem(n, i, lead, tail) for i, (n, lead, tail) in enumerate(shown, 1)]


def legend_marks(items: list[LegendItem]) -> dict[str, int]:
    """The number each stage marker shows, by its copy key ("1", "2", ...): a marker whose
    item does not show is not drawn."""
    return {str(item.key): item.number for item in items}


# The Skills cards, in order (docs/copy/home.md, section 6): each a name and its chips.
SKILL_CARDS: tuple[str, ...] = ("backend", "frontend", "ai", "languages")
MAX_CHIPS = 12


def chips(c: Mapping[str, Rendered], prefix: str) -> list[Rendered]:
    """``<prefix>_chip_1`` onwards; a chip whose fact may not be shown is already gone from c."""
    return [c[key] for i in range(1, MAX_CHIPS + 1) if (key := f"{prefix}_chip_{i}") in c]


@dataclass(frozen=True)
class SkillCard:
    name: Rendered
    chips: tuple[Rendered, ...]


def skill_cards(c: Mapping[str, Rendered]) -> list[SkillCard]:
    """The cards whose name and at least one chip may be shown."""
    cards = []
    for card in SKILL_CARDS:
        name, card_chips = c.get(f"skills_{card}_name"), chips(c, f"skills_{card}")
        if name is not None and card_chips:
            cards.append(SkillCard(name, tuple(card_chips)))
    return cards


# The sheet's words (docs/copy/home.md, "Drawing sheet"). The sheet repeats real content, so it
# renders whole or not at all: a missing word would leave a hole in the drawing. Its pause
# control's word is one of them: a loop never runs without a way to stop it (WCAG 2.2.2).
SHEET_KEYS: tuple[str, ...] = (
    "pause",
    "phase_drawing",
    "phase_code",
    "phase_app",
    "tab_html",
    "tab_css",
    "code_name",
    "code_role",
    "card_name",
    "card_role",
    "drawn_by",
    "drawn_name",
    "rev_a",
    "rev_a_line",
    "rev_b",
    "rev_b_line",
    "rev_c",
    "rev_c_line",
)


def sheet_context(
    c: Mapping[str, Rendered], shared: Mapping[str, Rendered]
) -> dict[str, Any] | None:
    """The drawing sheet: its geometry and its words, or None when a word may not be shown."""
    if any(key not in c for key in SHEET_KEYS) or "email_me" not in shared:
        return None
    phases = [
        (f"{index:02d}", c[key])
        for index, key in enumerate(("phase_drawing", "phase_code", "phase_app"), start=1)
    ]
    revisions = [(c[f"rev_{r}"], c[f"rev_{r}_line"]) for r in "abc"]
    return {
        "drawing": drawing_sheet.drawing(),
        "code": drawing_sheet.code_lines(c["code_name"], c["code_role"], shared["email_me"]),
        "phases": phases,
        "revisions": revisions,
        "action": shared["email_me"],
    }


def hero_stats(c: Mapping[str, Rendered]) -> list[tuple[Rendered, Rendered]]:
    """The stats strip: each cell whose value and label may both be shown."""
    cells = ("since", "stack", "role", "cs50")
    return [
        (c[f"stat_{cell}_value"], c[f"stat_{cell}_label"])
        for cell in cells
        if f"stat_{cell}_value" in c and f"stat_{cell}_label" in c
    ]
