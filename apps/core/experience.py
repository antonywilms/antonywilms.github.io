"""The two-lane experience timeline (ADR-0010): bars placed from the facts' own years.

A bar is a grid item on a 16-column track, one column a year from 2011 to 2026, placed with the
``col-start-*`` and ``col-end-*`` classes (input.css generates all of them; never ``style=""``).
Its years come from the ``period`` of the facts its label cites (ADR-0002 addendum), and the
loader has already checked each year is written in the fact's claim.

Years are whole: a range is drawn from the start of its first year to the start of its last, so
two jobs that meet in 2012 meet at the 2012 line and never overlap. A single year fills its year,
and "now" runs to the end of the track.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import pairwise

from .facts import FactBook, Period
from .page_copy import Entry, Rendered

FIRST_YEAR, LAST_YEAR = 2011, 2026
COLUMNS = LAST_YEAR - FIRST_YEAR + 1
TICK_STEP = 3
EN_DASH = chr(0x2013)


@dataclass(frozen=True)
class SegmentSpec:
    key: str  # the label's copy key, which cites the facts that date the bar
    tone: str  # the CSS modifier: tl-seg-<tone>
    spoken: str | None = None  # a fuller label's copy key, read out instead of the short one
    always: bool = False  # the label shows at every width (the bar is wide enough on a phone)


@dataclass(frozen=True)
class LaneSpec:
    name: str
    note: str
    segments: tuple[SegmentSpec, ...]
    band: bool = False  # a thin band behind the bars, dated by the note's cited facts


LANES: tuple[LaneSpec, ...] = (
    LaneSpec(
        "lane_product",
        "lane_product_note",
        (
            SegmentSpec("tl_x1", "x1"),
            SegmentSpec("tl_volvo", "volvo"),
            SegmentSpec("tl_bme", "bme", spoken="tl_bme_spoken"),
            SegmentSpec("tl_electrolux", "electrolux", always=True),
        ),
    ),
    LaneSpec(
        "lane_software",
        "lane_software_note",
        (
            SegmentSpec("tl_cs50", "cs50"),
            SegmentSpec("tl_quiz", "quiz"),
            SegmentSpec("tl_tools", "tools"),
        ),
        band=True,
    ),
)


@dataclass(frozen=True)
class Span:
    start: int  # grid line, 1-based
    end: int  # grid line, exclusive
    years: str  # "2012-2014", "2022", "2016-now", with an en dash


@dataclass(frozen=True)
class Segment:
    label: Rendered
    spoken: Rendered | None
    always: bool
    tone: str
    span: Span


@dataclass(frozen=True)
class Lane:
    name: Rendered
    note: Rendered | None
    band: Span | None
    segments: tuple[Segment, ...]


@dataclass(frozen=True)
class Timeline:
    lanes: tuple[Lane, ...]
    ticks: tuple[tuple[int, int], ...]  # (year, grid column)


class TimelineError(ValueError):
    """A bar the timeline cannot draw: no dated fact, outside the track, or overlapping."""


def span(periods: list[Period], now: str) -> Span:
    """The bar for these periods together: from the earliest start to the latest end."""
    start = min(p.start for p in periods)
    ends = [p.end for p in periods]
    last = None if None in ends else max(e for e in ends if e is not None)
    # Each period ends at its last year's line, but a single year fills its own year.
    end_year = max(LAST_YEAR + 1 if p.end is None else max(p.end, p.start + 1) for p in periods)
    first_line, end_line = start - FIRST_YEAR + 1, end_year - FIRST_YEAR + 1
    if not 1 <= first_line < end_line <= COLUMNS + 1:
        raise TimelineError(f"{start}-{last} is outside {FIRST_YEAR}-{LAST_YEAR}")
    if last is None:
        years = f"{start}{EN_DASH}{now}"
    elif last == start:
        years = str(start)
    else:
        years = f"{start}{EN_DASH}{last}"
    return Span(first_line, end_line, years)


def _periods(entry: Entry, book: FactBook) -> list[Period]:
    dated = {f.id: f.period for f in book.facts if f.period is not None}
    return [dated[ref] for ref in entry.facts if ref in dated]


def timeline(
    c: Mapping[str, Rendered], entries: Mapping[str, Entry], book: FactBook
) -> Timeline | None:
    """The lanes whose name and at least one bar may be shown; None when no lane may.

    Without the word for "now" a running period could not be read out, so there is no timeline.
    """
    if "tl_now" not in c:
        return None
    now = str(c["tl_now"])
    lanes: list[Lane] = []
    for spec in LANES:
        if spec.name not in c:
            continue
        segments: list[Segment] = []
        for seg in spec.segments:
            if seg.key not in c:
                continue  # a draft fact: the bar waits for it
            periods = _periods(entries[seg.key], book)
            if not periods:
                raise TimelineError(f"{seg.key} cites no fact with a period")
            spoken = c.get(seg.spoken) if seg.spoken else None
            segments.append(Segment(c[seg.key], spoken, seg.always, seg.tone, span(periods, now)))
        segments.sort(key=lambda s: s.span.start)
        for before, after in pairwise(segments):
            if after.span.start < before.span.end:
                raise TimelineError(f"{spec.name}: {after.span.years} overlaps {before.span.years}")
        if not segments:
            continue
        note = c.get(spec.note)
        band_periods = _periods(entries[spec.note], book) if spec.band and note is not None else []
        band = span(band_periods, now) if band_periods else None
        lanes.append(Lane(c[spec.name], note, band, tuple(segments)))
    if not lanes:
        return None
    ticks = tuple(
        (year, year - FIRST_YEAR + 1) for year in range(FIRST_YEAR, LAST_YEAR + 1, TICK_STEP)
    )
    return Timeline(tuple(lanes), ticks)
