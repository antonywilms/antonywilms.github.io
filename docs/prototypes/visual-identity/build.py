"""Generate the V.5/V.6 visual-identity prototypes through the site's own facts loader.

Every sentence comes from ``copy.yaml``, which quotes the fact-checked page scripts in
``docs/copy/``; every claim is gated by ``apps.core.facts``, the loader the site uses.
The build fails instead of rendering something the site could not say.

Usage (from the repository root):
    uv run python docs/prototypes/visual-identity/build.py            # approved facts only
    uv run python docs/prototypes/visual-identity/build.py --drafts   # local preview, drafts/
    uv run python docs/prototypes/visual-identity/build.py --check    # fail if output is stale
    uv run python docs/prototypes/visual-identity/build.py --date 2026-07-15  # US summer hours
"""

from __future__ import annotations

import argparse
import datetime as dt
import itertools
import json
import re
import sys
from dataclasses import KW_ONLY, dataclass, field
from pathlib import Path
from typing import Any, cast
from zoneinfo import ZoneInfo

import yaml
from django.conf import settings
from django.template import Context, Engine
from django.utils.html import format_html, format_html_join
from django.utils.safestring import SafeString

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apps.core.facts import (  # noqa: E402
    PROJECT_STATUS_LABELS,
    FactBook,
    FactsError,
    load_factbook,
)

# Inputs. Tests point these at temporary copies; nothing below writes to them.
FACTS_FILE = ROOT / "content" / "facts.yaml"
COPY_FILE = HERE / "copy.yaml"
TEMPLATES = HERE
SITE_CSS = ROOT / "static" / "dist" / "site.css"
INPUT_CSS = ROOT / "assets" / "css" / "input.css"
ADR_DIR = ROOT / "docs" / "adr"
# Sentences may be quoted only from the reviewed page scripts, or from the plan (headlines).
COPY_SOURCES_DIR = ROOT / "docs" / "copy"
PLAN_FILE = ROOT / "docs" / "visual-identity-plan.md"
# Outputs.
OUT = HERE
BUILD_INFO = OUT / "build-info.json"

INVALID = "@@INVALID-TEMPLATE-VARIABLE@@"
UI = "ui"
EN_DASH = chr(0x2013)
MIDDLE_DOT = chr(0x00B7)
NBSP = chr(0x00A0)

# Conditional sentences (``when:`` in copy.yaml). Each turns true only when the site ships it.
CONDITIONS: dict[str, bool] = {"site_ships_htmx_and_alpine": False}

# Values and destinations the plan leaves undecided, or pages these prototypes do not build.
# They render as visibly marked placeholders: never an invented value, never a link to "#".
UNDECIDED = frozenset(
    {
        "deploy_date",
        "contact_email",
        "booking_url",
        "repo_url",
        "resume_pdf_url",
        "github_url",
        "about_page",
        "resume_page",
        "cs50_page",
    }
)

# Where every action and navigation link goes: a page here, a fact's evidence URL, or an
# undecided placeholder.
TARGETS: dict[str, str] = {
    "home": "page:home",
    "work": "page:work-quizlive",
    "email": "{contact_email}",
    "booking": "{booking_url}",
    "resume_pdf": "{resume_pdf_url}",
    "github": "{github_url}",
    "linkedin": "fact:career-product-development-since-2011",
    "about": "{about_page}",
    "resume": "{resume_page}",
    "how_built": "{about_page}",
    "more_about": "{about_page}",
    "cs50": "{cs50_page}",
}

# Entries rendered as plain text in the document head.
PLAIN_KEYS = frozenset({"title", "description"})

PAGES: dict[str, str] = {"home": "index.html", "work-quizlive": "work-quizlive.html"}
PAGE_GROUP: dict[str, str] = {"home": "home", "work-quizlive": "case"}
# Copy that only round-2 directions render (V.6): the A, B and C pages stay the round-1 record,
# so these entries are required on a page only when its direction renders round-2 copy.
ROUND2_GROUP: dict[str, str] = {"home": "home_round2"}
# The headline variants of plan 7.4. The same letters are the copy keys headline_a/_b/_c in
# copy.yaml, the data-headline values in parts/home.html and the radio values in
# parts/toolbar.html, which toolbar.js reads.
HEADLINES = frozenset({"a", "b", "c"})


class BuildError(Exception):
    """The prototypes would say something the copy or the facts do not back."""


@dataclass(frozen=True)
class Direction:
    slug: str
    letter: str
    toolbar_key: str
    _: KW_ONLY
    annotate: bool
    title_block: bool
    status_chip: bool
    # The headline variant rendered visible by default (plan 7.4); the toolbar can switch it.
    headline: str = "a"
    # Host and player panes drawn as a laptop and a phone (CSS frames, no images).
    devices: bool = False
    # Renders the round-2 copy group of each page (ROUND2_GROUP): the portrait alt is empty,
    # so today that is the CS50 row; the caption follows the phone and the log.
    round2: bool = False

    def __post_init__(self) -> None:
        if self.headline not in HEADLINES:
            raise BuildError(f"{self.slug}: unknown headline variant {self.headline!r}")


DIRECTIONS: tuple[Direction, ...] = (
    # V.6 round 2: B's hero and proof panel, lighter, over A's sections. Listed first, so the
    # toolbar names it first.
    Direction(
        "combined",
        "R2",
        "combined",
        annotate=False,
        title_block=True,
        status_chip=False,
        devices=True,
        round2=True,
    ),
    Direction("a-drawing-sheet", "A", "a", annotate=True, title_block=True, status_chip=False),
    Direction("b-product-console", "B", "b", annotate=False, title_block=False, status_chip=True),
    Direction("c-editorial", "C", "c", annotate=False, title_block=False, status_chip=False),
)


def extra_groups(direction: Direction, page: str) -> tuple[str, ...]:
    """The copy groups a page must render beyond "shared" and its own: the round-2 group of a
    round-2 direction, nothing for the others."""
    if direction.round2 and page in ROUND2_GROUP:
        return (ROUND2_GROUP[page],)
    return ()


ENTRY_KEYS = frozenset({"text", "facts", "source", "verbatim", "links", "long", "when", "split"})
COPY_KEYS = frozenset({"sources", "entries", "replay", "interface"})
REPLAY_KEYS = frozenset(
    {
        "pin",
        "seconds",
        "players",
        "player_view",
        "choices",
        "questions",
        "answers",
        "leaderboards",
        "log",
    }
)
QUESTION_KEYS = frozenset({"text", "options", "correct", "arrivals"})
LOG_KEYS = frozenset({"sent", "timer", "answer", "time_up", "reveal", "board"})
# A placeholder name starts with a letter; digits may follow ("{cs50_page}").
PLACEHOLDER = re.compile(r"\{([a-z][a-z0-9_]*)\}")
# A whole number of two or more digits (not part of a longer number).
NUMBER = re.compile(r"(?<!\d)\d{2,}(?!\d)")
AVAILABILITY = re.compile(
    r"Available for remote contract work Monday to Friday, "
    r"(?P<start>\d{2}):(?P<start_min>\d{2})" + EN_DASH + r"(?P<end>\d{2}):(?P<end_min>\d{2}) "
    r"Brasília time \(UTC(?P<offset>[+-]\d{1,2})\), "
    r"up to (?P<hours>\d{1,2}) hours a week\."
)
# A number and its unit stay on one line: "20 s", "20 h", "10 pm".
UNIT = re.compile(r"(\d) (s|h|am|pm)\b")
# Hyphenated words never break at the hyphen ("real-time", "sales-team").
HYPHENATED = re.compile(r"(\w+(?:-\w+)+)")
CORRECT, WRONG, NO_ANSWER = chr(0x2713), chr(0x2717), chr(0x2014)
# Correct, wrong (a multiplication sign: Plex has no ballot x), waiting, no answer.
GLYPH = {"correct": CORRECT, "wrong": chr(0x00D7), "pending": chr(0x2026), "none": NO_ANSWER}
# Result kinds drawn with the design system's outcome components.
OUTCOME = {
    "correct": "outcome-correct",
    "wrong": "outcome-incorrect",
    "pending": "outcome-pending",
    "none": "outcome-none",
    "answered": "",
}


# --------------------------------------------------------------------------- facts


@dataclass(frozen=True)
class Resolved:
    """A fact id as the copy file sees it."""

    text: str
    items: tuple[str, ...]
    state: str  # "approved", "draft" (visible only with --drafts) or "hidden"
    url: str | None = None


def index_facts(book: FactBook) -> dict[str, Resolved]:
    """Every id a copy entry may cite, with the visibility the site's loader gives it."""
    approved = {f.id for f in book.visible_facts(show_drafts=False)}
    with_drafts = {f.id for f in book.visible_facts(show_drafts=True)}
    index: dict[str, Resolved] = {}
    for fact in book.facts:
        state = (
            "approved" if fact.id in approved else "draft" if fact.id in with_drafts else "hidden"
        )
        url = fact.evidence.ref if fact.evidence.type == "link" else None
        index[fact.id] = Resolved(fact.claim, (), state, url)
    profile = book.profile
    profile_state = "approved" if not profile.is_draft else "draft"
    for name in ("name", "headline", "location", "availability", "timezone"):
        index[f"profile.{name}"] = Resolved(str(getattr(profile, name)), (), profile_state)
    shown = {p.slug for p in book.visible_projects(show_drafts=False)}
    shown_drafts = {p.slug for p in book.visible_projects(show_drafts=True)}
    for project in book.projects:
        slug = project.slug
        state = "approved" if slug in shown else "draft" if slug in shown_drafts else "hidden"
        label = PROJECT_STATUS_LABELS[project.status]
        index[f"projects.{slug}.name"] = Resolved(project.name, (), state)
        index[f"projects.{slug}.status"] = Resolved(label, (), state)
        index[f"projects.{slug}.stack"] = Resolved(", ".join(project.stack), project.stack, state)
    for adr in sorted(ADR_DIR.glob("[0-9][0-9][0-9][0-9]-*.md")):
        number = adr.name[:4]
        if number != "0000":
            index[f"adr:{number}"] = Resolved(adr.stem, (), "approved")
    return index


# --------------------------------------------------------------------------- sources


def normalise(text: str) -> str:
    return " ".join(text.split())


def source_path(ref: str, where: str) -> Path:
    """A copy source must be a page script in docs/copy/ or the plan file; nothing else."""
    path = (ROOT / ref).resolve()
    if path == PLAN_FILE.resolve():
        return path
    if path.suffix == ".md" and path.parent == COPY_SOURCES_DIR.resolve():
        return path
    raise BuildError(f"{where}: {ref!r} is not a page script in docs/copy/ or the plan")


def load_sources(raw: Any) -> dict[str, str]:
    """The reviewed texts every sentence must be quoted from, whitespace normalised."""
    sources: dict[str, str] = {}
    for name, ref in mapping(raw, "sources").items():
        path_text, _, section = str(ref).partition("#")
        path = source_path(path_text, f"copy.yaml sources.{name}")
        text = path.read_text(encoding="utf-8")
        if section:
            text = markdown_section(text, section, path_text)
        sources[str(name)] = normalise(text)
    return sources


def markdown_section(text: str, number: str, where: str) -> str:
    """The body of the ``### <number>`` heading, up to the next heading of level 2 or 3."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"### {number} ")), None)
    if start is None:
        raise BuildError(f"{where}: no section '### {number}'")
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith(("## ", "### "))),
        len(lines),
    )
    return "\n".join(lines[start:end])


# --------------------------------------------------------------------------- copy


@dataclass
class Copy:
    html: dict[str, dict[str, SafeString]] = field(default_factory=dict)
    lists: dict[str, dict[str, tuple[str, ...]]] = field(default_factory=dict)
    plain: dict[str, dict[str, str]] = field(default_factory=dict)
    required: dict[str, list[str]] = field(default_factory=dict)


@dataclass(frozen=True)
class Env:
    facts: dict[str, Resolved]
    sources: dict[str, str]
    drafts: bool
    year: int
    us_hours: dict[str, str]
    draft_label: str
    placeholder_label: str
    page_links: dict[str, str]


def mapping(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise BuildError(f"{where}: expected a mapping, got {type(value).__name__}")
    return cast("dict[str, Any]", value)


def text_list(value: Any, where: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise BuildError(f"{where}: expected a list of text")
    return cast("list[str]", value)


def plain_text(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BuildError(f"{where}: expected text")
    return normalise(value)


def required_entry(copy: Copy, group: str, key: str) -> str:
    """The plain text of a copy entry the build depends on; a clear error if it is hidden."""
    try:
        return copy.plain[group][key]
    except KeyError:
        raise BuildError(
            f"copy.yaml entries.{group}.{key} is required but missing or hidden "
            "(a fact it cites is not approved)"
        ) from None


def label(labels: dict[str, str], key: str, **values: object) -> str:
    """An interface or log text by key, with its placeholders filled; errors name the key."""
    if key not in labels:
        raise BuildError(f"copy.yaml: label {key!r} is missing")
    try:
        return labels[key].format(**{k: str(v) for k, v in values.items()})
    except (KeyError, IndexError, ValueError) as exc:
        raise BuildError(
            f"copy.yaml: label {key!r} has a stray or unknown placeholder ({exc})"
        ) from None


def quoted(text: str, source: str | None, env: Env, where: str) -> None:
    """Fail unless the text is word for word in its source (or in either page script)."""
    names = [source] if source else ["home", "work_quizlive"]
    for name in names:
        if name not in env.sources:
            raise BuildError(f"{where}: unknown source '{name}'")
        if normalise(text) in env.sources[name]:
            return
    raise BuildError(f"{where}: not found word for word in {', '.join(names)}: {text!r}")


def state_of(fact_ids: list[str], env: Env, where: str) -> str:
    """'approved', 'draft' or 'hidden' for a sentence that relies on these facts."""
    if not fact_ids:
        raise BuildError(f"{where}: cite at least one fact id, or 'ui'")
    states = []
    for fid in fact_ids:
        if fid == UI:
            continue
        if fid not in env.facts:
            raise BuildError(f"{where}: unknown fact id '{fid}'")
        states.append(env.facts[fid].state)
    if UI in fact_ids and states:
        raise BuildError(f"{where}: 'ui' text cannot also cite facts")
    if "hidden" in states:
        return "hidden"
    return "draft" if "draft" in states else "approved"


def check_numbers(text: str, fact_ids: list[str], env: Env, where: str) -> None:
    """Every whole number of two or more digits must be a whole number in a cited fact."""
    if fact_ids == [UI]:
        return
    evidence = " ".join(env.facts[f].text for f in fact_ids if f in env.facts)
    backed = set(re.findall(r"\d+", evidence))
    for number in NUMBER.findall(PLACEHOLDER.sub("", text)):
        if number not in backed:
            raise BuildError(f"{where}: the number {number} is not in {fact_ids}")
    if "profile.name" in fact_ids and env.facts["profile.name"].text not in text:
        raise BuildError(f"{where}: cites profile.name but does not contain the name")


def typeset(text: str) -> str:
    """Typographic apostrophes and unbreakable units; applied after the word-for-word check."""
    return UNIT.sub(rf"\1{NBSP}\2", text.replace("'", chr(0x2019)))


def marked(text: str) -> SafeString:
    """Escaped text in which hyphenated words cannot break at the hyphen."""
    pieces: list[SafeString] = []
    for i, part in enumerate(HYPHENATED.split(text)):
        if not part:
            continue
        if i % 2:
            pieces.append(format_html('<span class="nobr">{}</span>', typeset(part)))
        else:
            pieces.append(format_html("{}", typeset(part)))
    return join(pieces)


def linked(text: str, links: dict[str, str], env: Env, where: str) -> SafeString:
    pieces: list[SafeString] = []
    rest = text
    for phrase, target in links.items():
        at = rest.find(phrase)
        if at < 0:
            raise BuildError(f"{where}: link text '{phrase}' is not in the sentence (in order)")
        href = link_target(target, env, where)
        pieces.append(marked(rest[:at]))
        pieces.append(format_html('<a class="link" href="{}">{}</a>', href, marked(phrase)))
        rest = rest[at + len(phrase) :]
    pieces.append(marked(rest))
    return join(pieces)


def link_target(target: str, env: Env, where: str) -> str:
    kind, _, ref = target.partition(":")
    if kind == "page" and ref in env.page_links:
        return env.page_links[ref]
    if kind == "fact" and ref in env.facts:
        url = env.facts[ref].url
        if url and url.startswith("https://") and env.facts[ref].state == "approved":
            return url
        raise BuildError(f"{where}: fact '{ref}' has no approved https evidence link")
    raise BuildError(f"{where}: unknown link target '{target}'")


def join(pieces: list[SafeString]) -> SafeString:
    return format_html_join("", "{}", ((p,) for p in pieces))


def placeholder_html(name: str, env: Env) -> SafeString:
    return format_html(
        '<span class="proto-placeholder">{{{}}}<span class="proto-sr"> {}</span></span>',
        name,
        env.placeholder_label,
    )


def inline(text: str, links: dict[str, str], env: Env, where: str) -> SafeString:
    """Escape the sentence, fill its placeholders and turn the named phrases into links."""
    parts = PLACEHOLDER.split(text)
    pieces: list[SafeString] = []
    for i, part in enumerate(parts):
        if i % 2 == 0:
            if part:
                pieces.append(linked(part, links, env, where) if links else marked(part))
            continue
        if part in env.us_hours:
            pieces.append(marked(env.us_hours[part]))
        elif part == "current_year":
            pieces.append(format_html("{}", env.year))
        elif part in UNDECIDED:
            pieces.append(placeholder_html(part, env))
        else:
            raise BuildError(f"{where}: unknown placeholder {{{part}}}")
    return join(pieces)


def resolve_targets(env: Env) -> dict[str, dict[str, str]]:
    """Each named destination as {"href": ...} or {"placeholder": ...} (never "#")."""
    result: dict[str, dict[str, str]] = {}
    for name, target in TARGETS.items():
        undecided = PLACEHOLDER.fullmatch(target)
        if undecided:
            if undecided.group(1) not in UNDECIDED:
                raise BuildError(f"TARGETS[{name!r}]: {target} is not an undecided placeholder")
            result[name] = {"placeholder": undecided.group(1)}
        else:
            result[name] = {"href": link_target(target, env, f"TARGETS[{name!r}]")}
    return result


def load_copy(raw_entries: Any, env: Env) -> Copy:
    copy = Copy()
    for group, entries in mapping(raw_entries, "entries").items():
        copy.html[group], copy.lists[group], copy.plain[group] = {}, {}, {}
        copy.required[group] = []
        for key, raw in mapping(entries, f"entries.{group}").items():
            where = f"copy.yaml entries.{group}.{key}"
            entry = {"text": raw, "facts": [UI]} if isinstance(raw, str) else mapping(raw, where)
            unknown = sorted(set(entry) - ENTRY_KEYS)
            if unknown:
                raise BuildError(f"{where}: unknown keys {unknown}")
            if "verbatim" in entry:
                add_verbatim(copy, group, key, str(entry["verbatim"]), env, where)
            else:
                add_sentence(copy, group, key, entry, env, where)
    return copy


def add_verbatim(copy: Copy, group: str, key: str, fid: str, env: Env, where: str) -> None:
    if fid not in env.facts:
        raise BuildError(f"{where}: unknown fact id '{fid}'")
    fact = env.facts[fid]
    if fact.state == "hidden" or (fact.state == "draft" and not env.drafts):
        return
    if fact.items:
        if fact.state == "draft":
            raise BuildError(f"{where}: a draft list has no badge position yet")
        copy.lists[group][key] = fact.items
        copy.required[group].extend(fact.items)
        return
    html = marked(fact.text)
    if fact.state == "draft":
        html = format_html('{} <span class="draft-badge">{}</span>', html, env.draft_label)
    copy.html[group][key] = html
    copy.plain[group][key] = typeset(fact.text)
    copy.required[group].append(str(html))


def add_sentence(
    copy: Copy, group: str, key: str, entry: dict[str, Any], env: Env, where: str
) -> None:
    text = plain_text(entry.get("text"), where)
    fact_ids = text_list(entry.get("facts"), f"{where}.facts")
    source = entry.get("source")
    if source is not None and not isinstance(source, str):
        raise BuildError(f"{where}: source must be a name")
    quoted(text, source, env, where)
    long = entry.get("long")
    if long is not None:
        condition = entry.get("when")
        if not isinstance(condition, str) or condition not in CONDITIONS:
            raise BuildError(f"{where}: 'long' needs a known 'when' condition")
        long = plain_text(long, f"{where}.long")
        quoted(long, source, env, f"{where}.long")
        if CONDITIONS[condition]:
            text = long
    elif "when" in entry:
        raise BuildError(f"{where}: 'when' without 'long'")
    state = state_of(fact_ids, env, where)
    check_numbers(text, fact_ids, env, where)
    if state == "hidden" or (state == "draft" and not env.drafts):
        return
    links = {str(k): str(v) for k, v in mapping(entry.get("links") or {}, where).items()}
    html = inline(text, links, env, where)
    if state == "draft":
        html = format_html('{} <span class="draft-badge">{}</span>', html, env.draft_label)
    copy.html[group][key] = html
    copy.plain[group][key] = typeset(PLACEHOLDER.sub("", text))
    separator = entry.get("split")
    if key in PLAIN_KEYS:
        # <title> and the meta description render the plain text (escaped), not markup.
        copy.required[group].append(str(format_html("{}", copy.plain[group][key])))
        return
    if separator is None:
        copy.required[group].append(str(html))
        return
    pieces = tuple(inline(part, links, env, where) for part in split_text(text, separator, where))
    copy.lists[group][f"{key}_parts"] = pieces
    copy.required[group].extend(str(p) for p in pieces)


def split_text(text: str, separator: Any, where: str) -> list[str]:
    """Cut a sentence where the template sets its pieces apart; each piece renders alone."""
    pieces = text.split(str(separator))
    if len(pieces) < 2:
        raise BuildError(f"{where}: the separator {separator!r} is not in the sentence")
    return pieces


def load_interface(raw: Any, where: str = "interface") -> dict[str, Any]:
    """Interface labels: plain text that makes no claim, so it may hold no number."""
    result: dict[str, Any] = {}
    for key, value in mapping(raw, where).items():
        if isinstance(value, dict):
            result[str(key)] = load_interface(value, f"{where}.{key}")
        elif isinstance(value, str):
            if re.search(r"\d", value):
                raise BuildError(f"copy.yaml {where}.{key}: interface text may not hold a digit")
            result[str(key)] = value
        else:
            raise BuildError(f"{where}.{key}: expected text")
    return result


# --------------------------------------------------------------------------- availability


def us_hours(availability: str, timezone: str, day: dt.date) -> tuple[dict[str, str], str]:
    """Convert the Brasilia hours in profile.availability to US Eastern and Pacific for a day."""
    match = AVAILABILITY.fullmatch(availability)
    if not match:
        raise BuildError(
            "profile.availability changed shape; update the AVAILABILITY pattern in build.py "
            f"before the US hours can be computed: {availability!r}"
        )
    home = ZoneInfo(timezone)
    start = dt.datetime.combine(day, dt.time(int(match["start"]), int(match["start_min"])), home)
    end_day = day + dt.timedelta(days=1) if match["end"] == "00" else day
    end = dt.datetime.combine(end_day, dt.time(int(match["end"]), int(match["end_min"])), home)
    offset = start.utcoffset()
    if offset is None or offset != dt.timedelta(hours=int(match["offset"])):
        raise BuildError(
            f"{timezone} is not UTC{match['offset']} on {day}; the fact is out of date"
        )
    hours = {
        "us_eastern_hours": clock_span(start, end, "America/New_York"),
        "us_pacific_hours": clock_span(start, end, "America/Los_Angeles"),
    }
    expected = f"{match['start']}:{match['start_min']}{EN_DASH}{match['end']}:{match['end_min']}"
    return hours, expected + f"|UTC{match['offset']}|up to {match['hours']} h"


def clock_span(start: dt.datetime, end: dt.datetime, zone: str) -> str:
    a, b = start.astimezone(ZoneInfo(zone)), end.astimezone(ZoneInfo(zone))
    (na, ma), (nb, mb) = clock(a), clock(b)
    return f"{na}{EN_DASH}{nb} {mb}" if ma == mb else f"{na} {ma}{EN_DASH}{nb} {mb}"


def clock(moment: dt.datetime) -> tuple[str, str]:
    hour = moment.hour % 12 or 12
    number = f"{hour}" if moment.minute == 0 else f"{hour}:{moment.minute:02d}"
    return number, "am" if moment.hour < 12 else "pm"


def check_availability_line(line: str, expected: str) -> None:
    """The hours typed in the copy line must be the hours in the fact."""
    for piece in expected.split("|"):
        if piece not in line:
            raise BuildError(f"home.availability does not match profile.availability ({piece})")


# --------------------------------------------------------------------------- replay


@dataclass(frozen=True)
class Question:
    text: str
    options: tuple[str, ...]
    correct: str
    arrivals: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class Replay:
    pin: str
    seconds: int
    players: tuple[str, ...]
    player_view: str
    # The option the player shown on the phone picks in each question (home.md).
    choices: tuple[str, ...]
    questions: tuple[Question, ...]
    answers: dict[str, tuple[str, ...]]
    boards: tuple[tuple[tuple[str, str], ...], ...]
    log: dict[str, str]


def load_replay(raw: Any, home: str) -> Replay:
    """The invented game, each value checked against home.md's "Synthetic replay content"."""
    data = mapping(raw, "replay")
    unknown = sorted(set(data) - REPLAY_KEYS)
    if unknown:
        raise BuildError(f"replay: unknown keys {unknown}")

    def found(text: str, what: str) -> None:
        if normalise(text) not in home:
            raise BuildError(f"replay {what}: not in home.md: {text!r}")

    pin = plain_text(data.get("pin"), "pin")
    seconds = data.get("seconds")
    if not isinstance(seconds, int) or isinstance(seconds, bool):
        raise BuildError("replay.seconds: expected a whole number")
    players = tuple(text_list(data.get("players"), "replay.players"))
    found(f'"{pin}"', "pin")
    found(f"Timer per question: {seconds} s", "seconds")
    found("Players: " + ", ".join(players), "players")
    questions = []
    for n, item in enumerate(cast("list[Any]", data.get("questions") or []), start=1):
        q = mapping(item, f"replay.questions[{n}]")
        if set(q) != QUESTION_KEYS:
            raise BuildError(f"replay.questions[{n}]: keys must be {sorted(QUESTION_KEYS)}")
        options = tuple(text_list(q["options"], f"question {n} options"))
        correct = plain_text(q["correct"], f"question {n} correct")
        if correct not in options:
            raise BuildError(f"question {n}: the correct option is not an option")
        row = f" {MIDDLE_DOT} ".join(f"**{o}**" if o == correct else o for o in options)
        found(f'| {n} | "{q["text"]}" | {row} |', f"question {n}")
        arrivals = []
        for pair in cast("list[Any]", q["arrivals"]):
            if not (isinstance(pair, list) and len(pair) == 2 and isinstance(pair[1], int)):
                raise BuildError(f"question {n}: arrivals are [player, seconds] pairs")
            if pair[0] not in players or not 0 < pair[1] < seconds:
                raise BuildError(f"question {n}: bad arrival {pair}")
            arrivals.append((str(pair[0]), int(pair[1])))
        if [at for _, at in arrivals] != sorted(at for _, at in arrivals):
            raise BuildError(f"question {n}: arrivals must be listed in time order")
        questions.append(Question(str(q["text"]), options, correct, tuple(arrivals)))
    if not questions:
        raise BuildError("replay.questions: at least one question")
    answers_raw = mapping(data.get("answers"), "replay.answers")
    answers = {p: tuple(text_list(answers_raw.get(p), f"answers.{p}")) for p in players}
    for p, marks in answers.items():
        if len(marks) != len(questions) or not set(marks) <= {CORRECT, WRONG, NO_ANSWER}:
            raise BuildError(f"replay.answers.{p}: one mark per question")
        found(f"| {p} | " + " | ".join(marks) + " |", f"answers of {p}")
    boards = []
    for n, item in enumerate(cast("list[Any]", data.get("leaderboards") or []), start=1):
        rows = tuple((str(r[0]), str(r[1])) for r in cast("list[list[Any]]", item))
        if sorted(name for name, _ in rows) != sorted(players):
            raise BuildError(f"leaderboard {n}: every player once")
        found(f"| Q{n} | " + " | ".join(f"{a} {b}" for a, b in rows) + " |", f"leaderboard {n}")
        boards.append(rows)
    log_raw = mapping(data.get("log"), "replay.log")
    if set(log_raw) != LOG_KEYS:
        raise BuildError(f"replay.log: keys must be {sorted(LOG_KEYS)}")
    log = {k: plain_text(v, f"replay.log.{k}") for k, v in log_raw.items()}
    player_view = plain_text(data.get("player_view"), "replay.player_view")
    found(f"The player pane follows {player_view}", "player_view")
    choices = tuple(text_list(data.get("choices"), "replay.choices"))
    picked = ", ".join(f'Q{n} "{choice}"' for n, choice in enumerate(choices, start=1))
    found(f"choices: {picked}.", "choices")
    example = {
        "n": "1",
        "players": str(len(players)),
        "options": str(len(questions[0].options)),
        "seconds": str(seconds),
        "player": questions[0].arrivals[0][0] if questions[0].arrivals else "",
        "answer": questions[0].correct,
    }
    for k in log:
        found(f'"{label(log, k, **example)}"', f"log line {k}")
    replay = Replay(
        pin,
        seconds,
        players,
        player_view,
        choices,
        tuple(questions),
        answers,
        tuple(boards),
        log,
    )
    check_replay(replay)
    return replay


def points(value: str) -> int:
    return int(value.replace(",", ""))


def check_choices(replay: Replay) -> None:
    """The player on the phone answers every question; a right answer picks the correct
    option and a wrong one picks another option of the same question."""
    marks = replay.answers[replay.player_view]
    if len(replay.choices) != len(replay.questions):
        raise BuildError("replay.choices: one choice per question")
    for n, (question, choice, mark) in enumerate(
        zip(replay.questions, replay.choices, marks, strict=True), start=1
    ):
        if mark == NO_ANSWER:
            raise BuildError(f"replay.player_view: the player shown must answer question {n}")
        if choice not in question.options:
            raise BuildError(f"replay.choices: {choice!r} is not an option of question {n}")
        if (mark == CORRECT) != (choice == question.correct):
            raise BuildError(
                f"replay.choices: question {n} is marked {mark} but {choice!r} "
                + ("is not" if mark == CORRECT else "is")
                + " the correct option"
            )


def check_replay(replay: Replay) -> None:
    """The invented game must be consistent with itself."""
    if len(replay.boards) != len(replay.questions):
        raise BuildError("replay: one leaderboard per question")
    if replay.player_view not in replay.players:
        raise BuildError("replay.player_view: not a player")
    check_choices(replay)
    before = dict.fromkeys(replay.players, 0)
    # Across the whole game, one scoring rule: the same answer time earns the same points, a
    # slower right answer never earns more.
    rule: dict[int, int] = {}
    for n, (question, board) in enumerate(zip(replay.questions, replay.boards, strict=True)):
        answered = {p for p, mark in replay.answers.items() if mark[n] != NO_ANSWER}
        if {p for p, _ in question.arrivals} != answered:
            raise BuildError(f"question {n + 1}: arrivals must be exactly the players who answered")
        after = {p: points(v) for p, v in board}
        if [p for p, _ in board] != sorted(after, key=lambda p: -after[p]):
            raise BuildError(f"leaderboard {n + 1}: not sorted by points")
        for p, at in question.arrivals:
            gain = after[p] - before[p]
            if replay.answers[p][n] != CORRECT:
                continue
            if gain <= 0:
                raise BuildError(f"question {n + 1}: {p} answers right and scores nothing")
            if rule.setdefault(at, gain) != gain:
                raise BuildError(
                    f"question {n + 1}: {p} answers in {at} s for {gain} points, "
                    f"but {at} s earns {rule[at]} elsewhere"
                )
        for p in replay.players:
            if replay.answers[p][n] != CORRECT and after[p] != before[p]:
                raise BuildError(f"question {n + 1}: {p} scores without a right answer")
        before = after
    times = sorted(rule)
    for faster, slower in itertools.pairwise(times):
        if rule[slower] >= rule[faster]:
            raise BuildError(
                f"replay: an answer in {slower} s earns {rule[slower]}, "
                f"no less than one in {faster} s ({rule[faster]})"
            )


@dataclass(frozen=True)
class Moment:
    """What changes from one log line to the next."""

    t: int
    entry: str
    announce: str | None
    timer: int
    timer_end: int | None
    phase: str  # sent, timer, answer, time_up, reveal, board
    answered: tuple[str, ...]
    caption: str
    board: tuple[tuple[str, str], ...]


def outcome_of(kind: str, labels: dict[str, str], word: str) -> dict[str, str]:
    return {"cls": OUTCOME[kind], "glyph": GLYPH.get(kind, ""), "text": label(labels, word)}


def row_result(
    replay: Replay, labels: dict[str, str], n: int, player: str, m: Moment
) -> dict[str, str]:
    if m.phase in ("reveal", "board"):
        mark = replay.answers[player][n]
        if mark == CORRECT:
            return outcome_of("correct", labels, "correct")
        if mark == WRONG:
            return outcome_of("wrong", labels, "wrong")
        return outcome_of("none", labels, "no_answer")
    if player in m.answered:
        return {"cls": OUTCOME["answered"], "glyph": "", "text": label(labels, "answered")}
    if m.phase == "time_up":
        return outcome_of("none", labels, "no_answer")
    return outcome_of("pending", labels, "waiting")


def state(
    replay: Replay, labels: dict[str, str], n: int, m: Moment, log: list[str], key: int
) -> dict[str, Any]:
    """One state of the replay, as both renderers (template and demo.js) read it."""
    q = replay.questions[n]
    total, people = len(replay.questions), len(replay.players)
    count = label(labels, "answered_of", answered=len(m.answered), total=people)
    running = m.phase in ("sent", "timer", "answer")
    lead = label(labels, "waiting") if running else replay.log["time_up"]
    status = {
        "cls": OUTCOME["pending" if running else "none"],
        "glyph": GLYPH["pending"] if running else "",
        "text": f"{lead} {MIDDLE_DOT} {count}",
    }
    revealed = m.phase in ("reveal", "board")
    me = replay.player_view
    mine = replay.choices[n] if me in m.answered else None
    question_of = label(labels, "question_of", n=n + 1, total=total)
    if revealed and mine is not None:
        kind, word = ("correct", "correct") if mine == q.correct else ("wrong", "wrong")
        player_status = outcome_of(kind, labels, word)
    elif mine:
        player_status = {
            "cls": OUTCOME["pending"],
            "glyph": GLYPH["pending"],
            "text": label(labels, "sent_waiting"),
        }
    else:
        player_status = {"cls": OUTCOME["none"], "glyph": "", "text": question_of}
    return {
        "t": m.t,
        "q": n,
        "label": label(labels, "of_total", n=n + 1, total=total),
        "question": q.text,
        "timer": m.timer,
        "timerText": typeset(label(labels, "seconds", n=m.timer)),
        "timerEnd": m.timer_end,
        "status": status,
        "options": [
            {"text": o, "correct": revealed and o == q.correct, "mine": o == mine}
            for o in q.options
        ],
        "caption": m.caption,
        "rows": [
            {"rank": i + 1, "name": p, "points": v, "result": row_result(replay, labels, n, p, m)}
            for i, (p, v) in enumerate(m.board)
        ],
        "player": {"status": player_status, "points": dict(m.board)[me]},
        "log": len(log),
        "key": key,
        "say": m.entry,
        "announce": m.announce,
    }


def question_moments(
    replay: Replay, labels: dict[str, str], n: int, board: tuple[tuple[str, str], ...], summary: str
) -> list[Moment]:
    """The log lines of one question, with what the screens show at each."""
    q = replay.questions[n]
    start = n * (replay.seconds + 7)
    end = start + 1 + replay.seconds
    caption = label(labels, "board_start") if n == 0 else label(labels, "board_after", n=n)
    people = len(replay.players)
    sent = label(replay.log, "sent", n=n + 1, players=people, options=len(q.options))
    started = typeset(label(replay.log, "timer", seconds=replay.seconds))
    moments = [
        Moment(start, sent, None, replay.seconds, None, "sent", (), caption, board),
        Moment(start + 1, started, None, replay.seconds, end, "timer", (), caption, board),
    ]
    answered: tuple[str, ...] = ()
    for player, at in q.arrivals:
        answered = (*answered, player)
        line = label(replay.log, "answer", player=player)
        left = replay.seconds - at
        moments.append(
            Moment(start + 1 + at, line, None, left, end, "answer", answered, caption, board)
        )
    up = replay.log["time_up"]
    moments.append(Moment(end, up, None, 0, None, "time_up", answered, caption, board))
    reveal = label(replay.log, "reveal", answer=q.correct)
    moments.append(Moment(end + 1, reveal, reveal, 0, None, "reveal", answered, caption, board))
    final = summary if n == len(replay.questions) - 1 else None
    after = label(labels, "board_after", n=n + 1)
    shown = replay.log["board"]
    moments.append(
        Moment(end + 3, shown, final, 0, None, "board", answered, after, replay.boards[n])
    )
    return moments


def snapshots(replay: Replay, labels: dict[str, str], summary: str) -> list[dict[str, Any]]:
    """The replay as a list of states, one per log line. The page renders the last one
    without script; demo.js steps through all of them. One timeline, two renderers."""
    board: tuple[tuple[str, str], ...] = tuple((p, "0") for p in replay.players)
    log: list[str] = []
    key = -1
    out: list[dict[str, Any]] = []
    for n in range(len(replay.questions)):
        for m in question_moments(replay, labels, n, board, summary):
            log.append(m.entry)
            if m.phase == "reveal":
                key = len(log) - 1
            out.append(state(replay, labels, n, m, log, key))
        board = replay.boards[n]
    return out


def last_sentence(text: str, where: str) -> str:
    """The last sentence of a copy entry (the final result the live region announces)."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    if len(sentences) < 2:
        raise BuildError(f"{where}: expected a summary sentence and a result sentence")
    return sentences[-1]


# --------------------------------------------------------------------------- templates


def engine() -> Engine:
    if not settings.configured:
        settings.configure(USE_I18N=False, USE_TZ=True)
    return Engine(dirs=[str(TEMPLATES)], autoescape=True, string_if_invalid=INVALID)


# Attributes that can carry words: they must come from a variable. Hook values (data-*,
# value) may be identifiers: lower-case letters, digits and hyphens, no spaces.
TEXT_ATTRS = re.compile(
    r"\s(aria-label|aria-valuetext|aria-description|alt|title|placeholder|content|value|"
    r'data-[a-z-]+)="([^"]*)"'
)
IDENTIFIER = re.compile(r"[a-z0-9-]*")
# The two meta tags whose content is a browser keyword list, not text.
KEYWORD_META = re.compile(r'<meta name="(?:viewport|color-scheme)" content="[^"]*">')


def lint_template(path: Path) -> None:
    """Templates and parts carry no words of their own: every text node and every text
    attribute comes from a variable, so no sentence can bypass copy.yaml."""
    where = path.name if not path.is_relative_to(TEMPLATES) else path.relative_to(TEMPLATES)
    source = path.read_text(encoding="utf-8")
    without_comments = re.sub(
        r"\{#.*?#\}|\{%\s*comment\s*%\}.*?\{%\s*endcomment\s*%\}|<!--.*?-->",
        "",
        source,
        flags=re.S,
    )
    for name, value in TEXT_ATTRS.findall(KEYWORD_META.sub("", without_comments)):
        literal = re.sub(r"\{\{.*?\}\}|\{%.*?%\}", "", value).strip()
        if not literal:
            continue
        hook = name.startswith("data-") or name == "value"
        if not (hook and IDENTIFIER.fullmatch(literal)):
            raise BuildError(f"{where}: literal text in {name}: {value!r}")
    stripped = re.sub(r"\{%.*?%\}|\{\{.*?\}\}|<[^>]*>|&[a-z]+;", " ", without_comments, flags=re.S)
    words = re.findall(r"[A-Za-z]{2,}", stripped)
    if words:
        raise BuildError(f"{where}: literal text in a template: {words[:5]}")


FETCHED = re.compile(r'<(?:script|img|source|iframe)[^>]+src="https?:|<link[^>]+href="https?:')


def check_output(
    html: str,
    name: str,
    copy: Copy,
    group: str,
    drafts: bool,
    script_data: str,
    *,
    extra_groups: tuple[str, ...] = (),
) -> None:
    """Refuse unsafe or unbacked output. ``extra_groups`` names further copy groups this page
    must render in full (the round-2 group of a round-2 direction)."""
    if INVALID in html:
        raise BuildError(
            f"{name}: a template variable does not exist (a typo, or an entry hidden because "
            "a fact it cites is not approved: wrap it in {% if %})"
        )
    if re.search(r"\sstyle\s*=", html):
        raise BuildError(f"{name}: inline style attribute")
    if re.search(r"<script(?![^>]*\ssrc=)", html):
        raise BuildError(f"{name}: inline script")
    if FETCHED.search(html):
        raise BuildError(f"{name}: a resource from another origin")
    if 'href="#"' in html:
        raise BuildError(f'{name}: a link to "#" (use an undecided placeholder target)')
    if not drafts and re.search("nutriapp", html, re.IGNORECASE):
        raise BuildError(f"{name}: nutriapp appears without --drafts")
    if "{{" in html or "{%" in html or "{#" in html:
        raise BuildError(f"{name}: unrendered template syntax")
    # An entry counts as rendered when the page or the replay data it loads carries it.
    groups = ["shared", group, *extra_groups]
    for needed in [entry for name in groups for entry in copy.required.get(name, [])]:
        in_script = json.dumps(needed, ensure_ascii=False)[1:-1] in script_data
        if needed not in html and not in_script:
            raise BuildError(f"{name}: copy entry not rendered: {needed[:60]!r}")


def tidy(html: str) -> str:
    lines = [line.rstrip() for line in html.replace("\r\n", "\n").split("\n")]
    out: list[str] = []
    for line in lines:
        if line or (out and out[-1]):
            out.append(line)
    return "\n".join(out).strip() + "\n"


def generated_note(template: str) -> str:
    return (
        f"<!-- Generated by build.py from {template}, parts/, copy.yaml and content/facts.yaml. "
        "Do not edit: change those files and run "
        "uv run python docs/prototypes/visual-identity/build.py -->"
    )


# --------------------------------------------------------------------------- assets


def css_value(value: str) -> str:
    """A colour value in a comparable form: oklch() numbers as floats, percentages as 0-1."""
    value = value.strip()
    match = re.fullmatch(r"oklch\(([^)]*)\)", value)
    if not match:
        return " ".join(value.split())
    numbers = []
    for token in re.split(r"[\s/]+", match.group(1).strip()):
        number = float(token[:-1]) / 100 if token.endswith("%") else float(token)
        numbers.append(f"{number:.4f}")
    return "oklch(" + " ".join(numbers) + ")"


def color_tokens(block: str) -> dict[str, str]:
    return {k: css_value(v) for k, v in re.findall(r"(--color-[a-z-]+):\s*([^;}]+)", block)}


def css_block(css: str, start: str) -> str:
    at = css.find(start)
    if at < 0:
        raise BuildError(f"CSS block {start!r} not found")
    depth = 0
    for i in range(css.index("{", at), len(css)):
        depth += {"{": 1, "}": -1}.get(css[i], 0)
        if depth == 0:
            return css[at:i]
    raise BuildError(f"CSS block {start!r} is not closed")


def check_tokens(source: str, built: str) -> None:
    """Every colour token of input.css, light and dark, must be in site.css with its value:
    a content check, so a fresh clone or a touched file never looks stale by its date."""
    pairs = [
        (css_block(source, "@theme static"), css_block(built, "@layer theme")),
        (
            css_block(source, "@media (prefers-color-scheme: dark)"),
            css_block(built, "@media (prefers-color-scheme:dark)"),
        ),
    ]
    for wanted_block, built_block in pairs:
        wanted, found = color_tokens(wanted_block), color_tokens(built_block)
        for name, value in wanted.items():
            if found.get(name) != value:
                raise BuildError(
                    f"static/dist/site.css does not match input.css ({name}): "
                    "run `npm run build:css`"
                )


def site_css() -> str:
    """The built site CSS, with font URLs pointing at static/fonts/ from this folder."""
    if not SITE_CSS.exists():
        raise BuildError("static/dist/site.css is missing: run `npm run build:css` first")
    css = SITE_CSS.read_text(encoding="utf-8")
    check_tokens(INPUT_CSS.read_text(encoding="utf-8"), css)
    css, count = re.subn(r"url\((['\"]?)\.\./fonts/", r"url(\1../../../../static/fonts/", css)
    if count != 4:
        raise BuildError(f"site.css: expected 4 font URLs, found {count}")
    note = "/* Generated by build.py: a copy of static/dist/site.css (font URLs rewritten). */\n"
    return note + css.strip() + "\n"


def theme_css(css: str) -> str:
    """Prototype toolbar only: force a theme with the token values of the built CSS."""
    light_block = re.search(r"@layer theme\{:root,:host\{(.*?)\}\}", css, re.S)
    dark_block = re.search(r"@media \(prefers-color-scheme:\s?dark\)\{:root\{(.*?)\}\}", css, re.S)
    if not light_block or not dark_block:
        raise BuildError("site.css: theme blocks not found")
    light = dict(re.findall(r"(--color-[a-z-]+):([^;]+)", light_block.group(1)))
    dark = re.findall(r"(--color-[a-z-]+):([^;]+)", dark_block.group(1))
    light_rules = ";".join(f"{k}:{light[k]}" for k, _ in dark)
    dark_rules = ";".join(f"{k}:{v}" for k, v in dark)
    return (
        "/* Generated by build.py for the prototype toolbar: the token values of\n"
        "   static/dist/site.css, so a theme can be forced. Not part of any page. */\n"
        f':root[data-theme="light"]{{color-scheme:light;{light_rules}}}\n'
        f':root[data-theme="dark"]{{color-scheme:dark;{dark_rules}}}\n'
    )


# --------------------------------------------------------------------------- build


def nest(flat: dict[str, dict[str, Any]], extra: dict[str, dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {g: dict(v) for g, v in flat.items()}
    for group, values in extra.items():
        result.setdefault(group, {}).update(values)
    return result


def figure_parts(copy: Copy) -> list[dict[str, Any]]:
    keys = [
        "callout_host",
        "callout_players",
        "callout_websockets",
        "callout_server",
        "callout_database",
    ]
    parts = []
    for n, key in enumerate(keys, start=1):
        name, _, desc = required_entry(copy, "case", key).partition(" " + chr(0x2014) + " ")
        parts.append({"n": n, "name": name, "desc": desc, "html": copy.html["case"][key]})
    return parts


def replay_script(states: list[dict[str, Any]], labels: dict[str, str], copy: Copy) -> str:
    data = {
        "snapshots": states,
        "labels": {
            **{k: typeset(v) for k, v in labels.items()},
            # The timer's number and unit stay together while it counts down.
            "seconds": labels["seconds"].replace(" ", NBSP),
            "glyph_correct": GLYPH["correct"],
            "pause": required_entry(copy, "shared", "pause"),
            "play": required_entry(copy, "shared", "play"),
        },
    }
    return (
        "// Generated by build.py from copy.yaml (replay, interface). Do not edit.\n"
        "// Synthetic: the players, questions and points are invented (docs/copy/home.md).\n"
        "window.QL_REPLAY = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    )


def render_all(args: argparse.Namespace) -> dict[Path, str]:
    raw = mapping(yaml.safe_load(COPY_FILE.read_text(encoding="utf-8")), "copy.yaml")
    unknown = sorted(set(raw) - COPY_KEYS)
    if unknown:
        raise BuildError(f"copy.yaml: unknown keys {unknown}")
    book = load_factbook(FACTS_FILE)
    facts = index_facts(book)
    interface = load_interface(raw.get("interface"))
    for group in ("page", "replay", "toolbar"):
        mapping(interface.get(group), f"copy.yaml interface.{group}")
    page_labels = cast("dict[str, str]", interface["page"])
    day: dt.date = args.date
    hours, expected = us_hours(book.profile.availability, book.profile.timezone, day)
    env = Env(
        facts=facts,
        sources=load_sources(raw.get("sources")),
        drafts=args.drafts,
        year=day.year,
        us_hours=hours,
        draft_label=label(page_labels, "draft"),
        placeholder_label=label(page_labels, "placeholder"),
        page_links={"home": "index.html", "work-quizlive": "work-quizlive.html"},
    )
    copy = load_copy(raw.get("entries"), env)
    line = required_entry(copy, "home", "availability").replace(NBSP, " ")
    check_availability_line(line, expected)
    if "home" not in env.sources:
        raise BuildError("copy.yaml sources: 'home' (docs/copy/home.md) is required")
    replay = load_replay(raw.get("replay"), env.sources["home"])
    labels = cast("dict[str, str]", interface["replay"])
    summary = last_sentence(required_entry(copy, "shared", "panel_summary"), "panel_summary")
    finished = f"{label(labels, 'finished')} {summary}"
    states = snapshots(replay, labels, finished)
    targets = resolve_targets(env)
    pin_key, _, pin_value = replay.pin.partition(" ")

    out_root = OUT / "drafts" if args.drafts else OUT
    root = "../../" if args.drafts else "../"
    for template in sorted([*TEMPLATES.glob("parts/*.html"), *TEMPLATES.glob("*/template-*.html")]):
        lint_template(template)

    css = site_css()
    replay_js = replay_script(states, labels, copy)
    files: dict[Path, str] = {
        OUT / "assets" / "site.css": css,
        OUT / "assets" / "theme.css": theme_css(css),
        OUT / "assets" / "replay-data.js": replay_js,
    }
    eng = engine()
    final = states[-1]
    log_entries = [
        {"seq": i + 1, "text": s["say"], "key": i == final["key"]} for i, s in enumerate(states)
    ]
    toolbar = cast("dict[str, str]", interface["toolbar"])
    for direction in DIRECTIONS:
        for page, filename in PAGES.items():
            group = PAGE_GROUP[page]
            context = {
                "c": nest(copy.html, copy.lists),
                "ui": interface,
                "dir": direction,
                "page": page,
                "root": root,
                "static": root + "../../../static/",
                "links": {"home": "index.html", "work": "work-quizlive.html"},
                "targets": targets,
                # <title> and the meta description take plain text, never markup.
                "meta": {
                    "title": required_entry(copy, group, "title"),
                    "description": required_entry(copy, group, "description"),
                },
                "hours_note": label(toolbar, "hours", date=day.isoformat()),
                "replay": {
                    "pin_key": pin_key,
                    "pin_value": pin_value,
                    "final": final,
                },
                "log": log_entries,
                "figure": figure_parts(copy) if page == "work-quizlive" else [],
                "drafts": args.drafts,
                "build_date": day.isoformat(),
                "directions": [
                    {
                        "slug": d.slug,
                        "label": label(toolbar, d.toolbar_key),
                        "href": f"../{d.slug}/{filename}",
                        "current": d is direction,
                    }
                    for d in DIRECTIONS
                ],
            }
            template_name = f"{direction.slug}/template-{page}.html"
            html = str(eng.get_template(template_name).render(Context(context)))
            html = html.replace(
                "<!doctype html>", "<!doctype html>\n" + generated_note(template_name), 1
            )
            html = tidy(html)
            check_output(
                html,
                f"{direction.slug}/{filename}",
                copy,
                group,
                args.drafts,
                replay_js,
                extra_groups=extra_groups(direction, page),
            )
            files[out_root / direction.slug / filename] = html
    info = out_root / "build-info.json" if args.drafts else BUILD_INFO
    files[info] = json.dumps({"date": day.isoformat(), "drafts": args.drafts}, indent=2) + "\n"
    return files


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--drafts", action="store_true", help="also render draft facts (drafts/)")
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    parser.add_argument("--date", type=dt.date.fromisoformat, help="date for the US hours")
    return parser.parse_args(argv)


def build_date(args: argparse.Namespace) -> dt.date:
    """--date, else (for --check) the date of the committed build, else today in Brasilia."""
    if args.date is not None:
        return cast("dt.date", args.date)
    if args.check and BUILD_INFO.exists():
        info = mapping(json.loads(BUILD_INFO.read_text(encoding="utf-8")), "build-info.json")
        try:
            return dt.date.fromisoformat(str(info["date"]))
        except KeyError, ValueError:
            raise BuildError("build-info.json: no valid 'date'") from None
    return dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date()


def display(path: Path) -> str:
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        args.date = build_date(args)
        files = render_all(args)
        stale = [
            p
            for p, text in files.items()
            if not p.exists() or p.read_text(encoding="utf-8") != text
        ]
        if args.check:
            for path in stale:
                print(f"stale: {display(path)}", file=sys.stderr)
            return 1 if stale else 0
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    except (BuildError, FactsError, yaml.YAMLError, OSError, json.JSONDecodeError) as exc:
        print(f"build.py: {exc}", file=sys.stderr)
        return 1
    print(f"build.py: {len(files)} files, {len(stale)} changed, US hours for {args.date}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
