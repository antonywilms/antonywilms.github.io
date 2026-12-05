"""nutriapp's screens opened full size on the page (viewer.js): open, three ways to close,
focus back on the screen's link, the page where it was, and the plain link without script."""

from __future__ import annotations

import re
from typing import Any

import pytest
from playwright.sync_api import Page, expect

from .conftest import BUILD
from .test_a11y import RUN_AXE, TAGS, summary

PAGE = BUILD / "work" / "nutriapp" / "index.html"
# The case study can exist without its gallery (the screens' facts are their own): then there
# is nothing to open, and the viewer is not on the page.
GALLERY = PAGE.is_file() and "data-viewer-link" in PAGE.read_text(encoding="utf-8")
pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(not GALLERY, reason="the build holds no nutriapp screens"),
]
PATH = "/work/nutriapp/"


def open_screen(page: Page, n: int = 0) -> Any:
    """Click the n-th screen; return its link, already checked to have opened the dialog."""
    link = page.locator("[data-viewer-link]").nth(n)
    link.scroll_into_view_if_needed()
    link.click()
    dialog = page.locator("dialog[data-viewer]")
    expect(dialog).to_have_attribute("open", "")
    return link


@pytest.mark.parametrize("width", [360, 1440])
def test_a_screen_opens_full_size_on_the_page(visit: Any, width: int) -> None:
    page = visit(PATH, width=width).page
    link = open_screen(page)
    dialog = page.locator("dialog[data-viewer]")
    image = dialog.locator("[data-viewer-image]")
    # The full-size file, the screen's own description and its caption, in the dialog.
    # The full-size file once it has arrived (the dialog opens on the thumbnail).
    href = link.evaluate("a => a.href")
    for _ in range(50):
        if image.evaluate("i => i.src") == href:
            break
        page.wait_for_timeout(100)
    assert image.evaluate("i => i.src") == href
    assert image.get_attribute("alt") == link.locator("img").get_attribute("alt")
    caption = link.locator("xpath=ancestor::figure").locator("figcaption").text_content()
    expect(dialog.locator("[data-viewer-caption]")).to_have_text(caption or "")
    expect(image).to_be_visible()
    box, viewport = image.bounding_box(), page.viewport_size
    assert box
    assert viewport
    assert box["x"] >= 0
    assert box["x"] + box["width"] <= viewport["width"]
    assert box["y"] >= 0
    assert box["y"] + box["height"] <= viewport["height"]
    # Focus is inside, on the way out.
    expect(dialog.get_by_role("button", name="Close")).to_be_focused()
    assert page.url.endswith(PATH), "the page was left for the image file"


@pytest.mark.parametrize("way", ["button", "escape", "outside"])
def test_each_way_out_closes_it_and_gives_the_page_back(visit: Any, way: str) -> None:
    page = visit(PATH, width=390).page
    link = page.locator("[data-viewer-link]").first
    link.scroll_into_view_if_needed()
    scrolled = page.evaluate("scrollY")
    open_screen(page)
    dialog = page.locator("dialog[data-viewer]")
    # The wheel over the open screen never reaches the page under it.
    page.mouse.move(20, 300)
    page.mouse.wheel(0, 600)
    page.wait_for_timeout(100)
    if way == "button":
        dialog.get_by_role("button", name="Close").click()
    elif way == "escape":
        page.keyboard.press("Escape")
    else:
        viewport = page.viewport_size
        assert viewport
        page.mouse.click(8, viewport["height"] - 8)  # the corner: nothing of the dialog's own
    expect(dialog).not_to_have_attribute("open", "")
    expect(link).to_be_focused()
    assert page.evaluate("scrollY") == scrolled
    # The browser fires "close" a moment after the dialog loses "open": wait for its clean-up
    # rather than read once (it raced on CI).
    expect(dialog.locator("[data-viewer-image]")).not_to_have_attribute("src", re.compile(".+"))


def test_a_tap_on_the_image_or_its_caption_keeps_it_open(visit: Any) -> None:
    page = visit(PATH, width=1440).page
    open_screen(page)
    dialog = page.locator("dialog[data-viewer]")
    dialog.locator("[data-viewer-image]").click()
    dialog.locator("[data-viewer-caption]").click()
    expect(dialog).to_have_attribute("open", "")


def test_a_drag_from_the_image_to_the_edge_keeps_it_open(visit: Any) -> None:
    page = visit(PATH, width=1440).page
    open_screen(page)
    dialog = page.locator("dialog[data-viewer]")
    box = dialog.locator("[data-viewer-image]").bounding_box()
    assert box
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    page.mouse.move(8, 892)
    page.mouse.up()
    expect(dialog).to_have_attribute("open", "")


def test_it_never_stands_empty_while_or_if_the_full_file_fails(visit: Any) -> None:
    """The full-size files fail: the dialog opens at once on the thumbnail the page shows, with
    a real image, and keeps it."""
    page = visit(PATH, width=390).page
    # A file that is no image: it fails like a broken download, without a network error the
    # page's console check would count.
    page.route(
        "**/*-1440.*.webp",
        lambda route: route.fulfill(status=200, content_type="image/webp", body=b"not an image"),
    )
    link = page.locator("[data-viewer-link]").first
    link.scroll_into_view_if_needed()
    thumbnail = link.locator("img").evaluate("i => i.currentSrc")
    assert "-1440." not in thumbnail
    open_screen(page)
    image = page.locator("dialog[data-viewer] [data-viewer-image]")
    assert image.evaluate("i => i.src") == thumbnail
    page.wait_for_timeout(500)
    assert image.evaluate("i => i.src") == thumbnail
    assert image.evaluate("i => i.complete && i.naturalWidth > 0")


# A press on the image whose click lands on the dialog (other browsers do this for a drag from
# the image to the edge), then a press and click both on the dialog: only the second closes.
PRESS_INSIDE_RELEASE_OUTSIDE = """(dialog) => {
  const image = dialog.querySelector('[data-viewer-image]');
  image.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
  dialog.dispatchEvent(new MouseEvent('click', { bubbles: true }));
  const kept = dialog.open;
  dialog.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
  dialog.dispatchEvent(new MouseEvent('click', { bubbles: true }));
  return [kept, dialog.open];
}"""


def test_only_a_press_that_began_outside_closes_it(visit: Any) -> None:
    page = visit(PATH, width=390).page
    open_screen(page)
    kept, still_open = page.locator("dialog[data-viewer]").evaluate(PRESS_INSIDE_RELEASE_OUTSIDE)
    assert kept, "a press that began on the image closed the dialog"
    assert not still_open, "a press and release outside did not close it"


def test_its_name_is_short_and_the_caption_is_read_once(visit: Any) -> None:
    page = visit(PATH, width=390).page
    open_screen(page)
    expect(page.get_by_role("dialog", name="Screen, full size", exact=True)).to_be_visible()


@pytest.mark.parametrize(("width", "height"), [(844, 390), (320, 256)])
def test_on_a_short_screen_the_image_keeps_a_readable_height(
    visit: Any, width: int, height: int
) -> None:
    """A phone on its side, or 400% zoom: the image is at least 15rem tall where its width
    allows, and the dialog scrolls to its caption instead of shrinking it."""
    page = visit(PATH, width=width).page
    page.set_viewport_size({"width": width, "height": height})
    open_screen(page)
    dialog = page.locator("dialog[data-viewer]")
    box = dialog.locator("[data-viewer-image]").bounding_box()
    assert box
    # 15rem tall, or the full width at 16:10 where the width is the limit.
    assert box["height"] >= min(240, (width - 32) * 900 / 1440) - 1, box
    dialog.locator("[data-viewer-caption]").scroll_into_view_if_needed()
    expect(dialog.locator("[data-viewer-caption]")).to_be_in_viewport()
    assert page.evaluate("document.documentElement.scrollWidth") <= width


def test_the_open_dialog_has_no_axe_violation(visit: Any) -> None:
    page = visit(PATH, width=390).page
    open_screen(page)
    result = page.evaluate(RUN_AXE, TAGS)
    assert result["violations"] == [], summary(result["violations"])


def test_without_javascript_the_link_opens_the_image_file(visit: Any) -> None:
    page = visit(PATH, width=390, javascript=False).page
    link = page.locator("[data-viewer-link]").first
    href = link.get_attribute("href") or ""
    assert href.endswith(".webp")
    expect(page.locator("dialog[data-viewer]")).to_be_hidden()
    with page.expect_navigation():
        link.click()
    assert page.url.endswith(href)
