"""The case study pages: facts and copy in, template context out (docs/copy/work-quizlive.md,
docs/copy/work-nutriapp.md)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from apps.core import services as core
from apps.core.facts import FactBook
from apps.core.page_copy import CopyBook, Rendered

# The architecture figure's parts, numbered as the drawing numbers them.
ARCH_PARTS = 5


@dataclass(frozen=True)
class Part:
    """One numbered part of the architecture figure: a bold lead and the rest."""

    number: int
    lead: Rendered
    tail: Rendered


def arch_parts(c: Mapping[str, Rendered]) -> list[Part] | None:
    """The figure's five parts, or None: the drawing numbers all five, so it shows whole (with
    its name, description and caption) or not at all."""
    parts = [
        Part(n, c[f"arch_{n}_lead"], c[f"arch_{n}_tail"])
        for n in range(1, ARCH_PARTS + 1)
        if f"arch_{n}_lead" in c and f"arch_{n}_tail" in c
    ]
    words = ("arch_h2", "arch_name", "arch_alt", "arch_caption")
    if len(parts) < ARCH_PARTS or any(key not in c for key in words):
        return None
    return parts


def present(c: Mapping[str, Rendered], *keys: str) -> list[Rendered]:
    """The entries among ``keys`` that may be shown, in order."""
    return [c[key] for key in keys if key in c]


@dataclass(frozen=True)
class Decision:
    key: str  # its heading's copy key, e.g. "state_h3"
    heading: Rendered
    lines: tuple[Rendered, ...]


# Decisions and trade-offs (section 5): each a heading and its lines, in order.
DECISIONS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("authority_h3", ("authority_1", "authority_2", "authority_cost")),
    ("sockets_h3", ("sockets_1", "sockets_2", "sockets_cost")),
    ("state_h3", ("state_1", "state_2")),
)


# nutriapp's decisions (item 7d): each one optional, withdrawn with its heading's fact.
NUTRI_DECISIONS: tuple[tuple[str, tuple[str, ...]], ...] = tuple(
    (f"{name}_h3", (f"{name}_1", f"{name}_2", f"{name}_cost"))
    for name in ("identity", "tools", "transcription", "links", "autosave", "privacy")
)


# nutriapp's screens (item 7d-3), in page order: the first is drawn large. Each image is a
# screenshot of the real app with invented data, in three widths under static/img/nutriapp/.
NUTRI_SHOTS = ("meal_plan", "dashboard", "assessment", "finances", "ai_proposal")
SHOT_SIZE = (1440, 900)


SHOT_WIDTHS = (720, 960, 1440)


@dataclass(frozen=True)
class Shot:
    """One screen of the app: its caption, its description and its image files, one per width
    in SHOT_WIDTHS (the last, the full-size file the image links to)."""

    caption: Rendered
    alt: Rendered
    files: tuple[tuple[str, int], ...]
    # The link's short name ("Meal plan, full-size image"); without it the alt names the link.
    label: Rendered | None = None

    @property
    def small(self) -> str:
        return self.files[0][0]

    @property
    def large(self) -> str:
        return self.files[-1][0]


def nutri_shots(c: Mapping[str, Rendered]) -> list[Shot]:
    """The screens whose caption and description may both be shown, in page order; none
    without the note that says the data is invented (review 7d-3 AC-2)."""
    if "screens_note" not in c:
        return []
    shots = []
    for name in NUTRI_SHOTS:
        caption, alt = c.get(f"shot_{name}_caption"), c.get(f"shot_{name}_alt")
        if caption is not None and alt is not None:
            stem = f"img/nutriapp/nutriapp-{name.replace('_', '-')}"
            files = tuple((f"{stem}-{width}.webp", width) for width in SHOT_WIDTHS)
            shots.append(Shot(caption, alt, files, c.get(f"shot_{name}_link")))
    return shots


def decisions(
    c: Mapping[str, Rendered],
    table: tuple[tuple[str, tuple[str, ...]], ...] = DECISIONS,
) -> list[Decision]:
    """The decisions whose heading and first line may be shown: a decision is about the
    project, so it is not drawn with only the sentences about this site."""
    result = []
    for heading, keys in table:
        if heading in c and keys[0] in c:
            result.append(Decision(heading, c[heading], tuple(present(c, *keys))))
    return result


def quizlive_context(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> dict[str, Any] | None:
    """The QuizLive case study, or None when the project may not be shown (the view's 404)."""
    projects = {p.slug: p for p in book.visible_projects(show_drafts=show_drafts)}
    render = core.renderer(book, copy, show_drafts=show_drafts)
    c = render.group(copy, "work_quizlive")
    if "quizlive" not in projects or "name" not in c:
        return None
    home = render.group(copy, "home")
    shared = render.group(copy, "shared")
    links = core.destinations(book, show_drafts=show_drafts)
    replay = core.quizlive_replay(home, core.replay_controls(shared), copy, has_project=True)
    # "Work" goes back to Home's Work section only when Home draws it (P3).
    work = links["work"] if "work" in core.home_sections(home) else links["home"]
    sections = {
        "problem": bool(present(c, "problem_1", "problem_2")),
        "role": bool(present(c, "role_1", "role_2")),
        "replay": replay["quiz"] is not None,
        "arch": arch_parts(c) is not None,
        "decisions": bool(decisions(c)),
        # The replay's own limits ("not a live demo") stand without limits_1 (review 7c).
        "limits": "limits_1" in c or (replay["quiz"] is not None and "limits_replay" in c),
        # The stack and the link stand on their own: the section is drawn when any of it shows.
        "built": bool(present(c, "built_1", "built_2", "built_3"))
        or ("stack_label" in c and bool(projects["quizlive"].stack))
        or (links["how_built"].href is not None and "how_built" in shared),
        "next": "next_1" in c,
    }
    return {
        "c": c,
        **replay,
        "work_href": work.href,
        "parts": arch_parts(c),
        "decisions": decisions(c),
        "stack": projects["quizlive"].stack,
        "case_sections": {name for name, shown in sections.items() if shown and f"{name}_h2" in c},
    }


def nutriapp_context(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> dict[str, Any] | None:
    """The nutriapp case study (item 7d), or None while it may not exist (the view's 404, and no
    page in the build): every fact the page needs public and approved (case_study_ready).
    Every other sentence drops alone; the replay needs its own facts too (nutri_ready)."""
    if not core.case_study_ready(book, "nutriapp", show_drafts=show_drafts):
        return None
    render = core.renderer(book, copy, show_drafts=show_drafts)
    c = render.group(copy, "work_nutriapp")
    if "name" not in c:
        return None
    projects = {p.slug: p for p in book.visible_projects(show_drafts=show_drafts)}
    home = render.group(copy, "home")
    shared = render.group(copy, "shared")
    links = core.destinations(book, show_drafts=show_drafts)
    shown = core.nutri_ready(book, copy, show_drafts=show_drafts)
    replay = core.nutri_replay(home, core.replay_controls(shared), copy, shown=shown)
    work = links["work"] if "work" in core.home_sections(home) else links["home"]
    stack = projects["nutriapp"].stack
    shots = nutri_shots(c)
    sections = {
        "problem": bool(present(c, "problem_1", "problem_2")),
        "role": bool(present(c, "role_1", "role_2")),
        "replay": replay["nu"] is not None,
        "screens": bool(shots),
        "decisions": bool(decisions(c, NUTRI_DECISIONS)),
        # The replay's own limits (invented data, not the real interface) stand on their own.
        "limits": "limits_1" in c or (replay["nu"] is not None and "limits_replay" in c),
        "built": bool(present(c, "built_1", "built_2", "built_3"))
        or ("stack_label" in c and bool(stack)),
        "next": "next_1" in c,
    }
    return {
        "c": c,
        "home": home,
        **replay,
        "work_href": work.href,
        "decisions": decisions(c, NUTRI_DECISIONS),
        "shots": shots,
        "shot_size": SHOT_SIZE,
        "stack": stack,
        "case_sections": {name for name, shown in sections.items() if shown and f"{name}_h2" in c},
    }
