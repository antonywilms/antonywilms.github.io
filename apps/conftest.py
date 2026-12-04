"""Test-wide fixtures.

nutriapp shows anywhere only once its case study may exist (item 7d), and that needs the
``nutriapp-problem`` fact. Its real text enters ``content/facts.yaml`` only after the business
partner approves it (D7). Until then the tests that show nutriapp from the real facts ask for this
fixture by name: a synthetic draft with that id, no real claim, never rendered (no copy cites it),
and a no-op once the real fact exists. Not autouse (review AC-5): the local preview really does
show no nutriapp until the real fact arrives, and a test without the fixture sees exactly that.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
REAL_FACTS = ROOT / "content" / "facts.yaml"
SYNTHETIC_PROBLEM = """
  - id: nutriapp-problem
    section: projects
    claim: Synthetic placeholder for tests, never shown.
    evidence: {type: self, ref: "tests only"}
    public: true
    status: draft
"""


@pytest.fixture
def nutriapp_problem_placeholder(
    settings: Any, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[None]:
    facts = REAL_FACTS.read_text(encoding="utf-8")
    if Path(settings.FACTS_FILE) != REAL_FACTS or "  - id: nutriapp-problem\n" in facts:
        yield
        return
    anchor = "\nprojects:\n"
    if facts.count(anchor) != 1:
        raise RuntimeError("content/facts.yaml has changed shape: update apps/conftest.py")
    path = tmp_path_factory.mktemp("facts") / "facts.yaml"
    path.write_text(facts.replace(anchor, SYNTHETIC_PROBLEM + anchor), encoding="utf-8")
    settings.FACTS_FILE = path
    yield


@pytest.fixture
def nutriapp_hidden(settings: Any, tmp_path_factory: pytest.TempPathFactory) -> None:
    """The real facts with nutriapp's case study not ready (its problem fact a draft): Home with
    QuizLive alone, no nutriapp entry anywhere public. For tests whose subject is not nutriapp,
    and for the "before approval" state, built on purpose rather than assumed (item 7d)."""
    import yaml

    raw = yaml.safe_load(Path(settings.FACTS_FILE).read_text(encoding="utf-8"))
    for fact in raw["facts"]:
        if fact["id"] == "nutriapp-problem":
            fact["status"] = "draft"
    path = tmp_path_factory.mktemp("facts") / "facts.yaml"
    path.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = path
    return


@pytest.fixture
def no_contact_links(settings: Any) -> None:
    """Email and GitHub not set, as before 2026-12-02: what a page does without a destination."""
    settings.SITE_LINKS = {**settings.SITE_LINKS, "email": None, "github": None}
    return
