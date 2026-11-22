"""Page assembly: facts and copy in, template context out. Views stay thin."""

from __future__ import annotations

import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from zoneinfo import ZoneInfo

from django.conf import settings
from django.urls import NoReverseMatch, reverse

from .availability import parse_availability
from .facts import FactBook
from .page_copy import CopyBook, Renderer, evidence_href

# Where every action and navigation link goes. ``page:`` is a URL name (with an optional
# fragment), ``fact:`` an approved fact's https evidence (``evidence_href``), ``setting:`` a
# key of ``settings.SITE_LINKS`` (mailto for ``email``). A destination that does not exist yet
# renders as a dashed placeholder, never as a link to "#" (docs/prototypes/visual-identity/).
DESTINATIONS: dict[str, str] = {
    "home": "page:home",
    "work": "page:home#work",
    "contact": "page:home#work-with-me",
    "about": "page:about",
    "how_built": "page:about#how-this-site-is-built",
    "resume": "page:resume",
    "resume_pdf": "page:resume_pdf",
    "case_quizlive": "page:work_quizlive",
    "cs50": "page:work_cs50",
    "linkedin": "fact:career-product-development-since-2011",
    "email": "setting:email",
    "booking": "setting:booking",
    "github": "setting:github",
    "repo": "setting:repo",
}

CORRECT, WRONG, NO_ANSWER = chr(0x2713), chr(0x2717), chr(0x2014)
# Plex has no ballot x, so a wrong answer is drawn with the multiplication sign.
TIMES = chr(0x00D7)
_OUTCOMES: dict[str, tuple[str, str, str]] = {
    CORRECT: ("outcome-correct", CORRECT, "correct"),
    WRONG: ("outcome-incorrect", TIMES, "wrong"),
    NO_ANSWER: ("outcome-none", NO_ANSWER, "no_answer"),
}


@dataclass(frozen=True)
class Destination:
    name: str
    href: str | None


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


# --------------------------------------------------------------------------- replay


def _label(labels: Mapping[str, str], key: str, **values: object) -> str:
    return labels[key].format(**values)


def _outcome(mark: str, labels: Mapping[str, str]) -> dict[str, str]:
    css, glyph, key = _OUTCOMES[mark]
    return {"cls": css, "glyph": glyph, "text": labels[key]}


def replay_log(replay: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Every message of the game, numbered; the last reveal is the key entry."""
    log = replay["log"]
    players = len(replay["players"])
    texts: list[str] = []
    reveal_index = 0
    for number, question in enumerate(replay["questions"], 1):
        options = len(question["options"])
        texts.append(log["sent"].format(n=number, players=players, options=options))
        texts.append(log["timer"].format(seconds=replay["seconds"]))
        texts += [log["answer"].format(player=name) for name, _ in question["arrivals"]]
        texts.append(log["time_up"])
        reveal_index = len(texts)
        texts.append(log["reveal"].format(answer=question["correct"]))
        texts.append(log["board"])
    return [{"seq": i + 1, "text": text, "key": i == reveal_index} for i, text in enumerate(texts)]


def replay_final_state(replay: Mapping[str, Any], labels: Mapping[str, str]) -> dict[str, Any]:
    """The last screen of the game: question revealed, final leaderboard. No script needed."""
    questions = replay["questions"]
    total, last = len(questions), len(questions) - 1
    question = questions[last]
    view = replay["player_view"]
    choice = replay["choices"][last]
    answers = replay["answers"]
    board = replay["leaderboards"][last]
    pin_key, _, pin_value = replay["pin"].partition(" ")
    answered = len(question["arrivals"])
    status_text = " · ".join(
        (
            replay["log"]["time_up"],
            _label(labels, "answered_of", answered=answered, total=len(replay["players"])),
        )
    )
    points = dict((name, value) for name, value in board)
    return {
        "label": _label(labels, "of_total", n=total, total=total),
        "pin_key": pin_key,
        "pin_value": pin_value,
        "question": question["text"],
        "timer": _label(labels, "seconds", n=0),
        "status": {"cls": "outcome-none", "glyph": "", "text": status_text},
        "options": [
            {"text": text, "correct": text == question["correct"], "mine": text == choice}
            for text in question["options"]
        ],
        "caption": _label(labels, "board_after", n=total),
        "rows": [
            {
                "rank": rank,
                "name": name,
                "points": value,
                "result": _outcome(answers[name][last], labels),
            }
            for rank, (name, value) in enumerate(board, 1)
        ],
        "player": {
            "status": _outcome(answers[view][last], labels),
            "points": points[view],
        },
        "log": replay_log(replay),
    }


# --------------------------------------------------------------------------- pages


def home_context(book: FactBook, copy: CopyBook, *, show_drafts: bool) -> dict[str, Any]:
    render = renderer(book, copy, show_drafts=show_drafts)
    projects = {p.slug: p for p in book.visible_projects(show_drafts=show_drafts)}
    c = render.group(copy, "home")
    replay = None
    # The panel is labelled by its heading: without the heading, no panel (and no bridge to it).
    if copy.replay is not None and "panel_heading" in c:
        replay = replay_final_state(copy.replay, copy.interface.get("replay", {}))
    return {
        "c": c,
        "quizlive_stack": projects["quizlive"].stack if "quizlive" in projects else (),
        "replay": replay,
    }
