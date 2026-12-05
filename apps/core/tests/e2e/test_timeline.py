"""The experience timeline in a browser: every bar has a name a reader can see, at every width,
inside the bar when it fits or in its lane's key (Antony, 2026-12-05: "it looks incomplete")."""

from __future__ import annotations

from typing import Any

import pytest

pytestmark = pytest.mark.e2e

# For each lane, each bar: its name and years (as screen readers hear them), whether its name
# shows whole inside it, and the entries its lane's key shows.
BARS = """() => [...document.querySelectorAll('.tl-lane')].map((lane) => {
  const key = lane.querySelector('.tl-key');
  const shown = key && getComputedStyle(key).display !== 'none'
    ? [...key.children].filter((s) => getComputedStyle(s).display !== 'none')
        .map((s) => s.textContent.replace(/\\s+/g, ' ').trim())
    : [];
  const bars = [...lane.querySelectorAll('.tl-seg')].map((bar) => {
    const label = bar.querySelector('.tl-seg-label');
    const spoken = [...label.querySelectorAll('.sr-only')].pop().textContent;
    const words = label.querySelector('[aria-hidden]') || label;
    return {
      name: [...words.childNodes].filter((n) => !n.classList?.contains('sr-only'))
        .map((n) => n.textContent).join('').trim(),
      years: spoken.replace(/^, /, ''),
      inside: getComputedStyle(label).position === 'static'
        && label.scrollWidth <= label.clientWidth,
    };
  });
  return { bars, shown };
})"""


@pytest.mark.parametrize("width", [360, 390, 768, 1040, 1440])
def test_every_bar_is_named_where_a_reader_can_see_it(visit: Any, width: int) -> None:
    """Each bar's whole name inside it, or its key entry: its years and its name, exactly."""
    page = visit("/", width=width).page
    lanes = page.evaluate(BARS)
    assert len(lanes) == 2
    for n, lane in enumerate(lanes, 1):
        assert lane["bars"], f"lane {n} has no bar"
        for bar in lane["bars"]:
            entry = f"{bar['years']} {bar['name']}"
            assert bar["inside"] or entry in lane["shown"], (width, n, bar, lane["shown"])
