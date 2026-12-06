"""The experience timeline: bars placed from the facts' years, never by hand."""

from __future__ import annotations

import copy
import dataclasses
import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from django.test import Client

from apps.core import experience
from apps.core.facts import FactsError, Period, load_factbook, parse_factbook
from apps.core.page_copy import Entry, load_copy
from apps.core.tests.content import FACTS

ROOT = Path(__file__).resolve().parents[3]
EN_DASH = chr(0x2013)


def raw_facts() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(FACTS)
    return data


def with_period(period: Any, claim: str = "Worked there from 2012 to 2014.") -> dict[str, Any]:
    data = copy.deepcopy(raw_facts())
    data["facts"][0]["claim"] = claim
    data["facts"][0]["period"] = period
    return data


# --- the period field (ADR-0002 addendum) ---------------------------------------------------


def test_a_period_is_read_from_the_fact() -> None:
    book = parse_factbook(with_period({"from": 2012, "to": 2014}))
    assert book.facts[0].period == Period(2012, 2014)
    running = parse_factbook(with_period({"from": 2012, "to": "now"}, "Since 2012."))
    assert running.facts[0].period == Period(2012, None)


@pytest.mark.parametrize(
    ("period", "message"),
    [
        ({"from": 2013, "to": 2014}, "2013 is not in the claim"),
        ({"from": 2012, "to": 2015}, "2015 is not in the claim"),
        ({"from": 2014, "to": 2012}, "ends before it starts"),
        ({"from": "2012", "to": 2014}, "a year from"),
        ({"from": True, "to": 2014}, "a year from"),
        ({"from": 2012, "to": "later"}, "'to' (or 'now')"),
        ({"from": 2012, "to": 2014, "month": 5}, "unknown fields"),
        ([2012, 2014], "expected a mapping"),
        # A running period must say so: "since <from>" in the claim.
        ({"from": 2012, "to": "now"}, "says 'since 2012'"),
    ],
)
def test_a_period_that_disagrees_with_its_claim_is_refused(period: Any, message: str) -> None:
    with pytest.raises(FactsError, match=re.escape(message)):
        parse_factbook(with_period(period))


def test_a_year_must_be_written_as_a_year() -> None:
    """2012 inside 20120 is not the year 2012."""
    with pytest.raises(FactsError, match=re.escape("2012 is not in the claim")):
        parse_factbook(with_period({"from": 2012, "to": 2012}, "Worked there in 20120."))


def test_every_real_period_is_written_in_its_claim() -> None:
    """The loader checks it; this names the facts the timeline relies on."""
    dated = {f.id for f in load_factbook().facts if f.period is not None}
    assert {
        "career-x1-internship",
        "career-volvo",
        "education-bme-exchange",
        "career-electrolux",
        "education-cs50x",
        "quizlive-origin",
        "career-electrolux-internal-tools",
        "software-writing-code-since-2022",
    } <= dated


# --- spans ----------------------------------------------------------------------------------


def test_a_span_runs_from_the_first_year_to_the_last() -> None:
    span = experience.span([Period(2012, 2014)], "now")
    assert (span.start, span.end, span.years) == (2, 4, f"2012{EN_DASH}2014")


def test_a_single_year_fills_its_year_and_now_fills_the_track() -> None:
    single = experience.span([Period(2022, 2022)], "now")
    assert (single.start, single.end, single.years) == (12, 13, "2022")
    running = experience.span([Period(2016, None)], "now")
    assert (running.start, running.end, running.years) == (
        6,
        experience.COLUMNS + 1,
        f"2016{EN_DASH}now",
    )


def test_several_periods_make_one_span() -> None:
    span = experience.span([Period(2023, 2023), Period(2022, 2022)], "now")
    assert (span.start, span.end) == (12, 14)


def test_a_span_outside_the_track_is_refused() -> None:
    with pytest.raises(experience.TimelineError):
        experience.span([Period(2009, 2012)], "now")
    with pytest.raises(experience.TimelineError):
        experience.span([Period(2027, None)], "now")  # starts after the track ends
    last = experience.span([Period(2026, None)], "now")
    assert (last.start, last.end) == (experience.COLUMNS, experience.COLUMNS + 1)


# --- lanes ----------------------------------------------------------------------------------


class Text(str):
    """Stands in for a Rendered entry: the timeline only needs its text."""


def lane_copy(**keys: str) -> dict[str, Any]:
    c: dict[str, Any] = {"tl_now": Text("now"), "lane_product": Text("Product")}
    c.update({key: Text(value) for key, value in keys.items()})
    return c


def entries(**cites: str) -> dict[str, Entry]:
    return {key: Entry(key, "", (fact,)) for key, fact in cites.items()}


def dated_book(**periods: Period) -> Any:
    data = copy.deepcopy(raw_facts())
    template = data["facts"][0]
    data["facts"] = []
    data.pop("projects", None)  # a project's facts are gone with the list
    for fact_id, period in periods.items():
        claim = f"From {period.start} to {period.end}." if period.end else f"Since {period.start}."
        fact = dict(template, id=fact_id, claim=claim)
        fact["period"] = {"from": period.start, "to": period.end or "now"}
        data["facts"].append(fact)
    return parse_factbook(data)


def test_overlapping_bars_in_one_lane_are_refused() -> None:
    book = dated_book(a=Period(2011, 2013), b=Period(2012, 2014))
    c = lane_copy(tl_x1="X1", tl_volvo="Volvo")
    with pytest.raises(experience.TimelineError, match="overlaps"):
        experience.timeline(c, entries(tl_x1="a", tl_volvo="b", lane_product_note="a"), book)


def test_a_bar_without_a_dated_fact_is_refused() -> None:
    book = dated_book(a=Period(2011, 2012))
    data = copy.deepcopy(raw_facts())
    undated = parse_factbook(data).facts[0].id
    c = lane_copy(tl_x1="X1")
    with pytest.raises(experience.TimelineError, match="no fact with a period"):
        experience.timeline(c, entries(tl_x1=undated, lane_product_note="a"), book)


def test_a_bar_whose_words_may_not_be_shown_is_left_out() -> None:
    book = dated_book(a=Period(2011, 2012), b=Period(2012, 2014))
    c = lane_copy(tl_volvo="Volvo")  # tl_x1 cites a draft: the copy layer dropped it
    timeline = experience.timeline(c, entries(tl_x1="a", tl_volvo="b", lane_product_note="a"), book)
    assert timeline is not None
    assert [str(s.label) for s in timeline.lanes[0].segments] == ["Volvo"]


def test_no_word_for_now_means_no_timeline() -> None:
    book = dated_book(a=Period(2016, None))
    c = lane_copy(tl_electrolux="Electrolux")
    del c["tl_now"]
    assert experience.timeline(c, entries(tl_electrolux="a", lane_product_note="a"), book) is None


def test_the_ticks_fall_every_three_years() -> None:
    book = dated_book(a=Period(2011, 2012))
    timeline = experience.timeline(
        lane_copy(tl_x1="X1"), entries(tl_x1="a", lane_product_note="a"), book
    )
    assert timeline is not None
    assert timeline.ticks == ((2011, 1), (2014, 4), (2017, 7), (2020, 10), (2023, 13), (2026, 16))


# --- the real page --------------------------------------------------------------------------


def test_the_real_lanes_are_drawn_from_the_facts(client: Client) -> None:
    page = client.get("/").content.decode()
    section = page[
        page.index('id="experience"') : page.index("</section>", page.index('id="experience"'))
    ]
    bars = re.findall(r'class="tl-seg tl-seg-([a-z0-9]+) col-start-(\d+) col-end-(\d+)"', section)
    assert ("volvo", "2", "4") in bars
    assert ("electrolux", "6", "17") in bars
    # The software years: one continuous bar from 2022 to now (Antony, 2026-12-05).
    assert ("software", "12", "17") in bars
    assert [tone for tone, _, _ in bars].count("software") == 1
    assert f'development<span class="sr-only">, 2022{EN_DASH}now</span>' in section
    # Read out with their years, a running one with the word for "now".
    assert f'<span class="sr-only">, 2016{EN_DASH}now</span>' in section
    assert "style=" not in section


def experience_html(client: Client) -> str:
    page = client.get("/").content.decode()
    start = page.index('id="experience"')
    return page[start : page.index("</section>", start)]


def test_the_electrolux_bar_names_the_company_only(client: Client) -> None:
    """The bar runs from 2016, when he was an analyst: no current title on it (TRUTH)."""
    section = experience_html(client)
    bar = re.search(r'<li class="tl-seg tl-seg-electrolux[^"]*">(.*?)</li>', section)
    assert bar is not None
    text = re.sub(r"<[^>]+>", "", bar.group(1))
    assert text == f"Electrolux Group, 2016{EN_DASH}now"
    assert "tl-seg-label-always" in bar.group(1)


def test_the_exchange_is_read_out_as_an_exchange(client: Client) -> None:
    section = experience_html(client)
    bar = re.search(r'<li class="tl-seg tl-seg-bme[^"]*">(.*?)</li>', section)
    assert bar is not None
    assert '<span aria-hidden="true">BME</span><span class="sr-only">BME exchange</span>' in (
        bar.group(1)
    )


def test_each_lane_list_is_named_by_its_lane(client: Client) -> None:
    section = experience_html(client)
    named = re.findall(r'<ol class="tl-bars" role="list" aria-labelledby="([^"]+)"', section)
    assert len(named) == len(experience.LANES)
    for lane_id in named:
        assert f'id="{lane_id}"' in section


def test_a_draft_exchange_takes_its_logo_out_of_the_school_card() -> None:
    """The BME logo is a claim about the exchange, not decoration."""
    from django.template.loader import render_to_string
    from django.test import RequestFactory

    from apps.core import services

    real = load_factbook()
    book = dataclasses.replace(
        real,
        facts=tuple(
            dataclasses.replace(f, status="draft") if f.id == "education-bme-exchange" else f
            for f in real.facts
        ),
    )
    context = services.home_context(book, load_copy(book=book), show_drafts=False)
    html = render_to_string("core/home.html", context, request=RequestFactory().get("/"))
    start = html.index('id="experience"')
    section = html[start : html.index("</section>", start)]
    assert "bme.png" not in section
    assert "logo-tile-rule" not in section
    assert "ufpr.webp" in section  # the degree stays


def test_the_software_card_dates_the_coding_not_the_title(client: Client) -> None:
    """The label "2022 - now" above "Full-stack developer" read as a job since 2022."""
    section = experience_html(client)
    assert '<p class="exp-when">Writing code since 2022</p>' in section


def test_the_section_shows_no_draft(client: Client) -> None:
    """The QR code generator waits for its fact; the Yellow Belt is on the résumé only."""
    section = experience_html(client)
    for word in ("QR code", "Yellow Belt"):
        assert word not in section


def test_nutriapp_joins_the_software_card(client: Client) -> None:
    """Antony, 2026-12-05: nutriapp's word mark beside QuizLive's, and a sentence linking its
    case study; each lane's bars listed by years and name for a phone."""
    section = experience_html(client)
    assert '<span class="logo-tile-word">nutriapp</span>' in section
    assert '<a href="/work/nutriapp/" class="link">nutriapp</a>, a' in section
    assert "been building" in section
    key = re.findall(r'<p class="tl-key" aria-hidden="true">(.*?)</p>', section)
    assert len(key) == len(experience.LANES)
    assert key[1] == f"<span>2022{EN_DASH}now Software development</span>"


def test_nutriapp_leaves_experience_with_its_case_study(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """Like Home's panel: its case study not ready, no word mark and no sentence."""
    import yaml

    settings.FACTS_SHOW_DRAFTS = False
    raw = yaml.safe_load(Path(settings.FACTS_FILE).read_text(encoding="utf-8"))
    for fact in raw["facts"]:
        if fact["id"] == "nutriapp-problem":
            fact["status"] = "draft"
    target = tmp_path / "facts.yaml"
    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = target
    section = experience_html(client)
    assert "nutriapp" not in section
    assert "QuizLive" in section


def test_the_column_classes_are_generated() -> None:
    """Tailwind cannot see classes built in Python; input.css asks for every one."""
    css = (ROOT / "assets" / "css" / "input.css").read_text(encoding="utf-8")
    assert '@source inline("col-start-{1..17} col-end-{1..17}");' in css
    assert experience.COLUMNS + 1 == 17


def test_the_built_css_has_every_column_class() -> None:
    """The shipped stylesheet, not only the directive: scripts/check.py builds it before tests."""
    built = ROOT / "static" / "dist" / "site.css"
    if not built.exists():
        pytest.skip("static/dist/site.css is not built (npm run build:css)")
    css = re.sub(r"\s+", "", built.read_text(encoding="utf-8"))
    for line in range(1, experience.COLUMNS + 2):
        assert f".col-start-{line}{{grid-column-start:{line}}}" in css, line
        assert f".col-end-{line}{{grid-column-end:{line}}}" in css, line


def test_the_copy_cites_one_dated_fact_per_bar() -> None:
    copy_book = load_copy()
    home = copy_book.group("home")
    dated = {f.id for f in load_factbook().facts if f.period is not None}
    for lane in experience.LANES:
        for seg in lane.segments:
            cited = [ref for ref in home[seg.key].facts if ref in dated]
            assert len(cited) == 1, seg.key
