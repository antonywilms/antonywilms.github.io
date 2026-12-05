"""Loads and renders the page copy in ``content/copy/`` (ADR-0009).

``content/facts.yaml`` holds the claims; this layer holds the sentences the pages say. Each
sentence names the facts it relies on, and it renders only when every one of them may be shown:
approved and public in production, public in the local preview (with a "draft" badge). Values
that change with the facts — the weekly hours, the UTC offset, the location — are never typed
here: a sentence names them as placeholders, filled from the facts when the page renders.

Entry forms, in a group of a copy file:

- a bare string: interface text that makes no claim (``ui``);
- ``{text, facts, links}``: a sentence; ``facts`` lists fact ids, ``profile.<field>``,
  ``projects.<slug>`` or ``ui``; ``links`` turns words of the sentence into links
  (``fact:<id>`` is the fact's https evidence, ``page:<destination>`` a site destination);
- ``{verbatim: <ref>}``: the fact's own text — ``profile.<field>``,
  ``projects.<slug>.<name|status>`` or a fact id.
"""

from __future__ import annotations

import re
import string
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import cached_property, lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import yaml
from django.conf import settings
from django.utils.html import escape, format_html, format_html_join
from django.utils.safestring import SafeString, mark_safe

from .facts import FactBook, Project, load_factbook

UI = "ui"
PROFILE_FIELDS: frozenset[str] = frozenset({"name", "headline", "location", "availability"})
PROJECT_FIELDS: frozenset[str] = frozenset({"name", "status"})
ENTRY_KEYS: frozenset[str] = frozenset({"text", "facts", "links", "verbatim"})
# Placeholders a sentence may name; services fill them when the page renders.
PLACEHOLDERS: frozenset[str] = frozenset(
    {"weekly_hours", "utc_offset", "weekday_hours", "saturday_hours", "location", "current_year"}
)
PLACEHOLDER = re.compile(r"\{([a-z][a-z0-9_]*)\}")
# The fact each placeholder is read from: a sentence that names one must cite it.
PLACEHOLDER_FACTS: Mapping[str, str] = {
    "weekly_hours": "profile.availability",
    "utc_offset": "profile.availability",
    "weekday_hours": "profile.availability",
    "saturday_hours": "profile.availability",
    "location": "profile.location",
}
# A whole number of two or more digits; "20" is not backed by "2011" (prototype rule 2).
NUMBER = re.compile(r"(?<!\d)\d{2,}(?!\d)")
# Groups that hold sentences; ``interface`` holds labels, ``replay`` the invented game.
SPECIAL_GROUPS: frozenset[str] = frozenset({"interface", "replay", "nutri_replay"})
# An apostrophe between letters is set as a typographic one (U+2019).
RSQUO, NBSP = chr(0x2019), chr(0x00A0)
_APOSTROPHE = re.compile(r"(?<=\w)'(?=\w)")
_HYPHENATED = re.compile(r"(\w+(?:-\w+)+)")
_UNIT = re.compile(r"(\d) (s|h)\b")


class CopyError(ValueError):
    """Raised when a copy file breaks a rule of ADR-0009."""


@dataclass(frozen=True)
class Entry:
    key: str
    text: str = ""
    facts: tuple[str, ...] = (UI,)
    links: tuple[tuple[str, str], ...] = ()
    verbatim: str | None = None


@dataclass(frozen=True)
class CopyBook:
    groups: Mapping[str, Mapping[str, Entry]]
    interface: Mapping[str, Mapping[str, str]] = field(default_factory=dict)
    replay: Mapping[str, Any] | None = None
    nutri: Mapping[str, Any] | None = None

    def group(self, name: str) -> Mapping[str, Entry]:
        return self.groups.get(name, {})


@dataclass(frozen=True)
class Rendered:
    """A rendered sentence: escaped HTML, plus the draft badge when a cited fact is a draft."""

    html: SafeString
    is_draft: bool = False
    badge: str = "draft"
    # The words without markup, for <title> and <meta> (autoescaped there).
    plain: str = ""

    def __html__(self) -> str:
        if not self.is_draft:
            return str(self.html)
        badge = format_html(' <span class="draft-badge">{}</span>', self.badge)
        return str(self.html) + str(badge)

    def __str__(self) -> str:
        return self.__html__()


# --------------------------------------------------------------------------- parsing


def _mapping(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise CopyError(f"{where}: expected a mapping, got {type(value).__name__}")
    return value


def _text(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CopyError(f"{where}: expected non-empty text")
    return " ".join(value.split())


def _check_ref(ref: str, book: FactBook, where: str) -> None:
    if ref == UI:
        return
    kind, _, rest = ref.partition(".")
    if kind == "profile":
        if rest not in PROFILE_FIELDS:
            raise CopyError(f"{where}: unknown profile field in {ref!r}")
        return
    if kind == "projects":
        slug, _, project_field = rest.partition(".")
        if slug not in {p.slug for p in book.projects}:
            raise CopyError(f"{where}: unknown project {slug!r}")
        if project_field and project_field not in PROJECT_FIELDS:
            raise CopyError(f"{where}: unknown project field in {ref!r}")
        return
    if ref not in {f.id for f in book.facts}:
        raise CopyError(f"{where}: unknown fact id {ref!r}")


def _backing_text(ref: str, book: FactBook) -> str:
    """The words a cited reference stands on, where its numbers must come from."""
    if ref == UI:
        return ""
    kind, _, rest = ref.partition(".")
    if kind == "profile":
        return str(getattr(book.profile, rest))
    if kind == "projects":
        # A project backs its own name and status only: a number from one of its facts needs
        # that fact cited, so the fact's own visibility applies.
        project = next(p for p in book.projects if p.slug == rest.partition(".")[0])
        return " ".join((project.name, project.status_label))
    return next(f.claim for f in book.facts if f.id == ref)


def _check_numbers(text: str, facts: tuple[str, ...], book: FactBook, where: str) -> None:
    """Every number a sentence says is a whole number of a fact it cites (never typed alone)."""
    backed = set(NUMBER.findall(" ".join(_backing_text(ref, book) for ref in facts)))
    for number in NUMBER.findall(PLACEHOLDER.sub("", text)):
        if number not in backed:
            raise CopyError(f"{where}: the number {number} is not a whole number of {list(facts)}")


def _parse_entry(key: str, raw: Any, book: FactBook, where: str) -> Entry:
    if isinstance(raw, str):
        # Interface text, checked like any sentence: no placeholder, no number of its own.
        raw = {"text": raw, "facts": [UI]}
    raw = _mapping(raw, where)
    unknown = sorted(str(k) for k in raw if k not in ENTRY_KEYS)
    if unknown:
        raise CopyError(f"{where}: unknown fields {unknown}; allowed: {sorted(ENTRY_KEYS)}")
    if "verbatim" in raw:
        if set(raw) != {"verbatim"}:
            raise CopyError(f"{where}: a verbatim entry has no other fields")
        ref = _text(raw["verbatim"], where)
        _check_ref(ref, book, where)
        if ref.startswith("projects.") and ref.count(".") != 2:
            raise CopyError(f"{where}: verbatim project text needs a field, e.g. projects.x.name")
        return Entry(key=key, facts=(ref,), verbatim=ref)
    text = _text(raw.get("text"), f"{where}.text")
    facts_raw = raw.get("facts")
    if not isinstance(facts_raw, list) or not facts_raw:
        raise CopyError(f"{where}: 'facts' must be a non-empty list (use [ui] for interface text)")
    facts = tuple(_text(ref, f"{where}.facts") for ref in facts_raw)
    for ref in facts:
        _check_ref(ref, book, where)
    if UI in facts and len(facts) > 1:
        raise CopyError(f"{where}: 'ui' cannot be combined with fact ids")
    for name in PLACEHOLDER.findall(text):
        if name not in PLACEHOLDERS:
            raise CopyError(f"{where}: unknown placeholder {{{name}}}")
        source = PLACEHOLDER_FACTS.get(name)
        if source is not None and source not in facts:
            raise CopyError(f"{where}: {{{name}}} is read from {source}; cite {source}")
    _check_numbers(text, facts, book, where)
    if "profile.name" in facts and book.profile.name not in text:
        raise CopyError(f"{where}: cites profile.name but does not say {book.profile.name!r}")
    links: list[tuple[str, str]] = []
    for words, target in _mapping(raw.get("links") or {}, f"{where}.links").items():
        words, target = _text(words, f"{where}.links"), _text(target, f"{where}.links")
        if text.count(words) != 1:
            raise CopyError(f"{where}: link words {words!r} must appear exactly once")
        kind, _, ref = target.partition(":")
        if kind == "fact":
            _check_ref(ref, book, where)
            if ref not in facts:
                raise CopyError(f"{where}: link to fact {ref!r}, which the sentence does not cite")
        elif kind != "page" or not ref:
            raise CopyError(f"{where}: link target must be fact:<id> or page:<name>")
        links.append((words, target))
    return Entry(key=key, text=text, facts=facts, links=tuple(links))


def _parse_interface(raw: Any) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for group, labels in _mapping(raw, "interface").items():
        result[group] = {}
        for key, value in _mapping(labels, f"interface.{group}").items():
            text = _text(value, f"interface.{group}.{key}")
            if any(char.isdigit() for char in text):
                raise CopyError(f"interface.{group}.{key}: interface text may not hold a digit")
            result[group][key] = text
    return result


def parse_copy(documents: Mapping[str, Any], book: FactBook) -> CopyBook:
    """Build a validated ``CopyBook`` from parsed YAML documents, by file name."""
    groups: dict[str, dict[str, Entry]] = {}
    interface: dict[str, dict[str, str]] = {}
    replay: Mapping[str, Any] | None = None
    nutri: Mapping[str, Any] | None = None
    for file_name, document in sorted(documents.items()):
        for group, raw in _mapping(document, file_name).items():
            where = f"{file_name}: {group}"
            if (
                group in groups
                or (group == "interface" and interface)
                or (group == "replay" and replay is not None)
                or (group == "nutri_replay" and nutri is not None)
            ):
                raise CopyError(f"{where}: group defined twice")
            if group == "interface":
                interface = _parse_interface(raw)
            elif group == "replay":
                replay = parse_replay(raw)
            elif group == "nutri_replay":
                nutri = parse_nutri_replay(raw, book)
            else:
                groups[group] = {
                    str(key): _parse_entry(str(key), value, book, f"{where}.{key}")
                    for key, value in _mapping(raw, where).items()
                }
    # Both replays use the engine's words in interface.replay (controls, finished, ...).
    if replay is not None or nutri is not None:
        _check_fields(interface.get("replay", {}), REPLAY_LABEL_FIELDS, "interface.replay")
    if replay is not None:
        _check_fields(replay["log"], LOG_FIELDS, "replay.log")
    if nutri is not None:
        _check_fields(interface.get("nutri", {}), NUTRI_LABEL_FIELDS, "interface.nutri")
    return CopyBook(groups=groups, interface=interface, replay=replay, nutri=nutri)


def _check_fields(
    texts: Mapping[str, Any], required: Mapping[str, frozenset[str]], where: str
) -> None:
    """Each text the replay formats exists and names only the fields it is given."""
    for key, fields in required.items():
        if key not in texts:
            raise CopyError(f"{where}.{key} is missing")
        for _, name, _, _ in string.Formatter().parse(str(texts[key])):
            if name is not None and name not in fields:
                raise CopyError(f"{where}.{key}: unknown field {{{name}}}")


# --------------------------------------------------------------------------- replay


REPLAY_KEYS: frozenset[str] = frozenset(
    {"pin", "seconds", "players", "player_view", "choices", "questions", "answers"}
    | {"leaderboards", "log"}
)
LOG_KEYS: frozenset[str] = frozenset({"sent", "timer", "answer", "time_up", "reveal", "board"})
# The texts services.replay_states and the replay script use, with the fields each is given.
REPLAY_LABEL_FIELDS: Mapping[str, frozenset[str]] = {
    "question_of": frozenset({"n", "total"}),
    "seconds": frozenset({"n"}),
    "time_left": frozenset(),
    "answered_of": frozenset({"answered", "total"}),
    "correct": frozenset(),
    "wrong": frozenset(),
    "your_answer": frozenset(),
    "sent_waiting": frozenset(),
    "gain": frozenset({"points"}),
    "rank_of": frozenset({"rank", "total"}),
    "points": frozenset(),
    "board_start": frozenset(),
    "board_after": frozenset({"n"}),
    "col_rank": frozenset(),
    "col_player": frozenset(),
    "col_points": frozenset(),
    "controls": frozenset(),
    "step_name": frozenset(),
    "finished": frozenset(),
    "restarted": frozenset(),
    "host_screen": frozenset(),
    "player_screen": frozenset({"name"}),
    "board_me": frozenset(),
}
LOG_FIELDS: Mapping[str, frozenset[str]] = {
    "sent": frozenset({"n", "players", "options"}),
    "timer": frozenset({"seconds"}),
    "answer": frozenset({"player"}),
    "time_up": frozenset(),
    "reveal": frozenset({"answer"}),
    "board": frozenset(),
}
MARKS: frozenset[str] = frozenset({"✓", "✗", "—"})
# Leaderboard points as the board shows them ("0", "900", "1,750"): the replay subtracts them.
POINTS = re.compile(r"\d{1,3}(?:,\d{3})*")


def parse_replay(raw: Any) -> dict[str, Any]:
    """Check the invented game for internal consistency; it holds no claim about anyone."""
    data = _mapping(raw, "replay")
    if set(data) != REPLAY_KEYS:
        raise CopyError(f"replay: expected the keys {sorted(REPLAY_KEYS)}")
    players = [str(p) for p in data["players"]]
    questions = [_mapping(q, "replay.questions") for q in data["questions"]]
    count = len(questions)
    if not count:
        raise CopyError("replay.questions: the game needs at least one question")
    if data["player_view"] not in players:
        raise CopyError("replay.player_view must be one of the players")
    if len(data["choices"]) != count:
        raise CopyError("replay.choices: one choice per question")
    for number, (question, choice) in enumerate(zip(questions, data["choices"], strict=True), 1):
        where = f"replay.questions[{number}]"
        if question["correct"] not in question["options"] or choice not in question["options"]:
            raise CopyError(f"{where}: the correct answer and the choice must be options")
        arrivals = [name for name, _ in question["arrivals"]]
        if not set(arrivals) <= set(players) or len(set(arrivals)) != len(arrivals):
            raise CopyError(f"{where}: each arrival is a distinct player")
    answers = _mapping(data["answers"], "replay.answers")
    if set(answers) != set(players):
        raise CopyError("replay.answers: one row per player")
    for player, marks in answers.items():
        if len(marks) != count or not set(marks) <= MARKS:
            raise CopyError(f"replay.answers.{player}: one mark (✓, ✗ or —) per question")
    view = data["player_view"]
    for number, (question, choice) in enumerate(zip(questions, data["choices"], strict=True)):
        expected = "✓" if choice == question["correct"] else "✗"
        if answers[view][number] != expected:
            raise CopyError(f"replay: {view}'s answer {number + 1} disagrees with the choice")
    boards = data["leaderboards"]
    if len(boards) != count or any(sorted(n for n, _ in b) != sorted(players) for b in boards):
        raise CopyError("replay.leaderboards: one full leaderboard per question")
    if not all(POINTS.fullmatch(str(points)) for board in boards for _, points in board):
        raise CopyError('replay.leaderboards: points are whole numbers such as "1,750"')
    if set(_mapping(data["log"], "replay.log")) != LOG_KEYS:
        raise CopyError(f"replay.log: expected the keys {sorted(LOG_KEYS)}")
    return data


# --------------------------------------------------------------------------- nutri replay

NUTRI_KEYS: frozenset[str] = frozenset(
    {"facts", "patient", "recorded", "pace", "lines", "fields", "foods", "agenda"}
)
SPEAKERS: frozenset[str] = frozenset({"nutritionist", "patient"})
FIELD_KEYS: frozenset[str] = frozenset({"label", "value", "source"})
NUTRIENTS: tuple[str, ...] = ("kcal", "protein", "carbs", "fat")
FOOD_KEYS: frozenset[str] = frozenset({"meal", "food", *NUTRIENTS})
SLOT_FLAGS: tuple[str, ...] = ("confirmed", "reminder", "online")
SLOT_KEYS: frozenset[str] = frozenset({"time", "name", *SLOT_FLAGS})
# A transcript line is one sentence: a draft answer quotes it whole (nutriapp-ai-sources).
ONE_SENTENCE = re.compile(r"[^.!?]+[.!?]")
CLOCK = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d")
# The texts services and the replay script format for the nutriapp screens, with their fields.
NUTRI_LABEL_FIELDS: Mapping[str, frozenset[str]] = {
    "consultation_screen": frozenset(),
    "plan_screen": frozenset(),
    "consultation": frozenset({"patient"}),
    "rec": frozenset({"time"}),
    "recorded": frozenset({"time"}),
    "transcript": frozenset(),
    "requested": frozenset(),
    "draft": frozenset(),
    "nutritionist": frozenset(),
    "patient": frozenset(),
    "source": frozenset(),
    "dose": frozenset(),
    "review": frozenset({"answers", "sources"}),
    "approve": frozenset(),
    "approved": frozenset(),
    "meal_plan": frozenset(),
    "totals": frozenset(),
    "energy": frozenset(),
    "protein": frozenset(),
    "carbs": frozenset(),
    "fat": frozenset(),
    "kcal": frozenset({"n"}),
    "grams": frozenset({"n"}),
    "agenda": frozenset(),
    "confirmed": frozenset(),
    "reminder": frozenset(),
    "online": frozenset(),
    "note": frozenset(),
    "empty_transcript": frozenset(),
    "empty_draft": frozenset(),
    "empty_foods": frozenset(),
    "empty_agenda": frozenset(),
    "no_total": frozenset(),
    "say_recording": frozenset(),
    "say_line": frozenset({"speaker", "text"}),
    "say_stopped": frozenset(),
    "say_field": frozenset({"label", "value", "source"}),
    "say_dose": frozenset({"label"}),
    "say_review": frozenset(),
    "say_approved": frozenset(),
    "say_food": frozenset({"meal", "food", "kcal", "protein", "carbs", "fat"}),
    "say_slot": frozenset({"time", "name", "tags"}),
}


def _whole(value: Any, where: str, *, least: int = 0) -> int:
    """A whole number, not a bool (YAML's ``true`` is an int in Python), at least ``least``."""
    if isinstance(value, bool) or not isinstance(value, int) or value < least:
        raise CopyError(f"{where}: expected a whole number of at least {least}")
    return value


def _flag(value: Any, where: str) -> bool:
    if not isinstance(value, bool):
        raise CopyError(f"{where}: expected true or false")
    return value


def _list(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list) or not value:
        raise CopyError(f"{where}: expected a non-empty list")
    return value


def parse_nutri_replay(raw: Any, book: FactBook) -> dict[str, Any]:
    """Check the invented consultation; it holds no claim about anyone, but it shows what
    nutriapp does, so it names the facts it depends on (services.nutri_ready)."""
    data = _mapping(raw, "nutri_replay")
    if set(data) != NUTRI_KEYS:
        raise CopyError(f"nutri_replay: expected the keys {sorted(NUTRI_KEYS)}")
    known = {f.id for f in book.facts}
    facts = tuple(
        _text(f, "nutri_replay.facts") for f in _list(data["facts"], "nutri_replay.facts")
    )
    if missing := sorted(set(facts) - known):
        raise CopyError(f"nutri_replay.facts: unknown facts {missing}")
    lines = []
    for number, line in enumerate(_list(data["lines"], "nutri_replay.lines"), 1):
        where = f"nutri_replay.lines[{number}]"
        if (
            not isinstance(line, list)
            or len(line) != 2
            or not isinstance(line[0], str)
            or line[0] not in SPEAKERS
        ):
            raise CopyError(f"{where}: expected [nutritionist|patient, text]")
        text = _text(line[1], where)
        if not ONE_SENTENCE.fullmatch(text):
            raise CopyError(f"{where}: one sentence per line, so an answer quotes it whole")
        lines.append({"speaker": str(line[0]), "text": text})
    fields = []
    for number, item in enumerate(_list(data["fields"], "nutri_replay.fields"), 1):
        where = f"nutri_replay.fields[{number}]"
        entry = _mapping(item, where)
        if not FIELD_KEYS <= set(entry) <= FIELD_KEYS | {"dose"}:
            raise CopyError(f"{where}: expected label, value, source and an optional dose")
        source = _whole(entry["source"], f"{where}.source", least=1)
        if source > len(lines):
            raise CopyError(f"{where}.source: no line {source}")
        fields.append(
            {
                "label": _text(entry["label"], where),
                "value": _text(entry["value"], where),
                "source": source,
                "dose": _flag(entry.get("dose", False), f"{where}.dose"),
            }
        )
    foods = []
    for number, item in enumerate(_list(data["foods"], "nutri_replay.foods"), 1):
        where = f"nutri_replay.foods[{number}]"
        entry = _mapping(item, where)
        if set(entry) != FOOD_KEYS:
            raise CopyError(f"{where}: expected the keys {sorted(FOOD_KEYS)}")
        foods.append(
            {
                "meal": _text(entry["meal"], where),
                "food": _text(entry["food"], where),
                **{key: _whole(entry[key], f"{where}.{key}") for key in NUTRIENTS},
            }
        )
    agenda: list[dict[str, str | bool]] = []
    for number, item in enumerate(_list(data["agenda"], "nutri_replay.agenda"), 1):
        where = f"nutri_replay.agenda[{number}]"
        entry = _mapping(item, where)
        if set(entry) != SLOT_KEYS:
            raise CopyError(f"{where}: expected the keys {sorted(SLOT_KEYS)}")
        time = _text(entry["time"], where)
        if not CLOCK.fullmatch(time):
            raise CopyError(f"{where}.time: expected HH:MM")
        if agenda and time <= str(agenda[-1]["time"]):
            raise CopyError(f"{where}.time: appointments in order of time")
        slot: dict[str, str | bool] = {"time": time, "name": _text(entry["name"], where)}
        slot |= {key: _flag(entry[key], f"{where}.{key}") for key in SLOT_FLAGS}
        agenda.append(slot)
    return {
        "facts": facts,
        "patient": _text(data["patient"], "nutri_replay.patient"),
        "recorded": _whole(data["recorded"], "nutri_replay.recorded"),
        "pace": _whole(data["pace"], "nutri_replay.pace", least=1),
        "lines": lines,
        "fields": fields,
        "foods": foods,
        "agenda": agenda,
    }


# --------------------------------------------------------------------------- loading


@lru_cache(maxsize=4)
def _load_cached(directory: str, stamp: tuple[tuple[str, int], ...], facts: FactBook) -> CopyBook:
    documents: dict[str, Any] = {}
    for name, _ in stamp:
        with open(Path(directory) / name, encoding="utf-8") as handle:
            try:
                documents[name] = yaml.safe_load(handle)
            except yaml.YAMLError as exc:
                raise CopyError(f"{name}: invalid YAML: {exc}") from exc
    return parse_copy(documents, facts)


def load_copy(directory: Path | None = None, book: FactBook | None = None) -> CopyBook:
    """Load every ``*.yaml`` file in the copy directory, re-reading them when one changes."""
    target = Path(directory or settings.COPY_DIR)
    files = sorted(target.glob("*.yaml"))
    if not files:
        raise CopyError(f"no copy files in {target}")
    stamp = tuple((path.name, path.stat().st_mtime_ns) for path in files)
    return _load_cached(str(target), stamp, book or load_factbook())


# --------------------------------------------------------------------------- rendering


def evidence_href(book: FactBook, fact_id: str) -> str | None:
    """A fact's evidence as a link target, or None.

    Only an approved, public fact with ``link`` evidence, and only an https URL with a host: the
    local preview shows a draft's sentence (with its badge), never its unapproved evidence.
    """
    fact = next((f for f in book.facts if f.id == fact_id), None)
    if fact is None or not fact.public or fact.is_draft or fact.evidence.type != "link":
        return None
    url = fact.evidence.ref
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return None
    if parts.scheme != "https" or not host or any(char.isspace() for char in url):
        return None
    return url


def typeset_plain(text: str) -> str:
    """Typography that needs no markup: U+2019 apostrophes, a number glued to its unit."""
    return _UNIT.sub(rf"\1{NBSP}\2", _APOSTROPHE.sub(RSQUO, text))


def typeset(text: str) -> SafeString:
    """Escape plain text and set its typography.

    An apostrophe between letters becomes U+2019; a hyphenated word ("real-time", "UTC-3")
    never breaks at its hyphen; a number and its unit ("20 s", "25 h") stay on one line.
    """
    html = str(escape(typeset_plain(text)))
    # Safe: the text was escaped above; only this fixed pattern adds markup.
    return mark_safe(_HYPHENATED.sub(r'<span class="nobr">\1</span>', html))  # noqa: S308  # nosec B308 B703


@dataclass(frozen=True)
class Renderer:
    """Renders entries under one visibility rule (``FactBook``'s: approved and public)."""

    book: FactBook
    show_drafts: bool
    values: Mapping[str, str] = field(default_factory=dict)
    # page:<name> → href, or None when the destination does not exist yet.
    page_href: Callable[[str], str | None] = lambda name: None
    draft_label: str = "draft"

    def _state(self, ref: str) -> tuple[bool, bool]:
        """(visible, is_draft) for one cited reference."""
        if ref == UI:
            return True, False
        kind, _, rest = ref.partition(".")
        if kind == "profile":
            draft = self.book.profile.is_draft
            return self.show_drafts or not draft, draft
        if kind == "projects":
            project = self._project(rest.partition(".")[0])
            if project is None:
                return False, False
            return True, all(f.is_draft for f in project.facts)
        fact = next(f for f in self.book.facts if f.id == ref)
        visible = fact.public and (self.show_drafts or not fact.is_draft)
        return visible, fact.is_draft

    @cached_property
    def _projects(self) -> dict[str, Project]:
        """The visible projects, computed once per page rather than once per sentence."""
        return {p.slug: p for p in self.book.visible_projects(show_drafts=self.show_drafts)}

    def _project(self, slug: str) -> Project | None:
        return self._projects.get(slug)

    def _verbatim(self, ref: str) -> str:
        kind, _, rest = ref.partition(".")
        if kind == "profile":
            return str(getattr(self.book.profile, rest))
        if kind == "projects":
            slug, _, project_field = rest.partition(".")
            project = self._project(slug)
            assert project is not None  # noqa: S101  # nosec B101  # _state checked it
            return project.status_label if project_field == "status" else project.name
        return next(f.claim for f in self.book.facts if f.id == ref)

    def _href(self, target: str) -> str | None:
        kind, _, ref = target.partition(":")
        if kind == "page":
            return self.page_href(ref)
        return evidence_href(self.book, ref)

    def _fill(self, text: str) -> str:
        def value(match: re.Match[str]) -> str:
            name = match.group(1)
            if name not in self.values:
                raise CopyError(f"placeholder {{{name}}} has no value on this page")
            return self.values[name]

        return PLACEHOLDER.sub(value, text)

    def render(self, entry: Entry) -> Rendered | None:
        """The entry as HTML, or None when a cited fact may not be shown."""
        states = [self._state(ref) for ref in entry.facts]
        if not all(visible for visible, _ in states):
            return None
        is_draft = any(draft for _, draft in states)
        text = self._verbatim(entry.verbatim) if entry.verbatim else self._fill(entry.text)
        # Cut the sentence at its link words, so typography never reaches an href.
        segments: list[tuple[str, str | None]] = [(text, None)]
        for words, target in entry.links:
            href = self._href(target)
            if href is None:
                continue  # the words stay plain text until the destination exists
            for index, (segment, link) in enumerate(segments):
                if link is None and words in segment:
                    before, _, after = segment.partition(words)
                    segments[index : index + 1] = [(before, None), (words, href), (after, None)]
                    break
        pieces = [
            typeset(segment)
            if href is None
            else format_html('<a href="{}" class="link">{}</a>', href, typeset(segment))
            for segment, href in segments
            if segment
        ]
        return Rendered(
            html=format_html_join("", "{}", ((piece,) for piece in pieces)),
            is_draft=is_draft,
            badge=self.draft_label,
            plain=_APOSTROPHE.sub(RSQUO, text),
        )

    def group(self, copy: CopyBook, name: str) -> dict[str, Rendered]:
        """Every visible entry of a group, by key; hidden entries are absent."""
        result: dict[str, Rendered] = {}
        for key, entry in copy.group(name).items():
            rendered = self.render(entry)
            if rendered is not None:
                result[key] = rendered
        return result
