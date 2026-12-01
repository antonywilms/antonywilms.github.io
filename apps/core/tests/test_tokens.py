"""The design tokens of direction C (ADR-0010) in ``assets/css/input.css``.

Contrast is a gate here, not a table in a document: every pair in
``docs/design-system/contrast-pairs.json`` is computed from the tokens with the WCAG 2.2
formula, and a pair under its minimum fails. A colour is a token or it does not exist: the
stylesheets carry no colour literal outside the ``@theme`` block.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
INPUT_CSS = ROOT / "assets" / "css" / "input.css"
LAYOUT_CSS = ROOT / "assets" / "css" / "layout.css"
PAIRS = ROOT / "docs" / "design-system" / "contrast-pairs.json"
MINIMUM = {"text": 4.5, "ui": 3.0}

_TOKEN = re.compile(r"--color-([a-z0-9-]+):\s*([^;]+);")
_HEX = re.compile(r"^#[0-9A-F]{6}([0-9A-F]{2})?$")
_ALIAS = re.compile(r"^var\(--color-([a-z0-9-]+)\)$")
_COLOUR_LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\(")


def css_block(css: str, start: str) -> str:
    """The text of the block that opens at ``start``, braces balanced."""
    at = css.index(start)
    depth = 0
    for index in range(css.index("{", at), len(css)):
        depth += {"{": 1, "}": -1}.get(css[index], 0)
        if depth == 0:
            return css[at : index + 1]
    raise AssertionError(f"{start!r} is not closed")


def theme_tokens() -> dict[str, str]:
    """Colour tokens of the ``@theme static`` block, aliases resolved."""
    raw = dict(_TOKEN.findall(css_block(INPUT_CSS.read_text(encoding="utf-8"), "@theme static")))
    raw.pop("*", None)
    resolved: dict[str, str] = {}
    for name in raw:
        value, seen = raw[name].strip(), {name}
        while alias := _ALIAS.match(value):
            target = alias.group(1)
            assert target not in seen, f"--color-{name}: circular alias"
            seen.add(target)
            value = raw[target].strip()
        resolved[name] = value
    return resolved


def channels(colour: str) -> tuple[float, float, float, float]:
    digits = colour.lstrip("#")
    rgb = [int(digits[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    alpha = int(digits[6:8], 16) / 255 if len(digits) == 8 else 1.0
    return rgb[0], rgb[1], rgb[2], alpha


def luminance(rgb: tuple[float, float, float]) -> float:
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(foreground: str, background: str) -> float:
    """WCAG 2.2 contrast ratio; a translucent foreground is composited over the background."""
    *fg, alpha = channels(foreground)
    *bg, bg_alpha = channels(background)
    assert bg_alpha == 1.0, f"{background} is translucent: a background must be opaque"
    painted = (
        fg[0] * alpha + bg[0] * (1 - alpha),
        fg[1] * alpha + bg[1] * (1 - alpha),
        fg[2] * alpha + bg[2] * (1 - alpha),
    )
    light, dark = sorted((luminance(painted), luminance((bg[0], bg[1], bg[2]))), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def pairs() -> list[tuple[str, str, str, str]]:
    raw = json.loads(PAIRS.read_text(encoding="utf-8"))["pairs"]
    return [(str(fg), str(bg), str(kind), str(where)) for fg, bg, kind, where in raw]


def test_the_contrast_formula_matches_known_values() -> None:
    assert contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)
    # Black at alpha 0x80 (0.502) over white paints about #7F7F7F: 4.00:1 against white.
    assert contrast("#00000080", "#FFFFFF") == pytest.approx(4.00, abs=0.01)


def test_direction_c_has_its_palette() -> None:
    """ADR-0010's palette, by role."""
    tokens = theme_tokens()
    expected = {
        "navy": "#0A1A33",
        "navy-raised": "#0F2547",
        "canvas": "#F6F7F9",
        "ink": "#0B1324",
        "muted": "#566074",
        "line": "#E1E5EC",
        "accent": "#1749C9",
        "amber": "#FFB224",
        "amber-ink": "#7A4A00",
        "correct": "#007A48",
        "sheet-line": "#9EC1FF",
        "sheet-line-dim": "#6F92CF",
        "code-ground": "#07142A",
    }
    assert {name: tokens.get(name) for name in expected} == expected


def test_every_colour_token_is_hex() -> None:
    """One notation, the one the reference and the contrast gate use."""
    bad = {name: value for name, value in theme_tokens().items() if not _HEX.match(value)}
    assert bad == {}


def test_there_is_no_dark_theme() -> None:
    """Plan decision D4 is suspended (ADR-0010): one light theme."""
    css = INPUT_CSS.read_text(encoding="utf-8")
    assert "prefers-color-scheme" not in css
    assert re.search(r"color-scheme:\s*light;", css)


def test_every_pair_names_real_tokens() -> None:
    tokens = theme_tokens()
    unknown = sorted({t for fg, bg, _, _ in pairs() for t in (fg, bg) if t not in tokens})
    assert unknown == []
    assert {kind for _, _, kind, _ in pairs()} <= set(MINIMUM)


@pytest.mark.parametrize(("foreground", "background", "kind", "where"), pairs())
def test_every_colour_pair_meets_wcag_aa(
    foreground: str, background: str, kind: str, where: str
) -> None:
    tokens = theme_tokens()
    ratio = contrast(tokens[foreground], tokens[background])
    assert ratio >= MINIMUM[kind], (
        f"{foreground} on {background} ({where}): {ratio:.2f}:1, under {MINIMUM[kind]}:1"
    )


def grid_crossing() -> str:
    """The band's ground where the grid's four line layers (two scales, both axes) cross."""
    *grid, alpha = channels(theme_tokens()["grid"])
    ground = list(channels(theme_tokens()["navy"])[:3])
    for _ in range(4):
        ground = [g * alpha + b * (1 - alpha) for g, b in zip(grid, ground, strict=True)]
    return "#" + "".join(f"{round(c * 255):02X}" for c in ground)


def test_the_grid_crossing_is_the_lightest_band_ground() -> None:
    assert contrast(grid_crossing(), theme_tokens()["navy"]) > 1.0


@pytest.mark.parametrize(
    ("foreground", "kind"),
    [
        ("on-navy", "text"),
        ("on-navy-muted", "text"),
        ("amber", "text"),
        ("on-navy-line", "ui"),
        ("focus-on-navy", "ui"),
    ],
)
def test_text_and_edges_on_the_band_survive_the_grid(foreground: str, kind: str) -> None:
    """Text on the band may sit on a grid crossing; the grid's alpha must leave it AA."""
    ratio = contrast(theme_tokens()[foreground], grid_crossing())
    assert ratio >= MINIMUM[kind], f"{foreground} on a grid crossing: {ratio:.2f}:1"


# Tokens drawn only as decoration (hairlines, card edges, the blueprint grid, the replay phone's
# metal edge and its glint, whose shape the dark body already draws): no pair needed.
DECORATIVE = frozenset({"line", "grid", "ql-phone-edge", "ql-phone-glint"})
_COLOUR_UTILITY = re.compile(
    r"(?<![\w-])(?:[a-z-]+:)*(?:text|bg|border(?:-[lrtbxy])?|decoration|outline|fill|stroke)"
    r"-([a-z0-9-]+?)(?:/\d+)?(?![\w-])"
)


def painted_tokens() -> set[str]:
    """Colour tokens the components and the layout use, through var() or a utility."""
    source = INPUT_CSS.read_text(encoding="utf-8")
    text = source.replace(css_block(source, "@theme static"), "")
    text += LAYOUT_CSS.read_text(encoding="utf-8")
    tokens = set(theme_tokens())
    used = set(re.findall(r"var\(--color-([a-z0-9-]+)\)", text)) & tokens
    used |= {name for name in _COLOUR_UTILITY.findall(text) if name in tokens}
    return used


def test_every_painted_colour_has_a_pair() -> None:
    """The pair list cannot fall behind the CSS: a new colour in a component needs its pair."""
    listed = {token for fg, bg, _, _ in pairs() for token in (fg, bg)}
    assert sorted(painted_tokens() - listed - DECORATIVE) == []


def test_the_painted_colour_scan_sees_utilities_and_variables() -> None:
    used = painted_tokens()
    assert {"amber-on", "on-navy-line", "accent-strong"} <= used  # @apply utilities, hover: too
    assert "focus-on-navy" in used  # var(--color-…)


def test_no_colour_literal_outside_the_tokens() -> None:
    """Components and layout use tokens; only the @theme block holds colour values."""
    source = INPUT_CSS.read_text(encoding="utf-8")
    theme = css_block(source, "@theme static")
    rest = source.replace(theme, "")
    without_comments = re.sub(r"/\*.*?\*/", "", rest, flags=re.S)
    layout = re.sub(r"/\*.*?\*/", "", LAYOUT_CSS.read_text(encoding="utf-8"), flags=re.S)
    found = _COLOUR_LITERAL.findall(without_comments) + _COLOUR_LITERAL.findall(layout)
    assert found == []


def test_direction_c_shapes_are_tokens() -> None:
    """ADR-0010's radii and soft shadows."""
    theme = css_block(INPUT_CSS.read_text(encoding="utf-8"), "@theme static")
    radii = dict(re.findall(r"--radius-([a-z]+):\s*([^;]+);", theme))
    assert {k: radii.get(k) for k in ("pill", "card", "sheet", "panel", "tile", "band")} == {
        "pill": "999px",
        "card": "26px",
        "sheet": "28px",
        "panel": "36px",
        "tile": "16px",
        "band": "48px",
    }
    assert re.search(r"--shadow-soft:", theme)
    assert re.search(r"--shadow-lift:", theme)


def test_the_text_face_reaches_weight_700() -> None:
    css = INPUT_CSS.read_text(encoding="utf-8")
    assert css.count("font-weight: 400 700;") == 2  # roman and italic
    assert re.search(r"--font-weight-bold:\s*700;", css)


def test_the_preloaded_face_never_swaps_late() -> None:
    """Item 7a: a late swap rewrapped the hero heading at 320 px (CLS 0.066). The roman face is
    preloaded and `optional`, so it is used only if it arrives before the first paint."""
    css = INPUT_CSS.read_text(encoding="utf-8")
    roman = re.search(r"@font-face \{[^}]*aw-sans-roman\.woff2[^}]*\}", css)
    assert roman
    assert "font-display: optional;" in roman.group(0)
    base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
    assert 'fonts/aw-sans-roman.woff2\' %}" as="font"' in base
