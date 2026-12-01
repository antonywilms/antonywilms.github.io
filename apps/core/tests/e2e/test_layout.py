"""Layout of the published pages: mobile first, touch targets, and nothing the CSP refuses."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from .conftest import PAGES

pytestmark = pytest.mark.e2e

WIDTHS = (320, 360, 390, 768, 1040, 1440)

# Every control a finger presses, as the browser lays it out. A checkbox styled away inside a
# label is pressed through its label, so the label is what is measured. Links inside running
# text are exempt (WCAG 2.5.8, "inline"), as is the skip link until it is focused.
TARGETS = """
() => {
  const seen = new Set();
  const out = [];
  const visible = (el) => {
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return s.visibility !== "hidden" && s.display !== "none" && r.width > 0 && r.height > 0;
  };
  const controls = "a[href], button, summary, input, select, textarea, [role=button]";
  for (let el of document.querySelectorAll(controls)) {
    const boxed = el.matches("input[type=checkbox], input[type=radio]") && el.closest("label");
    if (boxed) el = el.closest("label");
    if (seen.has(el) || el.matches(".skip-link") || !visible(el)) continue;
    seen.add(el);
    const inline = el.matches("a") && getComputedStyle(el).display === "inline"
      && el.closest("p, li, dd, td, figcaption");
    if (inline) continue;
    const r = el.getBoundingClientRect();
    out.push({ what: el.outerHTML.slice(0, 90), w: r.width, h: r.height,
               primary: el.matches(".btn-primary, .btn-amber:not(.btn-compact)") });
  }
  return out;
}
"""


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_nothing_scrolls_sideways(visit: Any, path: str, width: int) -> None:
    page = visit(path, width=width).page
    assert page.evaluate("document.documentElement.scrollWidth") <= width


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_touch_targets_are_large_enough(visit: Any, path: str, width: int) -> None:
    """At least 44 by 44 px, and 48 px high for a primary action (ADR-0010)."""
    targets = visit(path, width=width).page.evaluate(TARGETS)
    assert targets, "no control found"
    small = [t for t in targets if t["w"] < 44 or t["h"] < 44]
    assert small == []
    primary = [t for t in targets if t["primary"] and t["h"] < 48]
    assert primary == []


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_no_console_error_or_csp_violation_and_the_policy_is_there(
    visit: Any, path: str, width: int
) -> None:
    watched = visit(path, width=width)
    policy = watched.page.locator('meta[http-equiv="Content-Security-Policy"]')
    assert policy.count() == 1
    assert "script-src 'self'" in (policy.get_attribute("content") or "")
    assert watched.problems() == []


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_the_skip_link_is_large_enough_once_focused(visit: Any, path: str, width: int) -> None:
    """Hidden until focused, so the target rule leaves it out; focused, it is a target too."""
    page = visit(path, width=width).page
    page.keyboard.press("Tab")
    box = page.evaluate(
        "(() => { const e = document.activeElement; const r = e.getBoundingClientRect();"
        " return { skip: e.matches('.skip-link'), w: r.width, h: r.height }; })()"
    )
    assert box["skip"], "the first Tab does not reach the skip link"
    assert box["w"] >= 44
    assert box["h"] >= 44


def test_a_missing_address_is_the_404_page_with_its_status(visit: Any, site: str) -> None:
    watched = visit("/", width=390)
    response = watched.page.goto(site + "/no-such-page/")
    assert response is not None
    assert response.status == 404
    assert watched.page.get_by_role("heading", level=1).inner_text() == "Page not found"
    # The browser logs the 404 this test asks for; that one message is expected, nothing else.
    expected = "Failed to load resource: the server responded with a status of 404 (Not Found)"
    assert watched.console_errors == [expected]
    watched.console_errors.clear()


def test_the_server_compresses_like_github_pages(visit: Any, site: str) -> None:
    """Lighthouse measures transferred bytes: without gzip its budget would be wrong."""
    page = visit("/", width=390).page
    for path in ("/", "/resume/"):
        response = page.request.get(site + path, headers={"Accept-Encoding": "gzip"})
        assert response.headers.get("content-encoding") == "gzip", path


def test_the_published_home_shows_no_nutriapp_replay(visit: Any) -> None:
    """nutriapp waits for the partner (D7): the published build draws QuizLive's stage only."""
    page = visit("/", width=1440).page
    assert page.locator('[data-replay="quiz"]').count() == 1
    assert page.locator('[data-replay="nutri"]').count() == 0


@pytest.mark.parametrize("width", [360, 1440])
@pytest.mark.parametrize("path", PAGES)
def test_screenshots_for_review(visit: Any, artifacts: Path, path: str, width: int) -> None:
    """Not compared to anything (ADR-0012, D2): saved for a person to look at."""
    page = visit(path, width=width, reduced=True).page
    name = f"{path.strip('/').replace('/', '-') or 'home'}-{width}.png"
    page.screenshot(path=artifacts / "screenshots" / name, full_page=True)
