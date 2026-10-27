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
from typing import Any, Literal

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
SECTIONS: frozenset[str] = frozenset({"career", "education", "projects", "skills", "internal"})


class FactsError(ValueError):
    """Raised when facts.yaml breaks a veracity or schema rule."""


@dataclass(frozen=True)
class Evidence:
    type: EvidenceType
    ref: str


@dataclass(frozen=True)
class Fact:
    id: str
    section: str
    claim: str
    evidence: Evidence
    public: bool
    status: Status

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


def _parse_status(value: Any, where: str) -> Status:
    if value not in STATUSES:
        raise FactsError(f"{where}: status must be one of {sorted(STATUSES)}, got {value!r}")
    return value  # type: ignore[no-any-return]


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


def _parse_fact(raw: Any) -> Fact:
    raw = _mapping(raw, "fact")
    fact_id = _require(raw, "id", "fact")
    where = f"fact '{fact_id}'"
    claim = " ".join(str(_require(raw, "claim", where)).split())
    evidence_raw = _require(raw, "evidence", where)
    if not isinstance(evidence_raw, dict):
        raise FactsError(f"{where}: evidence must be a mapping with 'type' and 'ref'")
    evidence_type = _require(evidence_raw, "type", f"{where} evidence")
    if evidence_type not in EVIDENCE_TYPES:
        raise FactsError(f"{where}: evidence type must be one of {sorted(EVIDENCE_TYPES)}")
    evidence = Evidence(type=evidence_type, ref=str(_require(evidence_raw, "ref", where)))
    if RESULT_PATTERN.search(claim) and evidence.type not in VERIFIABLE_EVIDENCE:
        raise FactsError(
            f"{where}: the claim states a result with a number, so its evidence must be "
            f"one of {sorted(VERIFIABLE_EVIDENCE)}, not '{evidence.type}'"
        )
    public = _require(raw, "public", where)
    if not isinstance(public, bool):
        raise FactsError(f"{where}: 'public' must be true or false")
    section = _require(raw, "section", where)
    if section not in SECTIONS:
        raise FactsError(f"{where}: section must be one of {sorted(SECTIONS)}, got {section!r}")
    return Fact(
        id=fact_id,
        section=section,
        claim=claim,
        evidence=evidence,
        public=public,
        status=_parse_status(raw.get("status"), where),
    )


def _parse_profile(raw: Any) -> Profile:
    where = "profile"
    raw = _mapping(raw, where)
    return Profile(
        name=str(_require(raw, "name", where)),
        headline=" ".join(str(_require(raw, "headline", where)).split()),
        location=str(_require(raw, "location", where)),
        timezone=str(_require(raw, "timezone", where)),
        availability=" ".join(str(_require(raw, "availability", where)).split()),
        status=_parse_status(raw.get("status"), where),
    )


def _parse_projects(raw_projects: list[Any], by_id: dict[str, Fact]) -> tuple[Project, ...]:
    projects = []
    slugs: set[str] = set()
    for item in raw_projects:
        raw = _mapping(item, "project")
        slug = _require(raw, "slug", "project")
        where = f"project '{slug}'"
        if slug in slugs:
            raise FactsError(f"{where}: duplicate slug")
        slugs.add(slug)
        status = _require(raw, "status", where)
        if status not in PROJECT_STATUS_LABELS:
            raise FactsError(f"{where}: status must be one of {sorted(PROJECT_STATUS_LABELS)}")
        fact_ids = _sequence(_require(raw, "facts", where), f"{where} facts")
        missing = [fid for fid in fact_ids if fid not in by_id]
        if missing:
            raise FactsError(f"{where}: references unknown facts {missing}")
        projects.append(
            Project(
                slug=slug,
                name=str(_require(raw, "name", where)),
                status=status,
                stack=tuple(str(item) for item in _sequence(raw.get("stack"), f"{where} stack")),
                facts=tuple(by_id[fid] for fid in fact_ids),
            )
        )
    return tuple(projects)


def parse_factbook(data: Any) -> FactBook:
    """Build a validated ``FactBook`` from the parsed YAML document."""
    if not isinstance(data, dict):
        raise FactsError("facts file must be a mapping")
    if data.get("schema_version") != 1:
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
