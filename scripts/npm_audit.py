"""Run `npm audit` and fail on any advisory that the allowlist does not accept.

`npm audit` has no way to accept one advisory, so a single unfixable advisory blocks every
pull request. This wrapper keeps the gate strict and makes each exception explicit:
`scripts/npm-audit-allowlist.toml` lists accepted advisories, each with the severity it was
accepted at, a written reason and a review date at most 30 days ahead. The check fails when

- npm reports an advisory that the allowlist does not list;
- a listed advisory is re-scored to another severity;
- a listed advisory is past its review date (look again: fixed yet? still harmless?);
- a listed advisory is no longer reported (delete the entry);
- npm fails, or its report or the allowlist is not in the expected shape.

Usage:
    uv run python scripts/npm_audit.py
"""

from __future__ import annotations

import datetime as dt
import json
import re
import shutil

# Runs one fixed developer command; no user input reaches it.
import subprocess  # nosec B404
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = ROOT / "scripts" / "npm-audit-allowlist.toml"
MAX_DAYS = 30
GHSA = re.compile(r"GHSA(-[23456789cfghjmpqrvwx]{4}){3}")
FIELDS = {"id", "package", "severity", "reason", "review_by"}


@dataclass(frozen=True)
class Advisory:
    id: str
    package: str
    severity: str
    title: str

    @property
    def key(self) -> tuple[str, str]:
        """An advisory is matched by its id and the package npm reports it in."""
        return (self.id, self.package)


@dataclass(frozen=True)
class Entry:
    id: str
    package: str
    severity: str
    reason: str
    review_by: dt.date

    @property
    def key(self) -> tuple[str, str]:
        return (self.id, self.package)


class AuditError(Exception):
    """The audit could not be evaluated: npm failed, or a file is not in the expected shape."""


def advisories(report: Any) -> set[Advisory]:
    """The advisories in an `npm audit --json` report (format version 2).

    Each vulnerable package lists what makes it vulnerable under `via`: the name of another
    vulnerable package (a string), or an advisory against the package itself (an object).
    Only the objects are advisories; the strings are the path that leads to them.
    """
    if not isinstance(report, dict):
        raise AuditError("npm audit did not return a JSON object")
    if "error" in report:
        raise AuditError(f"npm audit failed: {report.get('message') or report['error']}")
    if report.get("auditReportVersion") != 2:
        raise AuditError("unexpected npm audit report format (expected auditReportVersion 2)")
    try:
        vulnerabilities: dict[str, Any] = report["vulnerabilities"]
        # npm's own count must match what is read here, or part of the report was skipped.
        if report["metadata"]["vulnerabilities"]["total"] != len(vulnerabilities):
            raise AuditError("npm audit report totals do not match its vulnerabilities")
        return {
            Advisory(
                id=str(via["url"]).rstrip("/").rsplit("/", 1)[-1],
                package=package,
                severity=str(via["severity"]),
                title=str(via["title"]),
            )
            for package, vulnerability in vulnerabilities.items()
            for via in vulnerability["via"]
            if isinstance(via, dict)
        }
    except (KeyError, TypeError, AttributeError) as error:
        raise AuditError(f"unexpected npm audit report shape: {error!r}") from error


def load_allowlist(text: str, today: dt.date) -> list[Entry]:
    """Parse and validate the allowlist; every field is required."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise AuditError(f"allowlist is not valid TOML: {error}") from error
    raw_entries = data.get("advisory", [])
    if not isinstance(raw_entries, list):
        raise AuditError("allowlist entries must be [[advisory]] tables")
    entries: list[Entry] = []
    for number, raw in enumerate(raw_entries, start=1):
        where = f"allowlist entry {number}"
        if not isinstance(raw, dict):
            raise AuditError(f"{where}: must be an [[advisory]] table")
        missing = FIELDS - raw.keys()
        if missing:
            raise AuditError(f"{where}: missing {', '.join(sorted(missing))}")
        if not GHSA.fullmatch(str(raw["id"])):
            raise AuditError(f"{where}: id {raw['id']!r} is not a GHSA id")
        if not str(raw["reason"]).strip():
            raise AuditError(f"{where}: reason is empty")
        review_by = raw["review_by"]
        # `type() is`, not isinstance: a datetime is also a date, and a time of day is not wanted.
        if type(review_by) is not dt.date:
            raise AuditError(f"{where}: review_by must be a date (YYYY-MM-DD, unquoted)")
        if review_by > today + dt.timedelta(days=MAX_DAYS):
            raise AuditError(f"{where}: review_by is more than {MAX_DAYS} days ahead")
        entries.append(
            Entry(
                id=str(raw["id"]),
                package=str(raw["package"]),
                severity=str(raw["severity"]),
                reason=str(raw["reason"]),
                review_by=review_by,
            )
        )
    keys = [entry.key for entry in entries]
    if len(keys) != len(set(keys)):
        raise AuditError("allowlist lists the same advisory twice")
    return entries


def problems(found: set[Advisory], entries: list[Entry], today: dt.date) -> list[str]:
    """Everything that should fail the check, in a stable order."""
    accepted = {entry.key for entry in entries}
    reported = {advisory.key: advisory for advisory in found}
    result = [
        f"{a.id} in {a.package} ({a.severity}): {a.title} — not in the allowlist"
        for a in sorted(found, key=lambda a: a.key)
        if a.key not in accepted
    ]
    for entry in entries:
        advisory = reported.get(entry.key)
        if advisory is None:
            result.append(f"{entry.id} in {entry.package} is no longer reported — delete its entry")
            continue
        if advisory.severity != entry.severity:
            result.append(
                f"{entry.id} in {entry.package} is now {advisory.severity}, "
                f"accepted as {entry.severity} — review it again"
            )
        if entry.review_by < today:
            result.append(
                f"{entry.id} in {entry.package}: review date {entry.review_by} has passed"
            )
    return result


def run_npm_audit() -> Any:
    """Run `npm audit --json` over every dependency, development ones included."""
    npm = shutil.which("npm")
    if npm is None:
        raise AuditError("npm is not installed or not on PATH")
    # npm exits 1 whenever it finds a vulnerability; any other non-zero code is a failure.
    # --include=dev keeps the build tooling in scope even if NODE_ENV=production is set.
    completed = subprocess.run(  # noqa: S603  # nosec B603
        [npm, "audit", "--json", "--include=dev"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if completed.returncode not in (0, 1):
        raise AuditError(f"npm audit exited with {completed.returncode}: {completed.stderr}")
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        raise AuditError(f"npm audit did not return JSON: {completed.stderr.strip()}") from error


def main(today: dt.date | None = None) -> int:
    """Print what was accepted or what failed; return the exit code."""
    today = today or dt.datetime.now(dt.UTC).date()
    try:
        entries = load_allowlist(ALLOWLIST.read_text(encoding="utf-8"), today)
        found = advisories(run_npm_audit())
    except AuditError as error:
        print(f"npm audit: {error}", file=sys.stderr)
        return 1
    failures = problems(found, entries, today)
    for failure in failures:
        print(f"npm audit: {failure}", file=sys.stderr)
    if failures:
        return 1
    for entry in entries:
        print(f"npm audit: accepted {entry.id} in {entry.package} until {entry.review_by}")
    print(f"npm audit: passed ({len(found)} reported, {len(entries)} accepted by the allowlist).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
