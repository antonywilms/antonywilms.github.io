"""The drawing sheet tells one story: the drawing, the code and the card agree (ADR-0010).

apps/core/drawing_sheet.py holds the numbers once. These tests fail when the drawing, the code
panel or the CSS that places the rendered card drift apart.
"""

from __future__ import annotations

import re
from pathlib import Path

from apps.core import drawing_sheet as ds
from apps.core.tests.test_tokens import css_block

LAYOUT_CSS = Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css"
_FRACTION = re.compile(r"([a-z-]+):\s*calc\((\d+) / (\d+) \* 100%\)")


def placed(selector: str) -> dict[str, tuple[int, int]]:
    """The calc(part / whole * 100%) placements of one rule in layout.css."""
    block = css_block(LAYOUT_CSS.read_text(encoding="utf-8"), f"  {selector} {{")
    return {prop: (int(a), int(b)) for prop, a, b in _FRACTION.findall(block)}


def test_drawing_sheet_dimensions_match_the_card_css() -> None:
    """The rendered card sits exactly on the drawn plate, and its avatar on the drawn circle."""
    expected = ds.card_fractions()
    assert placed(".sheet-card") == {
        "top": expected["card-top"],
        "left": expected["card-left"],
        "width": expected["card-width"],
        "height": expected["card-height"],
    }
    assert placed(".sheet-avatar") == {
        "top": expected["avatar-top"],
        "left": expected["avatar-left"],
        "width": expected["avatar-width"],
    }
    assert placed(".sheet-card-text") == {
        "top": expected["text-top"],
        "left": expected["text-left"],
    }


def test_the_drawing_is_to_scale() -> None:
    """The plate measures what its dimensions say, and the labels say the card's numbers."""
    drawing = ds.drawing()
    xs = [int(v) for v in re.findall(r"[MHLQ ](\d+)", drawing.plate)]
    assert drawing.plate.startswith(f"M{ds.CARD_X + ds.CARD_RADIUS} {ds.CARD_Y} ")
    assert f"H{ds.CARD_X + ds.CARD_WIDTH - ds.CARD_RADIUS}" in drawing.plate
    assert f"V{ds.CARD_Y + ds.CARD_HEIGHT - ds.CARD_RADIUS}" in drawing.plate
    assert max(xs) == ds.CARD_X + ds.CARD_WIDTH
    assert f"a{ds.AVATAR // 2} {ds.AVATAR // 2}" in drawing.avatar
    assert [label.text for label in drawing.labels] == ["380", "200", "Ø 68"]
    assert drawing.view_box == "0 0 560 420"


def test_the_width_label_sits_under_the_plate() -> None:
    """Review: above the plate, the fixed-size phase pills covered "380" at 360 and 390 px."""
    drawing = ds.drawing()
    width = drawing.labels[0]
    bottom = ds.CARD_Y + ds.CARD_HEIGHT
    assert width.y > bottom + ds.OFFSET
    assert width.y < ds.VIEW_HEIGHT
    # The vertical centre line stops before it reaches the label.
    assert drawing.centre_lines.endswith(f"V{bottom + 20}")
    assert bottom + 20 < width.y - 13  # 13 is the label's font size, in drawing units


def test_the_code_prints_the_drawing_s_numbers() -> None:
    lines = ds.code_lines("Name", "Role", "Action")
    css = "".join(str(text) for line in lines[-2:] for _, text in line)
    assert css.startswith(".card")
    assert f"width: {ds.CARD_WIDTH}px; height: {ds.CARD_HEIGHT}px;" in css
    assert f"width: {ds.AVATAR}px; }} /* Ø {ds.AVATAR} */" in css
    words = [text for line in lines for _, text in line]
    assert {"Name", "Role", "Action"} <= set(words)


def test_the_sheet_is_whole_or_absent() -> None:
    """A missing word would leave a hole in the drawing, so the sheet is not drawn at all."""
    from apps.core import services

    assert services.sheet_context({}, {}) is None
