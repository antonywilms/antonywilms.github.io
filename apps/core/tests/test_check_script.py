"""The local quality gate's step list (scripts/check.py)."""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "check.py"
BROWSER = "Browser tests (Playwright, axe)"
LIGHTHOUSE = "Lighthouse CI"


@pytest.fixture(scope="module")
def check() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("check_script", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_script"] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules["check_script"]


def titles(steps: list[tuple[str, list[str], dict[str, str]]]) -> list[str]:
    return [title for title, _, _ in steps]


def never_called() -> str | None:
    raise AssertionError("--fast must not start Playwright's driver")


def test_fast_never_looks_for_the_browser(check: ModuleType, tmp_path: Path) -> None:
    """A broken Playwright driver must not stop lint and the unit tests from running."""
    found = titles(check.steps(True, find_chromium=never_called, lhci=tmp_path / "lhci"))
    assert "Lint (ruff)" in found
    assert "Tests with coverage" in found
    assert BROWSER not in found
    assert LIGHTHOUSE not in found


def test_the_full_check_runs_both_when_chromium_and_lhci_are_here(
    check: ModuleType, tmp_path: Path
) -> None:
    lhci = tmp_path / "lhci"
    lhci.write_text("", encoding="utf-8")
    steps = check.steps(False, find_chromium=lambda: "chrome", lhci=lhci)
    found = titles(steps)
    assert found.index("Tests with coverage") < found.index(BROWSER) < found.index(LIGHTHOUSE)
    commands = {title: command for title, command, _ in steps}
    assert commands[BROWSER][-4:] == ["pytest", "-m", "e2e", "--no-cov"]
    assert commands[LIGHTHOUSE][-1] == "scripts/lighthouse_ci.py"
    approved = commands["Lighthouse CI (approved build)"]
    assert approved[approved.index("--root") + 1] == "e2e-artifacts/approved-site/build"


@pytest.mark.parametrize(("chromium", "lhci_present"), [(None, True), ("chrome", False)])
def test_either_missing_prerequisite_skips_both_with_a_note(
    check: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    chromium: str | None,
    lhci_present: bool,
) -> None:
    lhci = tmp_path / "lhci"
    if lhci_present:
        lhci.write_text("", encoding="utf-8")
    found = titles(check.steps(False, find_chromium=lambda: chromium, lhci=lhci))
    assert BROWSER not in found
    assert LIGHTHOUSE not in found
    assert "npm ci" in capsys.readouterr().out
