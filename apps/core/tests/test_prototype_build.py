"""The guarantees of the V.5 prototype generator (docs/prototypes/visual-identity/build.py).

The generator renders the visual-identity prototypes through the site's own facts loader and
refuses to render anything the copy or the facts do not back. Each test checks one of those
refusals. Inputs that a test changes are temporary copies (``tmp_path``); the module's path
constants are pointed at them with ``monkeypatch``, so no tracked file is touched.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import importlib.util
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "docs" / "prototypes" / "visual-identity" / "build.py"
COPY = BUILD.parent / "copy.yaml"
HOME_MD = ROOT / "docs" / "copy" / "home.md"
DAY = dt.date(2026, 11, 17)


def d(text: str) -> str:
    """Write the en dash of the copy as "~" in this file (ruff flags the literal dash)."""
    return text.replace("~", chr(0x2013))


pytestmark = pytest.mark.skipif(
    not (ROOT / "static" / "dist" / "site.css").exists(),
    reason="needs the built CSS (npm run build:css)",
)


@pytest.fixture(scope="module")
def build() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("prototype_build", BUILD)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["prototype_build"] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    yield module
    sys.modules.pop("prototype_build", None)


def args(*, drafts: bool = False, day: dt.date = DAY) -> argparse.Namespace:
    return argparse.Namespace(drafts=drafts, check=False, date=day)


def mutated_copy(tmp_path: Path, old: str, new: str) -> Path:
    text = COPY.read_text(encoding="utf-8")
    assert old in text, f"test setup: {old!r} not in copy.yaml"
    target = tmp_path / "copy.yaml"
    target.write_text(text.replace(old, new, 1), encoding="utf-8")
    return target


def render(build: ModuleType, **kwargs: Any) -> dict[str, str]:
    files = build.render_all(args(**kwargs))
    return {f"{path.parent.name}/{path.name}": text for path, text in files.items()}


def env(build: ModuleType, facts: dict[str, Any]) -> Any:
    return build.Env(
        facts=facts,
        sources={},
        drafts=False,
        year=2026,
        us_hours={},
        draft_label="draft",
        placeholder_label="not set",
        page_links={},
    )


# --------------------------------------------------------------------- facts and copy


def test_the_committed_copy_builds(build: ModuleType) -> None:
    pages = render(build)
    assert "a-drawing-sheet/index.html" in pages
    assert "Antony Wilms" in pages["a-drawing-sheet/index.html"]


def test_a_draft_fact_hides_the_sentence_unless_drafts_are_on(
    build: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    copy = mutated_copy(
        tmp_path,
        "      facts: [quizlive-role]\n",
        "      facts: [quizlive-role, nutriapp-role]\n",
    )
    monkeypatch.setattr(build, "COPY_FILE", copy)
    hidden = render(build)["a-drawing-sheet/work-quizlive.html"]
    assert "my own project" not in hidden
    shown = render(build, drafts=True)["a-drawing-sheet/work-quizlive.html"]
    assert "my own project" in shown
    assert "my own project, built without the 2023 partner" in shown
    assert 'class="draft-badge"' in shown


def test_a_sentence_not_in_the_page_scripts_is_refused(
    build: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    copy = mutated_copy(tmp_path, "polled the server every\n        second.", "polled twice.")
    monkeypatch.setattr(build, "COPY_FILE", copy)
    with pytest.raises(build.BuildError, match="not found word for word"):
        render(build)


def test_an_unknown_fact_id_is_refused(
    build: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    copy = mutated_copy(tmp_path, "facts: [quizlive-origin, quizlive-rebuild]", "facts: [no-such]")
    monkeypatch.setattr(build, "COPY_FILE", copy)
    with pytest.raises(build.BuildError, match="unknown fact id 'no-such'"):
        render(build)


def test_a_number_must_be_a_whole_number_of_a_cited_fact(build: ModuleType) -> None:
    facts = {"fact": build.Resolved("Product development since 2011.", (), "approved")}
    build.check_numbers("Since 2011.", ["fact"], env(build, facts), "entry")
    with pytest.raises(build.BuildError, match="2012"):
        build.check_numbers("Since 2012.", ["fact"], env(build, facts), "entry")
    # "20" is inside "2011" but is not a number of the fact.
    with pytest.raises(build.BuildError, match="the number 20 "):
        build.check_numbers("Up to 20 hours.", ["fact"], env(build, facts), "entry")


def test_interface_text_may_not_hold_a_number(build: ModuleType) -> None:
    with pytest.raises(build.BuildError, match="interface text may not hold a digit"):
        build.load_interface({"replay": {"waiting": "Waiting 3"}})


def test_a_copy_source_outside_the_page_scripts_is_refused(build: ModuleType) -> None:
    assert build.source_path("docs/copy/home.md", "s") == HOME_MD.resolve()
    with pytest.raises(build.BuildError, match="not a page script"):
        build.source_path("README.md", "s")
    with pytest.raises(build.BuildError, match="not a page script"):
        build.source_path("docs/copy/../../CLAUDE.md", "s")


def test_a_missing_or_hidden_entry_is_named(build: ModuleType) -> None:
    with pytest.raises(build.BuildError, match=r"entries\.home\.availability"):
        build.required_entry(build.Copy(), "home", "availability")


def test_a_stray_brace_in_a_label_names_the_key(build: ModuleType) -> None:
    assert build.label({"seconds": "{n} s"}, "seconds", n=3) == "3 s"
    with pytest.raises(build.BuildError, match="'waiting'"):
        build.label({"waiting": "Waiting {"}, "waiting")
    with pytest.raises(build.BuildError, match="'missing'"):
        build.label({}, "missing")


# --------------------------------------------------------------------- availability


AVAILABILITY = d(
    "Available for remote contract work Monday to Friday, 18:00~00:00 "
    "Brasília time (UTC-3), up to 20 hours a week."
)


@pytest.mark.parametrize(
    ("day", "eastern", "pacific"),
    [
        (dt.date(2026, 3, 7), d("4~10 pm"), d("1~7 pm")),  # US standard time
        (dt.date(2026, 3, 9), d("5~11 pm"), d("2~8 pm")),  # after 8 March 2026
        (dt.date(2026, 10, 31), d("5~11 pm"), d("2~8 pm")),  # US daylight time
        (dt.date(2026, 11, 2), d("4~10 pm"), d("1~7 pm")),  # after 1 November 2026
    ],
)
def test_us_hours_follow_us_daylight_time_while_brasilia_stays_fixed(
    build: ModuleType, day: dt.date, eastern: str, pacific: str
) -> None:
    hours, expected = build.us_hours(AVAILABILITY, "America/Sao_Paulo", day)
    assert hours == {"us_eastern_hours": eastern, "us_pacific_hours": pacific}
    assert expected == d("18:00~00:00|UTC-3|up to 20 h")


def test_us_hours_wrap_past_midnight(build: ModuleType) -> None:
    # 00:00 is the next day in Brasilia: the span ends at night in the US, not in the morning.
    late = AVAILABILITY.replace("18:00", "22:00")
    hours, _ = build.us_hours(late, "America/Sao_Paulo", dt.date(2026, 1, 15))
    assert hours["us_eastern_hours"] == d("8~10 pm")
    early = build.dt.datetime(2026, 1, 15, 21, tzinfo=build.ZoneInfo("America/Sao_Paulo"))
    after = build.dt.datetime(2026, 1, 16, 2, tzinfo=build.ZoneInfo("America/Sao_Paulo"))
    assert build.clock_span(early, after, "America/New_York") == d("7 pm~12 am")


def test_availability_that_changes_shape_or_hours_is_refused(build: ModuleType) -> None:
    with pytest.raises(build.BuildError, match="changed shape"):
        build.us_hours("Available on weekday evenings.", "America/Sao_Paulo", DAY)
    with pytest.raises(build.BuildError, match="up to 20 h"):
        build.check_availability_line(
            d("Mon~Fri, 18:00~00:00 Brasília (UTC-3) · up to 25 h a week"),
            d("18:00~00:00|UTC-3|up to 20 h"),
        )


# --------------------------------------------------------------------- replay


def replay_data() -> tuple[dict[str, Any], str]:
    raw = yaml.safe_load(COPY.read_text(encoding="utf-8"))["replay"]
    home = " ".join(HOME_MD.read_text(encoding="utf-8").split())
    return raw, home


def test_the_replay_loads_from_home_md(build: ModuleType) -> None:
    raw, home = replay_data()
    replay = build.load_replay(raw, home)
    assert replay.players == ("Ines", "Tomas", "Priya", "Kofi", "Lena")


def test_a_replay_value_not_in_home_md_is_refused(build: ModuleType) -> None:
    raw, home = replay_data()
    raw["questions"][0]["text"] = "What is the capital of Australia?"
    with pytest.raises(build.BuildError, match=r"not in home\.md"):
        build.load_replay(raw, home)


def test_one_scoring_rule_for_the_whole_game(build: ModuleType) -> None:
    raw, home = replay_data()
    # Kofi answers question 1 right in 5 s for 700 points, but Ines earns 750 for a right
    # answer in 5 s on question 3: two prices for the same time.
    raw["questions"][0]["arrivals"] = [["Priya", 2], ["Tomas", 3], ["Kofi", 5], ["Ines", 8]]
    with pytest.raises(build.BuildError, match="5 s earns 700 elsewhere"):
        build.load_replay(raw, home)


# --------------------------------------------------------------------- templates and output


def test_literal_text_in_a_template_is_refused(build: ModuleType, tmp_path: Path) -> None:
    good = tmp_path / "good.html"
    good.write_text('<p class="x" data-ql="log-scroll">{{ c.home.h1 }}</p>', encoding="utf-8")
    build.lint_template(good)
    for body, what in [
        ("<p>{{ c.home.h1 }} and more</p>", "literal text in a template"),
        ('<a aria-label="Open the menu" href="/">{{ x }}</a>', "aria-label"),
        ('<p data-note="A sentence here">{{ x }}</p>', "data-note"),
        ('<input type="radio" value="Light theme">', "value"),
    ]:
        bad = tmp_path / "bad.html"
        bad.write_text(body, encoding="utf-8")
        with pytest.raises(build.BuildError, match=what):
            build.lint_template(bad)


@pytest.mark.parametrize(
    ("html", "message"),
    [
        ('<p style="color: red">x</p>', "inline style"),
        ("<script>alert(1)</script>", "inline script"),
        ('<script src="https://cdn.example.com/x.js"></script>', "another origin"),
        ('<link rel="stylesheet" href="https://fonts.example.com/a.css">', "another origin"),
        ('<a href="#">Email me</a>', 'a link to "#"'),
        ("<p>nutriapp</p>", "nutriapp appears without --drafts"),
    ],
)
def test_unsafe_or_unbacked_output_is_refused(build: ModuleType, html: str, message: str) -> None:
    copy = build.Copy(required={"shared": [], "home": []})
    with pytest.raises(build.BuildError, match=message):
        build.check_output(html, "page", copy, "home", False, "")


def test_nutriapp_is_allowed_only_with_drafts(build: ModuleType) -> None:
    copy = build.Copy(required={"shared": [], "home": []})
    build.check_output("<p>nutriapp</p>", "page", copy, "home", True, "")


def test_rendered_pages_have_no_dead_links_and_honest_marks(build: ModuleType) -> None:
    pages = render(build)
    for name, html in pages.items():
        if not name.endswith(".html"):
            continue
        assert 'href="#"' not in html
        # Undecided destinations are unavailable placeholders, not links.
        assert 'data-placeholder="contact_email"' in html
        assert 'aria-disabled="true"' in html
        # Final state (question 3): one right option per list; Kofi's own answer (GitHub) is
        # wrong, so his phone marks two different options.
        host = html.split('data-ql-options="host"', 1)[1].split("</ol>", 1)[0]
        assert host.count('data-ql="mark-correct"') == 1
        assert 'data-ql="mark-mine"' not in host
        player = html.split('data-ql-options="player"', 1)[1].split("</ol>", 1)[0]
        options = player.split("</li>")
        assert next(o for o in options if 'data-ql="mark-correct"' in o).count("PostgreSQL") == 1
        assert next(o for o in options if 'data-ql="mark-mine"' in o).count("GitHub") == 1


def test_round_two_copy_renders_only_in_the_combined_direction(build: ModuleType) -> None:
    pages = render(build)
    combined = pages["combined/index.html"]
    # The portrait (explicit size, empty alt: the name is the <h1> beside it), the CS50 row
    # with its placeholder link.
    assert 'class="hero-photo"' in combined
    assert 'width="192" height="192" alt="" decoding="async"' in combined
    assert "CS50 final projects" in combined
    assert 'data-placeholder="cs50_page"' in combined
    # The A, B and C pages stay the round-1 record.
    for slug in ("a-drawing-sheet", "b-product-console", "c-editorial"):
        for page in ("index.html", "work-quizlive.html"):
            html = pages[f"{slug}/{page}"]
            assert "hero-photo" not in html
            assert "CS50 final projects" not in html
            assert "device-laptop" not in html
        assert '<p data-headline="a">' in pages[f"{slug}/index.html"]


def test_a_direction_names_its_default_headline_and_device_frames(
    build: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    pages = render(build)
    assert '<p data-headline="a">' in pages["combined/index.html"]
    combined_b = dataclasses.replace(build.DIRECTIONS[0], headline="b")
    monkeypatch.setattr(build, "DIRECTIONS", (combined_b,))
    variant_b = render(build)["combined/index.html"]
    assert '<p data-headline="a" hidden>' in variant_b
    assert '<p data-headline="b">' in variant_b
    for page in ("index.html", "work-quizlive.html"):
        html = pages[f"combined/{page}"]
        assert html.count('class="device device-laptop"') == 1
        assert html.count('class="device device-phone"') == 1


def test_an_unknown_default_headline_is_refused(build: ModuleType) -> None:
    with pytest.raises(build.BuildError, match="unknown headline variant 'd'"):
        build.Direction(
            "odd", "O", "a", annotate=False, title_block=False, status_chip=False, headline="d"
        )


def test_a_round_two_entry_must_render_where_its_group_is_required(build: ModuleType) -> None:
    copy = build.Copy(required={"shared": [], "home": [], "home_round2": ["CS50 final projects"]})
    build.check_output("<p>home</p>", "page", copy, "home", False, "")
    with pytest.raises(build.BuildError, match="copy entry not rendered"):
        build.check_output(
            "<p>home</p>", "page", copy, "home", False, "", extra_groups=("home_round2",)
        )


def test_round_two_copy_is_required_from_round_two_directions_only(
    build: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A round-2 sentence that no template renders: the build must refuse the combined
    # direction, which must render its round-2 group in full, and accept A, B and C, which
    # must not be held to it.
    copy = mutated_copy(
        tmp_path,
        "  home_round2:\n",
        "  home_round2:\n"
        "    unrendered:\n"
        "      text: The course names and years are not repeated here\n"
        "      facts: [ui]\n"
        "      source: home\n",
    )
    monkeypatch.setattr(build, "COPY_FILE", copy)
    with pytest.raises(build.BuildError, match=r"combined/index\.html: copy entry not rendered"):
        render(build)
    round_one = tuple(d for d in build.DIRECTIONS if not d.round2)
    assert len(round_one) == 3
    monkeypatch.setattr(build, "DIRECTIONS", round_one)
    pages = render(build)
    assert "a-drawing-sheet/index.html" in pages
    assert "combined/index.html" not in pages


def test_the_phone_follows_a_player_whose_choices_match_the_answers(build: ModuleType) -> None:
    raw, home = replay_data()
    replay = build.load_replay(raw, home)
    assert replay.player_view == "Kofi"
    assert replay.choices == ("Django", "Python", "GitHub")
    for choices, message in [
        (["Django", "Python", "Ruby"], "not an option of question 3"),
        (["React", "Python", "GitHub"], "question 1 is marked"),
        (["Django", "JavaScript", "GitHub"], "question 2 is marked"),
        (["Django", "Python"], "one choice per question"),
    ]:
        raw, home = replay_data()
        raw["choices"] = choices
        # Bypass the home.md lookup to reach the consistency check.
        home = home.replace('choices: Q1 "Django", Q2 "Python", Q3 "GitHub".', "")
        home += " choices: " + ", ".join(f'Q{n} "{c}"' for n, c in enumerate(choices, 1)) + "."
        with pytest.raises(build.BuildError, match=message):
            build.load_replay(raw, home)
    raw, home = replay_data()
    raw["choices"] = ["Django", "Java", "GitHub"]
    with pytest.raises(build.BuildError, match=r"replay choices: not in home\.md"):
        build.load_replay(raw, home)


def replay_states(pages: dict[str, str]) -> list[dict[str, Any]]:
    script = pages["assets/replay-data.js"]
    body = script.split("window.QL_REPLAY = ", 1)[1].rstrip().removesuffix(";")
    states: list[dict[str, Any]] = json.loads(body)["snapshots"]
    return states


def revealed(states: list[dict[str, Any]], question: int) -> dict[str, Any]:
    return next(s for s in states if s["q"] == question and any(o["correct"] for o in s["options"]))


def test_the_players_choice_and_the_right_answer_are_marked_apart(
    build: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    states = replay_states(render(build))
    # Question 1: Kofi chose the right answer, so one option carries both marks.
    q1 = revealed(states, 0)
    both = [o["text"] for o in q1["options"] if o["correct"] and o["mine"]]
    assert both == ["Django"]
    assert "outcome-correct" in q1["player"]["status"]["cls"]
    # Question 2: his choice and the right answer are different options.
    q2 = revealed(states, 1)
    assert [o["text"] for o in q2["options"] if o["mine"]] == ["Python"]
    assert [o["text"] for o in q2["options"] if o["correct"]] == ["JavaScript"]
    assert "outcome-incorrect" in q2["player"]["status"]["cls"]
    # Before the reveal no option is marked correct, on any screen.
    for state in states:
        if state["status"]["cls"] == build.OUTCOME["pending"]:
            assert not any(o["correct"] for o in state["options"])
    # The server-rendered state shows both marks on one option when both apply.
    real = build.snapshots

    def ending_on_question_one(*a: Any) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = real(*a)
        return [*out, revealed(out, 0)]

    monkeypatch.setattr(build, "snapshots", ending_on_question_one)
    html = render(build)["combined/index.html"]
    player = html.split('data-ql-options="player"', 1)[1].split("</ol>", 1)[0]
    django = next(o for o in player.split("</li>") if "Django" in o)
    assert 'data-ql="mark-correct"' in django
    assert 'data-ql="mark-mine"' in django


def test_direction_flags_are_keyword_only(build: ModuleType) -> None:
    with pytest.raises(TypeError):
        build.Direction("odd", "O", "a", False, False, False)


def test_a_placeholder_name_may_hold_digits_after_a_letter(build: ModuleType) -> None:
    assert build.PLACEHOLDER.findall("Read {cs50_page} or {current_year}") == [
        "cs50_page",
        "current_year",
    ]
    assert build.PLACEHOLDER.findall("in {2023}") == []


# --------------------------------------------------------------------- staleness


def test_site_css_staleness_is_judged_by_content(build: ModuleType) -> None:
    source = "@theme static { --color-ink: oklch(0.25 0.018 255); }"
    source += (
        " @media (prefers-color-scheme: dark) { :root { --color-ink: oklch(0.93 0.012 85); } }"
    )
    built = "@layer theme{:root,:host{--color-ink:oklch(25% .018 255)}}"
    built += "@media (prefers-color-scheme:dark){:root{--color-ink:oklch(93% .012 85)}}"
    build.check_tokens(source, built)
    with pytest.raises(build.BuildError, match="--color-ink"):
        build.check_tokens(source, built.replace("25%", "30%"))


def test_check_mode_reports_fresh_stale_and_missing_files(
    build: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(build, "OUT", tmp_path)
    monkeypatch.setattr(build, "BUILD_INFO", tmp_path / "build-info.json")
    # A summer build: --check must reuse its date, or the US hours would differ today.
    assert build.main(["--date", "2026-07-15"]) == 0
    assert '"2026-07-15"' in (tmp_path / "build-info.json").read_text(encoding="utf-8")
    assert build.main(["--check"]) == 0
    page = tmp_path / "a-drawing-sheet" / "index.html"
    page.write_text(page.read_text(encoding="utf-8") + "<!-- edited -->", encoding="utf-8")
    assert build.main(["--check"]) == 1
    page.unlink()
    assert build.main(["--check"]) == 1


def test_errors_are_reported_not_raised(
    build: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    broken = tmp_path / "copy.yaml"
    broken.write_text("entries: [unclosed", encoding="utf-8")
    monkeypatch.setattr(build, "COPY_FILE", broken)
    monkeypatch.setattr(build, "OUT", tmp_path)
    assert build.main(["--date", "2026-11-17"]) == 1
    assert capsys.readouterr().err.startswith("build.py: ")
