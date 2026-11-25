"""Loads and validates ``content/facts.yaml`` — the single source of truth (ADR-0002).

Every claim the site makes about Antony comes from this file. The loader
refuses a file that breaks the veracity rules instead of rendering it, so a
claim without evidence can never reach a page.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, cast

import yaml
from django.conf import settings

Status = Literal["draft", "approved"]
EvidenceType = Literal["self", "link", "repo", "document", "measurement"]

STATUSES: frozenset[str] = frozenset({"draft", "approved"})
EVIDENCE_TYPES: frozenset[str] = frozenset({"self", "link", "repo", "document", "measurement"})
# A claim that sounds like a measured result needs verifiable evidence.
RESULT_PATTERN = re.compile(r"\d+(\.\d+)?\s*%|\b\d+(\.\d+)?x\b|[$€£]\s?\d", re.IGNORECASE)
VERIFIABLE_EVIDENCE: frozenset[str] = frozenset({"measurement", "link", "document"})
# Sections the site knows how to place; a typo would otherwise hide a fact silently.
SECTIONS: frozenset[str] = frozenset({"career", "education", "projects", "skills"})
# The only keys the loader reads. Any other key is refused: a field the site
# never renders (a stray ``notes:``, a typo such as ``stauts:``) would otherwise
# sit unnoticed in a file that lives in a public repository.
DOCUMENT_KEYS: frozenset[str] = frozenset({"schema_version", "profile", "facts", "projects"})
PROFILE_KEYS: frozenset[str] = frozenset(
    {"name", "headline", "location", "timezone", "availability", "status"}
)
FACT_KEYS: frozenset[str] = frozenset(
    {"id", "section", "claim", "evidence", "public", "status", "period"}
)
EVIDENCE_KEYS: frozenset[str] = frozenset({"type", "ref"})
PERIOD_KEYS: frozenset[str] = frozenset({"from", "to"})
# "now" ends a period that has not ended; any other end is a year.
NOW = "now"
YEARS = range(1990, 2101)
PROJECT_KEYS: frozenset[str] = frozenset({"slug", "name", "status", "stack", "facts"})


class FactsError(ValueError):
    """Raised when facts.yaml breaks a veracity or schema rule."""


@dataclass(frozen=True)
class Evidence:
    type: EvidenceType
    ref: str


@dataclass(frozen=True)
class Period:
    """The years a fact covers, for the timeline (ADR-0002 addendum). ``end`` None is "now"."""

    start: int
    end: int | None


@dataclass(frozen=True)
class Fact:
    id: str
    section: str
    claim: str
    evidence: Evidence
    public: bool
    status: Status
    period: Period | None = None

    @property
    def is_draft(self) -> bool:
        return self.status == "draft"


@dataclass(frozen=True)
class Profile:
    name: str
    headline: str
    location: str
    timezone: str
    availability: str
    status: Status

    @property
    def is_draft(self) -> bool:
        return self.status == "draft"


PROJECT_STATUS_LABELS: dict[str, str] = {
    "live": "Live",
    "private-beta": "Private beta",
    "in-development": "In development",
    "case-study": "Case study",
}


@dataclass(frozen=True)
class Project:
    slug: str
    name: str
    status: str
    stack: tuple[str, ...]
    facts: tuple[Fact, ...]

    @property
    def status_label(self) -> str:
        return PROJECT_STATUS_LABELS[self.status]


@dataclass(frozen=True)
class FactBook:
    profile: Profile
    facts: tuple[Fact, ...]
    projects: tuple[Project, ...] = field(default_factory=tuple)

    def visible_facts(self, *, show_drafts: bool) -> tuple[Fact, ...]:
        """Facts that may be rendered: public, and approved unless drafts are shown."""
        return tuple(f for f in self.facts if _is_visible(f, show_drafts))

    def section(self, name: str, *, show_drafts: bool) -> tuple[Fact, ...]:
        return tuple(f for f in self.visible_facts(show_drafts=show_drafts) if f.section == name)

    def visible_projects(self, *, show_drafts: bool) -> tuple[Project, ...]:
        """Projects with at least one visible fact, keeping only those facts."""
        result = []
        for project in self.projects:
            facts = tuple(f for f in project.facts if _is_visible(f, show_drafts))
            if facts:
                result.append(
                    Project(project.slug, project.name, project.status, project.stack, facts)
                )
        return tuple(result)


def _is_visible(fact: Fact, show_drafts: bool) -> bool:
    return fact.public and (show_drafts or fact.status == "approved")


def _require(data: dict[str, Any], key: str, where: str) -> Any:
    if key not in data or data[key] in (None, ""):
        raise FactsError(f"{where}: missing required field '{key}'")
    return data[key]


def _text(data: dict[str, Any], key: str, where: str) -> str:
    """A required field that must be plain text.

    ``str()`` would turn a nested mapping or list into text and accept it, so a
    value such as ``ref: {url: ..., notes: ...}`` could carry content that no
    page renders.
    """
    value = _require(data, key, where)
    if not isinstance(value, str):
        raise FactsError(f"{where}: '{key}' must be text, got {type(value).__name__}")
    return value


def _reject_unknown_keys(data: dict[str, Any], allowed: frozenset[str], where: str) -> None:
    """Refuse keys outside the allowlist; the message names keys, never values."""
    unknown = sorted(str(key) for key in data if key not in allowed)
    if unknown:
        raise FactsError(f"{where}: unknown fields {unknown}; allowed: {sorted(allowed)}")


def _parse_status(value: Any, where: str) -> Status:
    if not isinstance(value, str):
        raise FactsError(
            f"{where}: status must be one of {sorted(STATUSES)}, got {type(value).__name__}"
        )
    if value not in STATUSES:
        raise FactsError(f"{where}: status must be one of {sorted(STATUSES)}, got {value!r}")
    return cast("Status", value)


def _mapping(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise FactsError(f"{where}: expected a mapping, got {type(value).__name__}")
    return value


def _sequence(value: Any, where: str) -> list[Any]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise FactsError(f"{where}: expected a list, got {type(value).__name__}")
    return value


def _texts(value: Any, where: str) -> list[str]:
    """A list whose items must all be plain text (see ``_text``)."""
    items = _sequence(value, where)
    for item in items:
        if not isinstance(item, str):
            raise FactsError(f"{where}: every item must be text, got {type(item).__name__}")
    return items


def _year(value: Any, where: str) -> int:
    # `true` is an int in Python, so the type is checked exactly.
    if type(value) is not int or value not in YEARS:
        raise FactsError(f"{where}: a year from {YEARS.start} to {YEARS.stop - 1}")
    return value


def _parse_period(raw: Any, claim: str, where: str) -> Period | None:
    """The fact's years. Each year must be written in the claim, and a running period's claim
    must say "since <year>", so a bar on the timeline never disagrees with its sentence."""
    if raw is None:
        return None
    raw = _mapping(raw, f"{where} period")
    _reject_unknown_keys(raw, PERIOD_KEYS, f"{where} period")
    start = _year(raw.get("from"), f"{where} period 'from'")
    end_raw = raw.get("to")
    end = None if end_raw == NOW else _year(end_raw, f"{where} period 'to' (or 'now')")
    if end is not None and end < start:
        raise FactsError(f"{where}: period ends before it starts")
    for year in (start, end):
        # A whole year, never digits inside a longer number.
        if year is not None and not re.search(rf"(?<!\d){year}(?!\d)", claim):
            raise FactsError(f"{where}: period year {year} is not in the claim")
    if end is None and not re.search(rf"\bsince {start}(?!\d)", claim, re.IGNORECASE):
        raise FactsError(f"{where}: a period to 'now' needs a claim that says 'since {start}'")
    return Period(start=start, end=end)


def _parse_fact(raw: Any) -> Fact:
    raw = _mapping(raw, "fact")
    fact_id = _text(raw, "id", "fact")
    where = f"fact '{fact_id}'"
    _reject_unknown_keys(raw, FACT_KEYS, where)
    claim = " ".join(_text(raw, "claim", where).split())
    evidence_raw = _require(raw, "evidence", where)
    if not isinstance(evidence_raw, dict):
        raise FactsError(f"{where}: evidence must be a mapping with 'type' and 'ref'")
    _reject_unknown_keys(evidence_raw, EVIDENCE_KEYS, f"{where} evidence")
    evidence_type = _text(evidence_raw, "type", f"{where} evidence")
    if evidence_type not in EVIDENCE_TYPES:
        raise FactsError(f"{where}: evidence type must be one of {sorted(EVIDENCE_TYPES)}")
    evidence = Evidence(
        type=cast("EvidenceType", evidence_type),  # safe: checked against EVIDENCE_TYPES
        ref=_text(evidence_raw, "ref", f"{where} evidence"),
    )
    if RESULT_PATTERN.search(claim) and evidence.type not in VERIFIABLE_EVIDENCE:
        raise FactsError(
            f"{where}: the claim states a result with a number, so its evidence must be "
            f"one of {sorted(VERIFIABLE_EVIDENCE)}, not '{evidence.type}'"
        )
    public = _require(raw, "public", where)
    if not isinstance(public, bool):
        raise FactsError(f"{where}: 'public' must be true or false")
    section = _text(raw, "section", where)
    if section not in SECTIONS:
        raise FactsError(f"{where}: section must be one of {sorted(SECTIONS)}, got {section!r}")
    return Fact(
        id=fact_id,
        section=section,
        claim=claim,
        evidence=evidence,
        public=public,
        status=_parse_status(raw.get("status"), where),
        period=_parse_period(raw.get("period"), claim, where),
    )


def _parse_profile(raw: Any) -> Profile:
    where = "profile"
    raw = _mapping(raw, where)
    _reject_unknown_keys(raw, PROFILE_KEYS, where)
    return Profile(
        name=_text(raw, "name", where),
        headline=" ".join(_text(raw, "headline", where).split()),
        location=_text(raw, "location", where),
        timezone=_text(raw, "timezone", where),
        availability=" ".join(_text(raw, "availability", where).split()),
        status=_parse_status(raw.get("status"), where),
    )


def _parse_projects(raw_projects: list[Any], by_id: dict[str, Fact]) -> tuple[Project, ...]:
    projects = []
    slugs: set[str] = set()
    for item in raw_projects:
        raw = _mapping(item, "project")
        slug = _text(raw, "slug", "project")
        where = f"project '{slug}'"
        _reject_unknown_keys(raw, PROJECT_KEYS, where)
        if slug in slugs:
            raise FactsError(f"{where}: duplicate slug")
        slugs.add(slug)
        status = _text(raw, "status", where)
        if status not in PROJECT_STATUS_LABELS:
            raise FactsError(f"{where}: status must be one of {sorted(PROJECT_STATUS_LABELS)}")
        fact_ids = _texts(_require(raw, "facts", where), f"{where} facts")
        missing = [fid for fid in fact_ids if fid not in by_id]
        if missing:
            raise FactsError(f"{where}: references unknown facts {missing}")
        projects.append(
            Project(
                slug=slug,
                name=_text(raw, "name", where),
                status=status,
                stack=tuple(_texts(raw.get("stack"), f"{where} stack")),
                facts=tuple(by_id[fid] for fid in fact_ids),
            )
        )
    return tuple(projects)


def parse_factbook(data: Any) -> FactBook:
    """Build a validated ``FactBook`` from the parsed YAML document."""
    if not isinstance(data, dict):
        raise FactsError("facts file must be a mapping")
    _reject_unknown_keys(data, DOCUMENT_KEYS, "file")
    version = data.get("schema_version")
    if type(version) is not int or version != 1:  # `true == 1` in Python
        raise FactsError("unsupported schema_version (expected 1)")
    facts = tuple(_parse_fact(raw) for raw in _sequence(data.get("facts"), "facts"))
    by_id: dict[str, Fact] = {}
    for fact in facts:
        if fact.id in by_id:
            raise FactsError(f"fact '{fact.id}': duplicate id")
        by_id[fact.id] = fact
    return FactBook(
        profile=_parse_profile(_require(data, "profile", "file")),
        facts=facts,
        projects=_parse_projects(_sequence(data.get("projects"), "projects"), by_id),
    )


@lru_cache(maxsize=4)
def _load_cached(path: str, mtime_ns: int) -> FactBook:
    with open(path, encoding="utf-8") as handle:
        try:
            data = yaml.safe_load(handle)
        except yaml.YAMLError as exc:
            raise FactsError(f"invalid YAML: {exc}") from exc
    return parse_factbook(data)


def load_factbook(path: Path | None = None) -> FactBook:
    """Load facts.yaml, re-reading it only when the file changes."""
    target = Path(path or settings.FACTS_FILE)
    return _load_cached(str(target), target.stat().st_mtime_ns)
