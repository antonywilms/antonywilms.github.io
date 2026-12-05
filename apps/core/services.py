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
# key of ``settings.SITE_LINKS`` (mailto for ``email``; an optional ``#fragment`` is kept on
# the address). A destination
# that does not exist yet renders as a dashed placeholder, never as a link to "#"
# (docs/prototypes/visual-identity/).
DESTINATIONS: dict[str, str] = {
    "home": "page:home",
    "work": "page:home#work",
    "experience": "page:home#experience",
    "skills": "page:home#skills",
    "contact": "page:home#contact",
    "about": "page:about",
    # The About page was absorbed into Home (ADR-0010): how the site is built is its README.
    "how_built": "setting:repo#readme",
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
    # QuizLive's own repository, public or not independently of this site's.
    "quizlive_repo": "setting:quizlive_repo",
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
# The header's links to other pages, after the anchors: (destination, shared copy key). One
# appears only once its page exists (Antony, 2026-11-30: "Résumé" beside the anchors).
HEADER_PAGES: tuple[tuple[str, str], ...] = (("resume", "nav_resume"),)
# The ids of the sections templates/core/home.html can render; home_sections says which of them
# a given Home draws, so the header never links to one that is not there.
HOME_SECTIONS: frozenset[str] = frozenset({"work", "experience", "skills", "contact"})


# Case studies whose page depends on approval (ADR-0002 amendment): the facts each
# page needs to exist. Every other sentence on the page is optional and drops alone; nutriapp
# shows anywhere (Home, résumé, links) only once its page may exist. QuizLive's page needs only
# its visible project.
CASE_STUDY_REQUIRED: dict[str, tuple[str, ...]] = {
    "nutriapp": ("nutriapp-what", "nutriapp-problem", "nutriapp-role"),
}
# The destinations that lead to such a page, and the case study each one needs.
CASE_STUDY_DESTINATIONS: dict[str, str] = {"case_nutriapp": "nutriapp"}


def case_study_ready(book: FactBook, slug: str, *, show_drafts: bool) -> bool:
    """Whether a case study's page may exist: its project is visible and every fact the page
    needs is public and approved (or, in the local preview, public and a draft)."""
    if slug not in {project.slug for project in book.visible_projects(show_drafts=show_drafts)}:
        return False
    visible = {fact.id for fact in book.visible_facts(show_drafts=show_drafts)}
    return set(CASE_STUDY_REQUIRED[slug]) <= visible


def work_panels(c: Mapping[str, Rendered], *, nutri: bool = False) -> tuple[str, ...]:
    """The project panels Selected work draws, in order. QuizLive's needs its name and title
    line. nutriapp's is drawn first, and only beside QuizLive's (Antony, 2026-11-26): it needs
    its name and title and ``nutri``, which says its case study may exist (case_study_ready);
    its replay has a rule of its own."""
    if "quizlive_name" not in c or "ql_title" not in c:
        return ()
    # Its name only: its title cites the replay's AI fact, which the page does not need.
    if nutri and "nutriapp_name" in c:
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
    panels show; otherwise the one-project heading."""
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
    """The header's section links whose section Home draws and whose word may be shown, then
    the links to other pages that exist."""
    anchors = [(name, key) for name, key in HEADER_NAV if name in sections]
    return [
        (links[name], shared[key])
        for name, key in (*anchors, *HEADER_PAGES)
        if key in shared and links[name].href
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
    case_study = CASE_STUDY_DESTINATIONS.get(name)
    if case_study and not case_study_ready(book, case_study, show_drafts=show_drafts):
        # The page is not built while it may not exist, so nothing links to it.
        return Destination(name=name, href=None)
    if kind == "page":
        href = _page_href(ref)
    elif kind == "fact":
        href = evidence_href(book, ref)
    else:
        key, _, fragment = ref.partition("#")
        value: str | None = settings.SITE_LINKS.get(key)
        if value:
            href = f"mailto:{value}" if key == "email" else value
            href = f"{href}#{fragment}" if fragment else href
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


# Home's Experience entries that name nutriapp.
NUTRI_EXPERIENCE: frozenset[str] = frozenset(
    {"card_software_nutriapp", "card_software_mark_nutriapp"}
)


def home_context(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> dict[str, Any]:
    render = renderer(book, copy, show_drafts=show_drafts)
    projects = {p.slug: p for p in book.visible_projects(show_drafts=show_drafts)}
    c = render.group(copy, "home")
    shared = render.group(copy, "shared")
    controls = replay_controls(shared)
    replay = quizlive_replay(c, controls, copy, has_project="quizlive" in projects)
    # nutriapp's panel shows once its case study may exist; its replay (stage and JSON) also
    # needs the replay's own facts.
    nutri = case_study_ready(book, "nutriapp", show_drafts=show_drafts)
    staged = nutri and nutri_ready(book, copy, show_drafts=show_drafts)
    panels = work_panels(c, nutri=nutri)
    nutri_stage = nutri_replay(c, controls, copy, shown="nutriapp" in panels and staged)
    sections = home_sections(c)
    # The tests tile names nutriapp: only where its panel is drawn, inside a drawn Work section.
    nutri_drawn = "nutriapp" in panels and "work" in sections
    # Experience names nutriapp (a sentence, a word mark) only once its case study may exist,
    # as the panel does.
    exp = c if nutri else {k: v for k, v in c.items() if k not in NUTRI_EXPERIENCE}
    return {
        "c": c,
        "panels": panels,
        "work_h2": work_heading(c, panels),
        "quizlive_stack": projects["quizlive"].stack if "quizlive" in projects else (),
        **replay,
        "nutriapp_stack": projects["nutriapp"].stack if "nutriapp" in panels else (),
        **nutri_stage,
        "sheet": sheet_context(c, shared),
        "stats": hero_stats(c, nutri=nutri_drawn),
        "timeline": experience.timeline(exp, copy.group("home"), book),
        "software_nutriapp": exp.get("card_software_nutriapp"),
        "software_mark_nutriapp": exp.get("card_software_mark_nutriapp"),
        "mba_chips": chips(c, "card_mba"),
        "skills": skill_cards(c),
        "sections": sections,
    }


def nutri_replay(
    c: Mapping[str, Rendered], controls: Mapping[str, str], copy: CopyBook, *, shown: bool
) -> dict[str, Any]:
    """nutriapp's replay for templates/components/replay.html#nutri, from Home's copy (``c``):
    its final state, its JSON states, its legend. Empty (no stage, no JSON) unless ``shown``,
    which the caller decides (case study ready and nutri_ready)."""
    labels = copy.interface.get("replay", {})
    nu = nu_data = None
    if shown and copy.nutri is not None:
        nu_labels = copy.interface.get("nutri", {})
        finished = finished_text(labels, c["nu_summary"].plain if "nu_summary" in c else "")
        nu = nutri_final(copy.nutri, nu_labels, finished=finished)
        engine = {key: typeset_plain(labels[key]) for key in ("controls", "step_name", "restarted")}
        nu_data = nutri_data(
            nutri_states(copy.nutri, nu_labels, finished=finished),
            nu_labels,
            {**engine, **controls},
        )
    return {
        "nu_legend": legend(c, "nu"),
        "nu_marks": legend_marks(legend(c, "nu")),
        "nu": nu,
        "nu_data": nu_data,
        "nu_ui": copy.interface.get("nutri", {}),
    }


def replay_controls(shared: Mapping[str, Rendered]) -> dict[str, str]:
    """The replay buttons' words that may be shown, for the script's JSON block."""
    return {key: shared[key].plain for key in ("pause", "play", "step") if key in shared}


def quizlive_replay(
    c: Mapping[str, Rendered],
    controls: Mapping[str, str],
    copy: CopyBook,
    *,
    has_project: bool,
) -> dict[str, Any]:
    """The QuizLive replay's context, from Home's copy ``c`` (the ``ql_*`` entries): the same
    game in the same words wherever it is shown (Home, the case study). The stage
    is drawn only with its title line's facts (``ql_title``) and a visible QuizLive project.
    The partial reads its words from ``ql_stage``, never from a page's own ``c``."""
    labels = copy.interface.get("replay", {})
    quiz = quiz_data = None
    if copy.replay is not None and "ql_title" in c and has_project:
        finished = finished_text(labels, c["ql_summary"].plain if "ql_summary" in c else "")
        quiz = final_state(copy.replay, labels, finished=finished)
        states = replay_states(copy.replay, labels, finished=finished)
        quiz_data = replay_data(states, labels, dict(controls))
    items = legend(c, "ql")
    return {
        "quiz": quiz,
        "quiz_data": quiz_data,
        "ql_legend": items,
        "ql_marks": legend_marks(items),
        "ql_stage": {
            "caption": c.get("ql_stage_caption"),
            "summary": c.get("ql_summary"),
            "name": c.get("quizlive_name"),
        },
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


def hero_stats(c: Mapping[str, Rendered], *, nutri: bool = True) -> list[tuple[Rendered, Rendered]]:
    """The stats strip: each cell whose value and label may both be shown. The tests cell speaks
    of nutriapp, so it shows only where nutriapp's panel does (``nutri``): a product the page
    does not show is not named in its hero (recruiter review, 2026-12-04)."""
    cells = ("since", "stack", "tests", "cs50") if nutri else ("since", "stack", "cs50")
    return [
        (c[f"stat_{cell}_value"], c[f"stat_{cell}_label"])
        for cell in cells
        if f"stat_{cell}_value" in c and f"stat_{cell}_label" in c
    ]


# --------------------------------------------------------------------------- résumé

# The résumé's contact links, in order: (destination, copy key). One whose destination does not
# exist yet is left out: a résumé holds no dashed placeholder (docs/copy/resume.md, header).
RESUME_CONTACTS: tuple[tuple[str, str], ...] = (
    ("email", "contact_email"),
    ("github", "contact_github"),
    ("linkedin", "contact_linkedin"),
)
# The projects after QuizLive and the roles, in order, by copy prefix.
RESUME_PROJECTS: tuple[str, ...] = ("portfolio", "cs50")
RESUME_ROLES: tuple[str, ...] = ("electrolux", "volvo", "x1")
MAX_LINES = 8


@dataclass(frozen=True)
class ResumeLink:
    text: Rendered
    href: str


@dataclass(frozen=True)
class ResumeEntry:
    """A project or a role: its name, its lines, and for a project its status, stack and link."""

    name: Rendered
    lines: tuple[Rendered, ...]
    status: Rendered | None = None
    stack: tuple[str, ...] = ()
    link: ResumeLink | None = None


@dataclass(frozen=True)
class ResumeLine:
    """An education line and, for a certificate, the link to it."""

    line: Rendered
    proof: Rendered | None = None


def numbered(c: Mapping[str, Rendered], prefix: str) -> list[Rendered]:
    """``<prefix>_1`` onwards, in order; a line whose facts may not be shown is already gone."""
    return [c[key] for n in range(1, MAX_LINES + 1) if (key := f"{prefix}_{n}") in c]


def _entry(c: Mapping[str, Rendered], prefix: str) -> ResumeEntry | None:
    """A named entry with at least one line that may be shown, or None."""
    lines = numbered(c, prefix)
    if f"{prefix}_name" not in c or not lines:
        return None
    return ResumeEntry(name=c[f"{prefix}_name"], lines=tuple(lines))


def resume_context(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> dict[str, Any]:
    """The résumé (docs/copy/resume.md): every statement is a fact rendered word for word, so a
    section is the lines whose facts may be shown, and a section with none is not drawn."""
    render = renderer(book, copy, show_drafts=show_drafts)
    c = render.group(copy, "resume")
    links = destinations(book, show_drafts=show_drafts)
    projects = {p.slug: p for p in book.visible_projects(show_drafts=show_drafts)}
    contacts = [
        ResumeLink(c[key], href)
        for name, key in RESUME_CONTACTS
        if key in c and (href := links[name].href)
    ]
    work: list[ResumeEntry] = []
    # nutriapp appears once its case study may exist, with a link to it.
    ready = case_study_ready(book, "nutriapp", show_drafts=show_drafts)
    nutriapp = _entry(c, "nutriapp") if ready else None
    if nutriapp is not None:
        nutri_case = links["case_nutriapp"].href
        work.append(
            ResumeEntry(
                name=nutriapp.name,
                lines=nutriapp.lines,
                status=c.get("nutriapp_status"),
                stack=projects["nutriapp"].stack if "stack" in c else (),
                link=(
                    ResumeLink(c["case_study"], nutri_case)
                    if nutri_case and "case_study" in c
                    else None
                ),
            )
        )
    quizlive = _entry(c, "quizlive") if "quizlive" in projects else None
    if quizlive is not None:
        case_study = links["case_quizlive"].href
        work.append(
            ResumeEntry(
                name=quizlive.name,
                lines=quizlive.lines,
                status=c.get("quizlive_status"),
                stack=projects["quizlive"].stack if "stack" in c else (),
                link=(
                    ResumeLink(c["case_study"], case_study)
                    if case_study and "case_study" in c
                    else None
                ),
            )
        )
    work += [entry for prefix in RESUME_PROJECTS if (entry := _entry(c, prefix))]
    roles = [entry for prefix in RESUME_ROLES if (entry := _entry(c, prefix))]
    education = [
        ResumeLine(line=c[f"education_{n}"], proof=c.get(f"education_{n}_proof"))
        for n in range(1, MAX_LINES + 1)
        if f"education_{n}" in c
    ]
    skills, languages = numbered(c, "skill"), numbered(c, "language")
    pdf = links["resume_pdf"].href
    shown = {
        "availability": "availability" in c,
        "skills": bool(skills),
        "projects": bool(work),
        "experience": bool(roles),
        "education": bool(education),
        "languages": bool(languages),
    }
    return {
        "c": c,
        "contacts": contacts,
        "pdf": ResumeLink(c["download_pdf"], pdf) if pdf and "download_pdf" in c else None,
        "skills": skills,
        "work": work,
        "roles": roles,
        "education": education,
        "languages": languages,
        # A section is drawn with its heading and at least one line.
        "resume_sections": {
            name for name, has_lines in shown.items() if has_lines and f"{name}_h2" in c
        },
    }
