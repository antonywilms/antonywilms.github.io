"""The copy layer (ADR-0009): its rules, and the real copy against the page scripts."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import pytest
import yaml

from apps.core.availability import AvailabilityError, parse_availability
from apps.core.facts import load_factbook, parse_factbook
from apps.core.page_copy import (
    CopyError,
    Entry,
    Renderer,
    load_copy,
    parse_copy,
    parse_replay,
    typeset,
)
from apps.core.tests.content import FACTS, HOME_COPY, SITE_COPY

ROOT = Path(__file__).resolve().parents[3]
COPY_DIR = ROOT / "content" / "copy"
HOME_MD = ROOT / "docs" / "copy" / "home.md"
RSQUO, NBSP, EN_DASH = chr(0x2019), chr(0x00A0), chr(0x2013)

BOOK = parse_factbook(yaml.safe_load(FACTS))


def parse(home: str, site: str = SITE_COPY) -> Any:
    return parse_copy({"site.yaml": yaml.safe_load(site), "home.yaml": yaml.safe_load(home)}, BOOK)


def normalise(text: str) -> str:
    return " ".join(text.split())


# --- the real copy --------------------------------------------------------------------------


def test_the_real_copy_cites_only_real_facts() -> None:
    copy = load_copy(COPY_DIR, load_factbook(ROOT / "content" / "facts.yaml"))
    assert {"shared", "home"} <= set(copy.groups)
    assert copy.replay is not None


def test_copy_entries_appear_in_home_md() -> None:
    """Every sentence is quoted word for word from the fact-checked page script."""
    script = normalise(HOME_MD.read_text(encoding="utf-8"))
    copy = load_copy(COPY_DIR, load_factbook(ROOT / "content" / "facts.yaml"))
    for group in ("shared", "home"):
        for key, entry in copy.group(group).items():
            if entry.verbatim is None:
                assert entry.text in script, f"{group}.{key}: {entry.text!r} is not in home.md"


def test_a_one_digit_count_is_the_number_of_facts_it_cites() -> None:
    """Review round 2: the layer checks numbers of two or more digits; a count has one."""
    copy = load_copy(COPY_DIR, load_factbook(ROOT / "content" / "facts.yaml"))
    counts = {
        f"{group}.{key}": entry
        for group in ("shared", "home")
        for key, entry in copy.group(group).items()
        if entry.text.isdigit() and len(entry.text) == 1
    }
    assert set(counts) == {"home.stat_cs50_value"}  # a new count must be added here on purpose
    for name, entry in counts.items():
        assert int(entry.text) == len(set(entry.facts)), name
    # And each fact it counts is one Harvard certificate.
    approved = {
        fact.id: fact
        for fact in load_factbook(ROOT / "content" / "facts.yaml").visible_facts(show_drafts=False)
    }
    for fact_id in counts["home.stat_cs50_value"].facts:
        assert "cs50.harvard.edu/certificates/" in approved[fact_id].evidence.ref, fact_id


def test_replay_content_appears_in_home_md() -> None:
    script = normalise(HOME_MD.read_text(encoding="utf-8"))
    replay = load_copy(COPY_DIR, load_factbook(ROOT / "content" / "facts.yaml")).replay
    assert replay is not None
    assert replay["pin"] in script
    for name in replay["players"]:
        assert name in script
    for question in replay["questions"]:
        assert question["text"] in script
        for option in question["options"]:
            assert option in script
    log = replay["log"]
    first = replay["questions"][0]
    assert log["sent"].format(n=1, players=5, options=len(first["options"])) in script
    assert log["reveal"].format(answer=first["correct"]) in script


# --- parsing rules --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("entry", "message"),
    [
        ("{text: Hi., facts: [no-such-fact]}", "unknown fact id 'no-such-fact'"),
        ("{text: Hi., facts: []}", "non-empty list"),
        ("{text: Hi., facts: [ui, approved-fact]}", "'ui' cannot be combined"),
        ("{text: 'Up to {hours}.', facts: [ui]}", r"unknown placeholder \{hours\}"),
        ("{text: Hi., facts: [ui], note: x}", r"unknown fields \['note'\]"),
        ("{text: Hi., facts: [profile.age]}", "unknown profile field"),
        ("{text: Hi., facts: [projects.nope]}", "unknown project 'nope'"),
        ("{verbatim: profile.name, facts: [ui]}", "verbatim entry has no other fields"),
        ("{text: Someone else., facts: [profile.name]}", "does not say 'Test Person'"),
        ("{text: Hi., facts: [approved-fact], links: {Bye: fact:approved-fact}}", "exactly once"),
        ("{text: Hi., facts: [approved-fact], links: {Hi: fact:draft-fact}}", "does not cite"),
        ("{text: Hi., facts: [ui], links: {Hi: mailto:x}}", "fact:<id> or page:<name>"),
        ("42", "expected a mapping"),
        # Review round 1, F-2: a number is a claim; it must be a whole number of a cited fact.
        ("{text: Since 2019., facts: [approved-fact]}", "the number 2019"),
        ("{text: Wait 30 s., facts: [ui]}", "the number 30"),
        ("{text: 'Up to 16 hours.', facts: [profile.availability]}", "the number 16"),
        # Review round 1, F-3: a placeholder names a fact, so the sentence must cite it.
        ("{text: 'up to {weekly_hours} h', facts: [ui]}", "cite profile.availability"),
        ("{text: '({utc_offset})', facts: [profile.location]}", "cite profile.availability"),
        ("{text: '{location}', facts: [approved-fact]}", "cite profile.location"),
        # Review round 2, F-6: a bare string is interface text, under the same rules.
        ("'Based in {location}.'", "cite profile.location"),
        ("Since 2019.", "the number 2019"),
    ],
)
def test_a_broken_entry_is_refused(entry: str, message: str) -> None:
    with pytest.raises(CopyError, match=message):
        parse(f"home:\n  key: {entry}\n")


PROJECT_BOOK = parse_factbook(
    yaml.safe_load(
        FACTS.replace("Hidden claim text.", "Hidden claim text, since 2019.")
        + "projects:\n  - slug: demo\n    name: Demo\n    status: in-development\n"
        "    stack: [Python]\n    facts: [approved-fact, hidden-fact]\n"
    )
)


def test_a_project_backs_only_its_own_name_and_status() -> None:
    """Review round 2, F-7: a number from a hidden fact of the project is not backed."""
    home = {"home": {"key": {"text": "Demo, since 2019.", "facts": ["projects.demo"]}}}
    with pytest.raises(CopyError, match="the number 2019"):
        parse_copy({"home.yaml": home}, PROJECT_BOOK)


def test_a_number_backed_by_a_cited_fact_is_accepted() -> None:
    # "15" is a whole number of the synthetic profile.availability; a placeholder is not counted.
    entry = "{text: 'Up to 15 hours, {weekly_hours} h.', facts: [profile.availability]}"
    assert "key" in parse(f"home:\n  key: {entry}\n").group("home")


def test_interface_text_may_not_hold_a_digit() -> None:
    with pytest.raises(CopyError, match="may not hold a digit"):
        parse("interface:\n  page:\n    wait: Wait 3\n", site="shared: {}\n")


def test_a_group_defined_twice_is_refused() -> None:
    with pytest.raises(CopyError, match="defined twice"):
        parse("shared:\n  skip: Skip\n")


def test_load_copy_refuses_an_empty_folder(tmp_path: Path) -> None:
    with pytest.raises(CopyError, match="no copy files"):
        load_copy(tmp_path, BOOK)


def test_load_copy_reports_invalid_yaml(tmp_path: Path) -> None:
    (tmp_path / "home.yaml").write_text("home: [unclosed\n", encoding="utf-8")
    with pytest.raises(CopyError, match="invalid YAML"):
        load_copy(tmp_path, BOOK)


# --- replay ---------------------------------------------------------------------------------


@pytest.mark.parametrize(("prefix", "count"), [("ql", 3), ("nu", 4)])
def test_each_legend_item_cites_one_set_of_facts_in_both_halves(prefix: str, count: int) -> None:
    """Review round 2, TEST-1: a legend item's bold lead and its tail cite the same claim facts,
    so the two halves show or drop together and the item never cites only the UI."""
    home = load_copy().group("home")
    numbers = {key.split("_")[2] for key in home if key.startswith(f"{prefix}_legend_")}
    assert sorted(numbers, key=int) == [str(n) for n in range(1, count + 1)]
    for n in numbers:
        lead, tail = home[f"{prefix}_legend_{n}_lead"], home[f"{prefix}_legend_{n}_tail"]
        assert lead.facts == tail.facts, n
        assert "ui" not in lead.facts, n


def real_replay() -> dict[str, Any]:
    raw = yaml.safe_load((COPY_DIR / "home.yaml").read_text(encoding="utf-8"))
    return dict(raw["replay"])


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r.update(player_view="Nobody"), "player_view"),
        (lambda r: r.update(choices=["Django"]), "one choice per question"),
        (lambda r: r["answers"].update(Alex=["✓", "✓", "✗"]), "disagrees with the choice"),
        (lambda r: r["answers"].update(Lena=["?", "✓", "✗"]), "one mark"),
        (lambda r: r.update(leaderboards=r["leaderboards"][:2]), "one full leaderboard"),
        (lambda r: r.pop("pin"), "expected the keys"),
        (lambda r: r.update(log={"sent": "x"}), "replay.log"),
        # Review round 1, F-5: an empty game passed the check, then the Home crashed.
        (
            lambda r: r.update(
                questions=[], choices=[], leaderboards=[], answers={p: [] for p in r["players"]}
            ),
            "at least one question",
        ),
        # Review round 2, F-2: "700 pts" passed the check, then the Home crashed subtracting it.
        (lambda r: r["leaderboards"][0][2].__setitem__(1, "700 pts"), "whole numbers"),
        (lambda r: r["leaderboards"][1][0].__setitem__(1, "1.750"), "whole numbers"),
    ],
)
def test_an_inconsistent_replay_is_refused(change: Any, message: str) -> None:
    replay = yaml.safe_load(yaml.safe_dump(real_replay(), allow_unicode=True))
    change(replay)
    with pytest.raises(CopyError, match=message):
        parse_replay(replay)


@pytest.mark.parametrize(
    ("label", "value", "message"),
    [
        ("answered_of", None, "interface.replay.answered_of is missing"),
        ("seconds", "{n} s {total}", r"interface.replay.seconds: unknown field \{total\}"),
    ],
)
def test_the_replay_labels_it_formats_are_checked(
    label: str, value: str | None, message: str
) -> None:
    """Review round 2, AC-2: a missing label passed the check, then the Home crashed."""
    site = yaml.safe_load((COPY_DIR / "site.yaml").read_text(encoding="utf-8"))
    if value is None:
        del site["interface"]["replay"][label]
    else:
        site["interface"]["replay"][label] = value
    documents = {"site.yaml": site, "home.yaml": {"replay": real_replay()}}
    with pytest.raises(CopyError, match=message):
        parse_copy(documents, load_factbook(ROOT / "content" / "facts.yaml"))


def test_an_arrival_must_be_a_distinct_player() -> None:
    replay = yaml.safe_load(yaml.safe_dump(real_replay(), allow_unicode=True))
    replay["questions"][0]["arrivals"].append(["Priya", 9])
    with pytest.raises(CopyError, match="distinct player"):
        parse_replay(replay)


def test_a_choice_must_be_an_option() -> None:
    replay = yaml.safe_load(yaml.safe_dump(real_replay(), allow_unicode=True))
    replay["choices"][0] = "Flask"
    with pytest.raises(CopyError, match="must be options"):
        parse_replay(replay)


# --- rendering ------------------------------------------------------------------------------


def test_typeset_escapes_and_keeps_words_whole() -> None:
    html = str(typeset("Kofi's <real-time> app, 25 h"))
    assert html == f'Kofi{RSQUO}s &lt;<span class="nobr">real-time</span>&gt; app, 25{NBSP}h'


def test_links_skip_typography_and_wait_for_their_destination() -> None:
    copy = parse(
        "home:\n"
        "  line:\n"
        "    text: See real-time page and Approved proof.\n"
        "    facts: [approved-fact]\n"
        "    links: {real-time page: 'page:later', Approved: 'fact:approved-fact'}\n"
    )
    render = Renderer(book=BOOK, show_drafts=False)
    html = str(render.group(copy, "home")["line"])
    assert '<a href="https://evidence.example/approved" class="link">Approved</a>' in html
    assert '<span class="nobr">real-time</span> page' in html  # no destination yet: plain
    assert html.count("<a ") == 1


DRAFT_LINK_BOOK = parse_factbook(
    yaml.safe_load(
        FACTS.replace(
            'claim: Draft claim text.\n    evidence: {type: self, ref: "test"}',
            'claim: Draft claim text.\n    evidence: {type: link, ref: "https://evidence.example/d"}',
        )
    )
)


def test_a_draft_facts_evidence_is_never_a_link() -> None:
    """Review round 1, F-1: the preview shows the sentence, never the unapproved evidence."""
    copy = parse_copy(
        {
            "home.yaml": yaml.safe_load(
                "home:\n  line:\n    text: Draft proof.\n    facts: [draft-fact]\n"
                "    links: {Draft proof: 'fact:draft-fact'}\n"
            )
        },
        DRAFT_LINK_BOOK,
    )
    html = str(Renderer(book=DRAFT_LINK_BOOK, show_drafts=True).group(copy, "home")["line"])
    assert html == 'Draft proof. <span class="draft-badge">draft</span>'


@pytest.mark.parametrize(
    "url", ["https://", "https:///path", "https://exa mple.com/x", "https://user@/x"]
)
def test_evidence_without_a_host_is_never_a_link(url: str) -> None:
    """Review round 1, F-1: an https prefix alone is not a destination."""
    book = parse_factbook(yaml.safe_load(FACTS.replace("https://evidence.example/approved", url)))
    copy = parse_copy(
        {
            "home.yaml": yaml.safe_load(
                "home:\n  line:\n    text: Approved proof.\n    facts: [approved-fact]\n"
                "    links: {Approved proof: 'fact:approved-fact'}\n"
            )
        },
        book,
    )
    html = str(Renderer(book=book, show_drafts=False).group(copy, "home")["line"])
    assert html == "Approved proof."


def test_a_placeholder_without_a_value_is_an_error() -> None:
    render = Renderer(book=BOOK, show_drafts=False)
    entry = Entry(key="k", text="up to {weekly_hours} h")
    with pytest.raises(CopyError, match="has no value"):
        render.render(entry)


def test_the_synthetic_home_copy_parses() -> None:
    assert "skills_backend_chip_1" in parse(HOME_COPY).group("home")


# --- availability ---------------------------------------------------------------------------

AVAILABILITY = BOOK.profile.availability


def test_availability_parts_come_from_the_fact() -> None:
    parts = parse_availability(AVAILABILITY, "America/Sao_Paulo", dt.date(2026, 7, 15))
    assert parts.weekly_hours == 15
    assert parts.utc_offset == "UTC-3"
    assert parts.weekday_hours == f"18:00{EN_DASH}00:00"
    assert parts.saturday_hours == f"07:00{EN_DASH}12:00"


def test_availability_that_changes_shape_is_refused() -> None:
    with pytest.raises(AvailabilityError, match="changed shape"):
        parse_availability("Available most evenings.", "America/Sao_Paulo", dt.date(2026, 1, 1))


def test_availability_whose_offset_is_wrong_for_the_zone_is_refused() -> None:
    with pytest.raises(AvailabilityError, match="is not UTC-3"):
        parse_availability(AVAILABILITY, "Europe/Lisbon", dt.date(2026, 1, 1))
