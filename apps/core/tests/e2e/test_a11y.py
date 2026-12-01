"""Accessibility of the published pages with axe-core (WCAG 2.2 AA and best practice)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from .conftest import AXE, PAGES

pytestmark = pytest.mark.e2e

TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
RUN_AXE = """
(tags) => axe
  .run(document, {
    runOnly: { type: "tag", values: tags },
    resultTypes: ["violations", "incomplete"],
  })
  .then((r) => ({
    violations: r.violations.map((v) => ({
      id: v.id,
      impact: v.impact,
      nodes: v.nodes.map((n) => n.target.join(" ")),
    })),
    incomplete: r.incomplete.map((v) => ({
      id: v.id,
      nodes: v.nodes.map((n) => ({ target: n.target.join(" "), summary: n.failureSummary || "" })),
    })),
  }))
"""


def summary(violations: list[dict[str, Any]]) -> str:
    return "\n".join(f"{v['id']} ({v['impact']}): {', '.join(v['nodes'][:5])}" for v in violations)


@pytest.mark.parametrize("reduced", [False, True], ids=["motion", "reduced-motion"])
@pytest.mark.parametrize("width", [360, 1440])
@pytest.mark.parametrize("path", PAGES)
def test_no_axe_violation(
    visit: Any, artifacts: Path, path: str, width: int, reduced: bool
) -> None:
    assert AXE.is_file(), "axe-core is missing: run npm ci"
    watched = visit(path, width=width, reduced=reduced)
    result = watched.page.evaluate(RUN_AXE, TAGS)
    # What axe cannot decide (text over the replay's layered stage, for one) is kept for a
    # person to check, as in docs/qa: it is not a failure.
    page_name = path.strip("/").replace("/", "-") or "home"
    name = f"{page_name}-{width}-{'reduced' if reduced else 'motion'}"
    (artifacts / "axe-incomplete").mkdir(exist_ok=True)
    (artifacts / "axe-incomplete" / f"{name}.json").write_text(
        json.dumps(result["incomplete"], indent=1), encoding="utf-8"
    )
    assert result["violations"] == [], summary(result["violations"])
    assert watched.problems() == []
