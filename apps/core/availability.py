"""Reads the numbers out of ``profile.availability`` (content/facts.yaml).

Pages never retype the weekly hours or the UTC offset: they take them from the approved fact,
so a change to the fact changes every page, and a fact that changes shape stops the build
instead of leaving an old number on a page (ADR-0009). The prototypes' ``build.py`` uses the
same parser.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from zoneinfo import ZoneInfo

EN_DASH = chr(0x2013)
_CLOCK = r"\d{2}:\d{2}"
AVAILABILITY_PATTERN = re.compile(
    r"Available for remote contract work Monday to Friday, "
    rf"(?P<weekday>{_CLOCK}{EN_DASH}{_CLOCK}), and Saturdays, "
    rf"(?P<saturday>{_CLOCK}{EN_DASH}{_CLOCK}), "
    r"Brasília time \(UTC(?P<offset>[+-]\d{1,2})\), "
    r"up to (?P<hours>\d{1,2}) hours a week\."
)


class AvailabilityError(ValueError):
    """``profile.availability`` no longer matches the shape the pages read."""


@dataclass(frozen=True)
class Availability:
    weekday_hours: str
    saturday_hours: str
    utc_offset: str
    weekly_hours: int


def parse_availability(text: str, timezone: str, day: dt.date) -> Availability:
    """The parts of the availability fact, checked against the time zone on ``day``."""
    match = AVAILABILITY_PATTERN.fullmatch(text)
    if match is None:
        raise AvailabilityError(
            "profile.availability changed shape; update AVAILABILITY_PATTERN in "
            f"apps/core/availability.py and the pages that read it: {text!r}"
        )
    offset = int(match["offset"])
    noon = dt.datetime.combine(day, dt.time(12), ZoneInfo(timezone))
    if noon.utcoffset() != dt.timedelta(hours=offset):
        raise AvailabilityError(
            f"{timezone} is not UTC{match['offset']} on {day.isoformat()}; "
            "profile.availability is out of date"
        )
    return Availability(
        weekday_hours=match["weekday"],
        saturday_hours=match["saturday"],
        utc_offset=f"UTC{match['offset']}",
        weekly_hours=int(match["hours"]),
    )
