"""Geometry of the hero's drawing sheet (docs/copy/home.md, "Drawing sheet"; ADR-0010).

The sheet draws a card, shows the code for it, then shows the card itself. The story holds only if
the three agree, so the numbers live here once:

- the SVG is drawn to scale from them (one SVG unit is one CSS pixel of the card);
- the code panel prints them;
- ``assets/css/layout.css`` places the rendered card over the drawing with the same fractions.
  ``apps/core/tests/test_drawing_sheet.py`` checks this one.

These are drawing geometry, not claims about anyone. No fact backs them and none needs to, because
the copy layer's number rule (ADR-0009) is about sentences. The sheet's words come from
``content/copy/home.yaml``, and the whole sheet is ``aria-hidden``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

# The drawing's paper: the sheet's 4:3 box.
VIEW_WIDTH, VIEW_HEIGHT = 560, 420
# The card, in CSS pixels: what the drawing measures and the code says.
CARD_WIDTH, CARD_HEIGHT, CARD_RADIUS = 380, 200, 20
AVATAR = 68
# The card sits in the middle of the paper.
CARD_X = (VIEW_WIDTH - CARD_WIDTH) // 2
CARD_Y = (VIEW_HEIGHT - CARD_HEIGHT) // 2
# Inside the card, from its top-left corner: the avatar's box, the text column, the button.
AVATAR_LEFT, AVATAR_TOP = 46, 66
TEXT_LEFT, TEXT_WIDTH = 140, 200
TEXT_LINES = (40, 66, 92)
BUTTON_TOP, BUTTON_WIDTH, BUTTON_HEIGHT = 140, 110, 28
# Dimension lines stand off the card by this much; their ticks reach this far each side.
OFFSET, TICK = 30, 8


@dataclass(frozen=True)
class Label:
    x: int
    y: int
    text: str
    anchor: str = "middle"


@dataclass(frozen=True)
class Drawing:
    view_box: str
    centre_lines: str
    plate: str
    avatar: str
    button: str
    text_lines: str
    dimensions: str
    labels: tuple[Label, ...]


def _rounded_rect(x: int, y: int, width: int, height: int, radius: int) -> str:
    right, bottom = x + width, y + height
    return (
        f"M{x + radius} {y} H{right - radius} Q{right} {y} {right} {y + radius} "
        f"V{bottom - radius} Q{right} {bottom} {right - radius} {bottom} "
        f"H{x + radius} Q{x} {bottom} {x} {bottom - radius} "
        f"V{y + radius} Q{x} {y} {x + radius} {y} Z"
    )


def _circle(cx: int, cy: int, r: int) -> str:
    return f"M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0"


def drawing() -> Drawing:
    """The SVG paths and labels, to scale."""
    right, bottom = CARD_X + CARD_WIDTH, CARD_Y + CARD_HEIGHT
    r = AVATAR // 2
    cx, cy = CARD_X + AVATAR_LEFT + r, CARD_Y + AVATAR_TOP + r
    text_x = CARD_X + TEXT_LEFT
    # The width is dimensioned under the plate: above it, the phase pills (a fixed size, on a
    # paper that shrinks) would cover the label on a phone.
    below, beside = bottom + OFFSET, right + OFFSET
    # The leader leaves the circle at 45 degrees, up and to the right (0.7071 = cos 45).
    edge_x, edge_y = cx + round(r * 0.7071), cy - round(r * 0.7071)
    shelf_y = edge_y - 32
    dimensions = (
        f"M{CARD_X} {below} H{right} "
        f"M{CARD_X} {below - TICK} V{below + TICK} M{right} {below - TICK} V{below + TICK} "
        f"M{beside} {CARD_Y} V{bottom} "
        f"M{beside - TICK} {CARD_Y} H{beside + TICK} M{beside - TICK} {bottom} H{beside + TICK} "
        f"M{edge_x} {edge_y} L{edge_x + 32} {shelf_y} H{edge_x + 92}"
    )
    return Drawing(
        view_box=f"0 0 {VIEW_WIDTH} {VIEW_HEIGHT}",
        centre_lines=(
            f"M{CARD_X - 50} {VIEW_HEIGHT // 2} H{right + 50} "
            f"M{VIEW_WIDTH // 2} {CARD_Y - 20} V{bottom + 20}"
        ),
        plate=_rounded_rect(CARD_X, CARD_Y, CARD_WIDTH, CARD_HEIGHT, CARD_RADIUS),
        avatar=_circle(cx, cy, r),
        button=_rounded_rect(
            text_x, CARD_Y + BUTTON_TOP, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_HEIGHT // 2
        ),
        text_lines=" ".join(
            f"M{text_x} {CARD_Y + y} H{text_x + TEXT_WIDTH - 30 * i}"
            for i, y in enumerate(TEXT_LINES)
        ),
        dimensions=dimensions,
        labels=(
            Label(CARD_X + CARD_WIDTH // 2, below + TICK + 14, str(CARD_WIDTH)),
            Label(beside + TICK + 4, CARD_Y + CARD_HEIGHT // 2 + 4, str(CARD_HEIGHT), "start"),
            Label(edge_x + 36, shelf_y - 6, f"Ø {AVATAR}", "start"),
        ),
    )


# One code token: its kind (a class suffix in layout.css) and its text, which may be a rendered
# copy entry (it has __html__) or plain syntax.
Token = tuple[str, object]


def code_lines(name: object, role: object, action: object) -> list[Sequence[Token]]:
    """The code panel: the card's markup with the copy's words, then the CSS with the numbers."""

    def attr(key: str, value: str) -> list[Token]:
        return [("text", " "), ("attr", key), ("text", "="), ("string", f'"{value}"')]

    return [
        [("tag", "<article"), *attr("class", "card"), ("tag", ">")],
        [
            ("text", "  "),
            ("tag", "<img"),
            *attr("class", "avatar"),
            *attr("src", "antony.webp"),
            ("tag", ">"),
        ],
        [("text", "  "), ("tag", "<h3>"), ("text", name), ("tag", "</h3>")],
        [("text", "  "), ("tag", "<p>"), ("text", role), ("tag", "</p>")],
        [
            ("text", "  "),
            ("tag", "<a"),
            *attr("class", "btn"),
            ("tag", ">"),
            ("text", action),
            ("tag", "</a>"),
        ],
        [("tag", "</article>")],
        [("text", " ")],
        [
            ("attr", ".card"),
            ("text", "   { width: "),
            ("number", f"{CARD_WIDTH}px"),
            ("text", "; height: "),
            ("number", f"{CARD_HEIGHT}px"),
            ("text", "; }"),
        ],
        [
            ("attr", ".avatar"),
            ("text", " { width: "),
            ("number", f"{AVATAR}px"),
            ("text", "; } "),
            ("comment", f"/* Ø {AVATAR} */"),
        ],
    ]


def card_fractions() -> dict[str, tuple[int, int]]:
    """Where layout.css must place the rendered card and its parts, as (part, whole) pairs."""
    return {
        "card-left": (CARD_X, VIEW_WIDTH),
        "card-top": (CARD_Y, VIEW_HEIGHT),
        "card-width": (CARD_WIDTH, VIEW_WIDTH),
        "card-height": (CARD_HEIGHT, VIEW_HEIGHT),
        "avatar-left": (AVATAR_LEFT, CARD_WIDTH),
        "avatar-top": (AVATAR_TOP, CARD_HEIGHT),
        "avatar-width": (AVATAR, CARD_WIDTH),
        "text-left": (TEXT_LEFT, CARD_WIDTH),
        "text-top": (TEXT_LINES[0] - 12, CARD_HEIGHT),
    }
