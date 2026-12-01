"""The replays, the skip link and the hero's pause: behaviour a reader can see."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e

# Every replay stage the published build draws. nutriapp's stays out while D7 is open; the
# layout tests check that it is absent.
STAGES = [("/", "quiz"), ("/work/quizlive/", "quiz")]
PLAYING = re.compile(r"(^|\s)is-playing(\s|$)")


def snapshots(page: Page) -> list[dict[str, Any]]:
    """The replay's states, read from its JSON block (the page never runs it)."""
    data = json.loads(page.locator("#ql-replay-data").text_content() or "{}")
    states: list[dict[str, Any]] = data["snapshots"]
    return states


# The visible text of a state, read from the elements the replay script fills in. textContent,
# not innerText: some are shown in capitals by CSS, and innerText applies it.
FIELDS = ("label", "caption", "count", "timer", "player-points", "player-rank")


def shown(stage: Any) -> dict[str, str | None]:
    return {name: stage.locator(f'[data-ql="{name}"]').first.text_content() for name in FIELDS}


def expected(state: dict[str, Any]) -> dict[str, str | None]:
    player = state.get("player") or {}
    return {
        "label": state["label"],
        "caption": state["caption"],
        "count": state["count"],
        # A no-break space keeps the number and its unit together.
        "timer": f"{state['timer']}\N{NO-BREAK SPACE}s",
        "player-points": str(player.get("points")),
        "player-rank": player.get("rank"),
    }


@pytest.mark.parametrize("width", [360, 1440])
@pytest.mark.parametrize(("path", "replay"), STAGES, ids=["home", "case-study"])
def test_step_goes_round_every_state_at_one_height(
    visit: Any, path: str, replay: str, width: int
) -> None:
    """With reduced motion nothing plays by itself. The page opens on the final state; Step
    leaves it, goes through every other state and comes back to it after exactly as many steps
    as there are states, and the stage never changes height (CLS 0)."""
    page = visit(path, width=width, reduced=True).page
    states = snapshots(page)
    final = states[-1]["caption"]
    assert sum(state["caption"] == final for state in states) == 1, "the end is not unique"
    stage = page.locator(f'[data-replay="{replay}"]')
    stage.scroll_into_view_if_needed()
    expect(stage.get_by_role("button", name="Play replay")).to_be_hidden()
    expect(stage).to_contain_text(final)
    caption = stage.locator('[data-ql="caption"]')
    assert caption.text_content() == final
    step = stage.get_by_role("button", name="Step forward one moment")
    heights = {stage.bounding_box()["height"]}
    for count in range(1, len(states) + 1):
        step.click()
        heights.add(stage.bounding_box()["height"])
        # From the final state, step n shows state n - 1: every state, in order, then the end.
        assert shown(stage) == expected(states[count - 1]), f"step {count} of {len(states)}"
    assert caption.text_content() == final
    assert len(heights) == 1, heights


@pytest.mark.parametrize(("path", "replay"), STAGES, ids=["home", "case-study"])
def test_play_and_pause(visit: Any, path: str, replay: str) -> None:
    """In view, the replay plays by itself; Pause stops it and Play starts it again. The
    stage's is-playing class (which runs its CSS loops) follows the button."""
    page = visit(path, width=1440).page
    stage = page.locator(f'[data-replay="{replay}"]')
    stage.scroll_into_view_if_needed()
    toggle = stage.locator(".replay-controls button").first
    expect(toggle).to_have_text("Pause replay", timeout=10_000)
    expect(stage).to_have_class(PLAYING)
    toggle.click()
    expect(toggle).to_have_text("Play replay")
    expect(stage).not_to_have_class(PLAYING)
    toggle.click()
    expect(toggle).to_have_text("Pause replay")
    expect(stage).to_have_class(PLAYING)


@pytest.mark.parametrize(("path", "replay"), STAGES, ids=["home", "case-study"])
def test_without_javascript_the_final_state_is_there(visit: Any, path: str, replay: str) -> None:
    """Progressive enhancement (ADR-0001): no controls, and the server renders the last state:
    its caption and the player's final points, not just any state."""
    page = visit(path, width=390, javascript=False).page
    last = snapshots(page)[-1]
    stage = page.locator(f'[data-replay="{replay}"]')
    expect(stage).to_be_visible()
    assert stage.locator("button").count() == 0
    expect(stage).to_contain_text(last["caption"])
    expect(stage.locator('[data-ql="player-points"]')).to_have_text(str(last["player"]["points"]))


def test_the_skip_link_moves_focus_to_the_main_content(visit: Any) -> None:
    page = visit("/", width=390).page
    page.keyboard.press("Tab")
    focused = page.evaluate("document.activeElement.getAttribute('href')")
    assert focused == "#main"
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") == "main"


# Every running animation of each moving part, as play states.
MOTION = """
(() => {
  const states = (els, pseudos) => els.flatMap((e) => pseudos.map((p) => getComputedStyle(e, p)))
    .filter((s) => s.animationName !== "none").map((s) => s.animationPlayState);
  const all = (selector) => [...document.querySelectorAll(selector)];
  return {
    sheet: states(all(".sheet *"), [null]),
    band: states(all(".hero .band, .band"), ["::before", "::after"]),
    dot: states(all(".hero-dot"), ["::before", "::after"]),
  };
})()
"""


def test_the_hero_pause_works_without_javascript(visit: Any) -> None:
    """A checkbox and CSS only (ADR-0010): one control stops the drawing sheet, the band's grid
    and the hero's dot, whose loops run in pseudo-elements."""
    page = visit("/", width=1440, javascript=False).page
    before = page.evaluate(MOTION)
    for part in ("sheet", "band", "dot"):
        assert before[part], f"the {part} has no animation to pause"
        assert "paused" not in before[part], f"the {part} starts paused"
    page.locator(".motion-toggle").click()
    after = page.evaluate(MOTION)
    for part in ("sheet", "band", "dot"):
        assert set(after[part]) == {"paused"}, part
