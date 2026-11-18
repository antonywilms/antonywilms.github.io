"""The npm audit gate (scripts/npm_audit.py) and its allowlist.

The script is loaded by path, since `scripts/` is not a package. npm itself never runs here:
`run_npm_audit` or `subprocess.run` is replaced by a function that returns a fixed result.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
import tomllib
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "npm_audit.py"
TODAY = dt.date(2026, 11, 17)
ID = "GHSA-fc5q-39xc-vjpf"
OTHER = "GHSA-2345-6789-cfgh"


@pytest.fixture(scope="module")
def audit() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("npm_audit", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # Dataclasses look their module up in sys.modules while the module runs.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules[spec.name]


def report(*leaves: tuple[str, str], severity: str = "high") -> dict[str, Any]:
    """A version-2 report: each (package, advisory id) leaf, plus a dependent that only points."""
    vulnerabilities: dict[str, Any] = {}
    for package, advisory in leaves:
        vulnerabilities[package] = {
            "via": [
                {
                    "url": f"https://github.com/advisories/{advisory}",
                    "severity": severity,
                    "title": "Example advisory",
                }
            ]
        }
        vulnerabilities[f"parent-of-{package}"] = {"via": [package]}
    return {
        "auditReportVersion": 2,
        "vulnerabilities": vulnerabilities,
        "metadata": {"vulnerabilities": {"total": len(vulnerabilities)}},
    }


def allowlist(review_by: str = "2026-12-17", **overrides: str) -> str:
    fields = {
        "id": f'"{ID}"',
        "package": '"picomatch"',
        "severity": '"high"',
        "reason": '"Build-time only."',
    }
    fields |= overrides
    body = "\n".join(f"{key} = {value}" for key, value in fields.items())
    return f"[[advisory]]\n{body}\nreview_by = {review_by}\n"


# --- reading the npm report ---------------------------------------------------------------


def test_only_advisory_objects_count_not_the_path_to_them(audit: ModuleType) -> None:
    found = audit.advisories(report(("picomatch", ID)))
    assert found == {audit.Advisory(ID, "picomatch", "high", "Example advisory")}


def test_a_clean_report_has_no_advisories(audit: ModuleType) -> None:
    assert audit.advisories(report()) == set()


def test_an_npm_error_is_not_read_as_a_clean_report(audit: ModuleType) -> None:
    failed = {"message": "request to the registry failed", "error": {"summary": ""}}
    with pytest.raises(audit.AuditError, match="npm audit failed: request to the registry"):
        audit.advisories(failed)


def test_an_unknown_report_format_is_refused(audit: ModuleType) -> None:
    with pytest.raises(audit.AuditError, match="auditReportVersion"):
        audit.advisories({"vulnerabilities": {}})


def without_vulnerabilities() -> dict[str, Any]:
    broken = report()
    del broken["vulnerabilities"]
    return broken


def without_url() -> dict[str, Any]:
    broken = report(("picomatch", ID))
    del broken["vulnerabilities"]["picomatch"]["via"][0]["url"]
    return broken


def wrong_total() -> dict[str, Any]:
    broken = report(("picomatch", ID))
    broken["metadata"]["vulnerabilities"]["total"] = 1
    return broken


@pytest.mark.parametrize(
    ("broken", "message"),
    [
        ([], "not return a JSON object"),
        (without_vulnerabilities(), "unexpected npm audit report shape"),
        (without_url(), "unexpected npm audit report shape"),
        (wrong_total(), "totals do not match"),
    ],
    ids=["list", "no-vulnerabilities", "no-url", "wrong-total"],
)
def test_a_report_in_another_shape_is_refused(audit: ModuleType, broken: Any, message: str) -> None:
    with pytest.raises(audit.AuditError, match=message):
        audit.advisories(broken)


# --- validating the allowlist -------------------------------------------------------------


def test_a_complete_entry_is_accepted(audit: ModuleType) -> None:
    (entry,) = audit.load_allowlist(allowlist(), TODAY)
    assert entry == audit.Entry(ID, "picomatch", "high", "Build-time only.", dt.date(2026, 12, 17))


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (f'[[advisory]]\nid = "{ID}"\n', "missing package, reason, review_by, severity"),
        (allowlist(id='"CVE-2026-0001"'), "not a GHSA id"),
        (allowlist(reason='"   "'), "reason is empty"),
        (allowlist(review_by='"2026-12-17"'), "must be a date"),
        (allowlist(review_by="2026-12-17T10:00:00"), "must be a date"),
        (allowlist(review_by="2026-12-18"), "more than 30 days ahead"),
        (allowlist() + allowlist(), "same advisory twice"),
        ("[[advisory]\n", "not valid TOML"),
        ('advisory = "picomatch"\n', r"must be \[\[advisory\]\] tables"),
        ("advisory = [1]\n", r"must be an \[\[advisory\]\] table"),
    ],
    ids=[
        "missing-fields",
        "not-ghsa",
        "empty-reason",
        "quoted-date",
        "datetime",
        "too-far",
        "twice",
        "toml",
        "not-a-list",
        "not-a-table",
    ],
)
def test_a_malformed_allowlist_is_refused(audit: ModuleType, text: str, message: str) -> None:
    with pytest.raises(audit.AuditError, match=message):
        audit.load_allowlist(text, TODAY)


def test_the_committed_allowlist_is_well_formed(audit: ModuleType) -> None:
    text = audit.ALLOWLIST.read_text(encoding="utf-8")
    dates = [entry["review_by"] for entry in tomllib.loads(text).get("advisory", [])]
    # As of the latest review date no entry is too far ahead, and the test never expires.
    # Whether a date has passed is the job of the CI run, not of this test.
    as_of = max(dates, default=TODAY)
    assert len(audit.load_allowlist(text, as_of)) == len(dates)


# --- deciding pass or fail ----------------------------------------------------------------


def test_a_listed_advisory_passes_until_its_review_date(audit: ModuleType) -> None:
    entries = audit.load_allowlist(allowlist(), TODAY)
    found = audit.advisories(report(("picomatch", ID)))
    assert audit.problems(found, entries, TODAY) == []
    assert audit.problems(found, entries, dt.date(2026, 12, 17)) == []


def test_an_unlisted_advisory_fails(audit: ModuleType) -> None:
    found = audit.advisories(report(("picomatch", ID), ("lodash", OTHER)))
    entries = audit.load_allowlist(allowlist(), TODAY)
    (problem,) = audit.problems(found, entries, TODAY)
    assert problem.startswith(f"{OTHER} in lodash (high)")


def test_the_same_advisory_in_another_package_is_not_accepted(audit: ModuleType) -> None:
    found = audit.advisories(report(("other-glob", ID)))
    entries = audit.load_allowlist(allowlist(), TODAY)
    assert any("other-glob" in problem for problem in audit.problems(found, entries, TODAY))


def test_a_listed_advisory_past_its_review_date_fails(audit: ModuleType) -> None:
    entries = audit.load_allowlist(allowlist(), TODAY)
    later = dt.date(2026, 12, 18)
    (problem,) = audit.problems(audit.advisories(report(("picomatch", ID))), entries, later)
    assert "review date 2026-12-17 has passed" in problem


def test_a_listed_advisory_rescored_to_another_severity_fails(audit: ModuleType) -> None:
    entries = audit.load_allowlist(allowlist(), TODAY)
    found = audit.advisories(report(("picomatch", ID), severity="critical"))
    (problem,) = audit.problems(found, entries, TODAY)
    assert "is now critical, accepted as high" in problem


def test_an_entry_no_longer_reported_must_be_deleted(audit: ModuleType) -> None:
    entries = audit.load_allowlist(allowlist(), TODAY)
    (problem,) = audit.problems(set(), entries, TODAY)
    assert "no longer reported" in problem


# --- running npm --------------------------------------------------------------------------


def fake_npm(
    monkeypatch: pytest.MonkeyPatch, audit: ModuleType, code: int, stdout: str, stderr: str = ""
) -> list[list[str]]:
    """Replace npm with a canned result; return the commands it was called with."""
    calls: list[list[str]] = []

    def run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(command, code, stdout=stdout, stderr=stderr)

    monkeypatch.setattr(audit.shutil, "which", lambda name: name)
    monkeypatch.setattr(audit.subprocess, "run", run)
    return calls


def test_npm_findings_are_read_although_npm_exits_1(
    audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    payload = report(("picomatch", ID))
    calls = fake_npm(monkeypatch, audit, 1, json.dumps(payload))
    assert audit.run_npm_audit() == payload
    assert calls == [["npm", "audit", "--json", "--include=dev"]]


def test_any_other_npm_exit_code_fails(audit: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    fake_npm(monkeypatch, audit, 2, "{}", "npm ERR! crashed")
    with pytest.raises(audit.AuditError, match="exited with 2: npm ERR! crashed"):
        audit.run_npm_audit()


def test_missing_npm_fails(audit: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(audit.shutil, "which", lambda name: None)
    with pytest.raises(audit.AuditError, match="npm is not installed"):
        audit.run_npm_audit()


# --- the command --------------------------------------------------------------------------


@pytest.fixture
def wired(audit: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Point the script at a temporary allowlist; return its path."""
    path = tmp_path / "allowlist.toml"
    path.write_text(allowlist(), encoding="utf-8")
    monkeypatch.setattr(audit, "ALLOWLIST", path)
    return path


def test_main_passes_when_every_advisory_is_accepted(
    audit: ModuleType,
    wired: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(audit, "run_npm_audit", lambda: report(("picomatch", ID)))
    assert audit.main(TODAY) == 0
    assert f"accepted {ID} in picomatch until 2026-12-17" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("found", "day", "message"),
    [
        (report(("picomatch", ID), ("lodash", OTHER)), TODAY, "not in the allowlist"),
        (report(("picomatch", ID)), dt.date(2026, 12, 18), "has passed"),
        (report(), TODAY, "no longer reported"),
    ],
    ids=["unlisted", "expired", "stale"],
)
def test_main_fails_and_says_why(
    audit: ModuleType,
    wired: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    found: dict[str, Any],
    day: dt.date,
    message: str,
) -> None:
    monkeypatch.setattr(audit, "run_npm_audit", lambda: found)
    assert audit.main(day) == 1
    assert message in capsys.readouterr().err


def test_main_fails_on_a_malformed_allowlist(
    audit: ModuleType, wired: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wired.write_text(allowlist(id='"CVE-2026-0001"'), encoding="utf-8")
    assert audit.main(TODAY) == 1
    assert "not a GHSA id" in capsys.readouterr().err


def test_main_fails_when_npm_returns_no_json(
    audit: ModuleType,
    wired: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake_npm(monkeypatch, audit, 1, "", "npm ERR! network")
    assert audit.main(TODAY) == 1
    assert "did not return JSON: npm ERR! network" in capsys.readouterr().err
