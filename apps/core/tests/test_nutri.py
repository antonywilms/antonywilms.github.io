"""The nutriapp panel and its replay (V.7 item 6b; plan T1, T2, X1).

Every nutriapp fact is a draft until the business partner agrees (D7). The panel is drawn only
beside QuizLive's, and its replay only where every fact it names may be shown.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from django.test import Client
from django.urls import reverse

from apps.core import replay as engine
from apps.core.facts import load_factbook
from apps.core.page_copy import CopyError, load_copy, parse_nutri_replay, typeset_plain

# nutriapp shows from the real facts only with nutriapp-problem (apps/conftest.py, item 7d).
pytestmark = pytest.mark.usefixtures("nutriapp_problem_placeholder")

ROOT = Path(__file__).resolve().parents[3]
FACTS_FILE = ROOT / "content" / "facts.yaml"
COPY_DIR = ROOT / "content" / "copy"
NUTRI_FACTS = {
    "nutriapp-what",
    "nutriapp-ai",
    "nutriapp-role",
    "nutriapp-transcription",
    "nutriapp-ai-sources",
    "nutriapp-dose-flag",
    "nutriapp-meal-plan-totals",
    "nutriapp-agenda",
}


def home(client: Client) -> str:
    response = client.get(reverse("home"))
    assert response.status_code == 200
    return response.content.decode()


def stage_of(page: str) -> str:
    start = page.index('data-replay="nutri"')
    return page[start : page.index("</script>", start)]


def facts_with(tmp_path: Path, settings: Any, **changes: dict[str, Any]) -> None:
    """The real facts, with some nutriapp facts changed (``nutriapp_ai={"status": ...}``)."""
    # settings.FACTS_FILE: the real facts, or apps/conftest.py's copy with nutriapp-problem.
    raw = yaml.safe_load(Path(settings.FACTS_FILE).read_text(encoding="utf-8"))
    wanted = {key.replace("_", "-"): value for key, value in changes.items()}
    for fact in raw["facts"]:
        fact.update(wanted.get(fact["id"], {}))
    target = tmp_path / "facts.yaml"
    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = target


def real_nutri() -> tuple[dict[str, Any], dict[str, str]]:
    copy = load_copy(COPY_DIR, load_factbook(FACTS_FILE))
    assert copy.nutri is not None
    return dict(copy.nutri), dict(copy.interface["nutri"])


# --- where the panel shows -----------------------------------------------------------------


def test_the_replay_names_every_nutriapp_fact() -> None:
    """A new nutriapp fact must be weighed on purpose: the replay may show what it says. The
    project's other facts are the case study's (item 7d), which the replay does not show."""
    nutri, _ = real_nutri()
    project = next(p for p in load_factbook(FACTS_FILE).projects if p.slug == "nutriapp")
    assert set(nutri["facts"]) == NUTRI_FACTS
    assert {f.id for f in project.facts} >= NUTRI_FACTS


def test_production_draws_no_nutriapp_panel_data_or_names_while_a_required_fact_is_a_draft(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    facts_with(tmp_path, settings, nutriapp_problem={"status": "draft"})
    settings.FACTS_SHOW_DRAFTS = False
    page = home(client)
    for absent in ('data-replay="nutri"', "nu-replay-data", "project-nutriapp", "Emma R."):
        assert absent not in page, absent


def test_an_approved_title_does_not_let_the_replay_through(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """Plan T1: the title's fact approved, the others drafts."""
    drafts = {f.replace("-", "_"): {"status": "draft"} for f in NUTRI_FACTS if f != "nutriapp-ai"}
    facts_with(tmp_path, settings, **drafts)
    settings.FACTS_SHOW_DRAFTS = False
    page = home(client)
    assert "project-nutriapp" not in page
    assert "nu-replay-data" not in page
    assert "Two products" not in page


def test_a_private_replay_fact_hides_the_replay_even_in_preview(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """A fact only the replay needs takes the stage and its JSON, not the panel (item 7d)."""
    facts_with(tmp_path, settings, nutriapp_agenda={"public": False})
    settings.FACTS_SHOW_DRAFTS = True
    page = home(client)
    assert "project-nutriapp" in page
    assert 'data-replay="nutri"' not in page
    assert "nu-replay-data" not in page
    assert "Emma R." not in page


def test_a_private_required_fact_hides_the_panel_even_in_preview(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    facts_with(tmp_path, settings, nutriapp_role={"public": False})
    settings.FACTS_SHOW_DRAFTS = True
    page = home(client)
    assert "project-nutriapp" not in page
    assert "Emma R." not in page


def test_once_every_fact_is_approved_the_panel_shows_without_badges(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    """What the partner's agreement (D7) will look like: two panels, no draft badge on them."""
    approved = {fact.replace("-", "_"): {"status": "approved"} for fact in NUTRI_FACTS}
    # The case study's own required fact too (item 7d): nutriapp shows once its page may exist.
    facts_with(tmp_path, settings, nutriapp_problem={"status": "approved"}, **approved)
    settings.FACTS_SHOW_DRAFTS = False
    page = home(client)
    assert "Two products I built end to end." in page
    panel = page[page.index('id="project-nutriapp"') : page.index('id="project-quizlive"')]
    assert "draft-badge" not in panel
    assert "Emma R." in panel


def test_nutriapp_comes_first_and_approved_shows_no_badge(client: Client, settings: Any) -> None:
    """Since the partner agreed (2026-12-02) every nutriapp fact is approved: no draft badge."""
    settings.FACTS_SHOW_DRAFTS = True
    page = home(client)
    assert page.index('id="project-nutriapp"') < page.index('id="project-quizlive"')
    panel = page[page.index('id="project-nutriapp"') : page.index('id="project-quizlive"')]
    assert "draft-badge" not in panel
    # Two JSON blocks, one script, the hooks the engine shares.
    blocks = re.findall(r'<script id="(\w+-replay-data)" type="application/json">', page)
    assert blocks == ["nu-replay-data", "ql-replay-data"]
    assert re.findall(r"<script(?! id=\"\w+-replay-data\")[^>]*>", page) == [
        '<script src="/static/js/replay.js" defer>'
    ]
    assert page.count("data-replay-controls") == 2
    assert page.count("data-replay-live") == 2


# --- the server-rendered final state --------------------------------------------------------


def test_the_server_renders_the_last_state(client: Client, settings: Any) -> None:
    """Without script the page shows the final state: every element, the draft approved and
    the plan's totals; the JSON's last state is the same one."""
    settings.FACTS_SHOW_DRAFTS = True
    stage = stage_of(home(client))
    data = json.loads(stage[stage.index('type="application/json">') + 24 :])
    last = data["snapshots"][-1]
    steps = [int(n) for n in re.findall(r'data-nu-step="(\d+)"', stage)]
    assert max(steps) == last["step"]
    assert "is-later" not in stage
    assert "Approved by the nutritionist · saved" in stage
    assert last["approved"]
    assert not last["recording"]
    for total in last["totals"].values():
        assert total in stage
    assert "Invented patient and data" in stage


def test_the_stage_holds_no_button_without_the_script(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    assert "<button" not in stage_of(home(client))


def test_each_answer_shows_its_whole_source_sentence(client: Client, settings: Any) -> None:
    """nutriapp-ai-sources: the exact sentence of the transcript, quoted whole."""
    settings.FACTS_SHOW_DRAFTS = True
    stage = stage_of(home(client))
    nutri, labels = real_nutri()
    final = engine.nutri_final(nutri, labels)
    lines = [line["text"] for line in nutri["lines"]]
    for field in final["fields"]:
        assert field["quote"] == lines[field["source"] - 1]
        assert f"“{field['quote']}”</p>" in stage
    assert final["fields"][1]["dose"]
    assert "Medication or dose · check" in stage


def test_the_totals_are_the_sum_of_the_foods() -> None:
    """nutriapp-meal-plan-totals: energy and the three macronutrients, summed after each food."""
    nutri, labels = real_nutri()
    states = engine.nutri_states(nutri, labels, finished="")
    foods = nutri["foods"]
    units = {"energy": ("kcal", "kcal"), "protein": ("protein", "g")}
    units |= {"carbs": ("carbs", "g"), "fat": ("fat", "g")}
    added = [s["totals"] for s in states if s["step"] in food_steps(nutri)]
    assert len(added) == len(foods)
    for n, totals in enumerate(added, 1):
        for total, (key, unit) in units.items():
            assert totals[total] == f"{sum(food[key] for food in foods[:n]):,} {unit}", (n, total)
    # Before the first food there is no total yet: a dash, never a zero (recruiter review,
    # 2026-12-04: "0 kcal" read as a page that had not loaded). The narration never says it.
    none = dict.fromkeys(("energy", "protein", "carbs", "fat"), "—")
    before = [s for s in states if s["step"] < min(food_steps(nutri))]
    assert before
    assert all(s["totals"] == none for s in before)
    assert not any("—" in s["say"] for s in states)


def food_steps(nutri: dict[str, Any]) -> set[int]:
    final = engine.nutri_final(nutri, dict(real_nutri()[1]))
    return {food["step"] for food in final["foods"]}


def test_the_plan_shows_every_total(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    stage = stage_of(home(client))
    for key in ("energy", "protein", "carbs", "fat"):
        assert f'data-nu="{key}"' in stage, key


def test_one_state_per_moment_and_a_clock_that_never_goes_back() -> None:
    nutri, labels = real_nutri()
    states = engine.nutri_states(nutri, labels, finished="Replay finished.")
    # recording, stopped (the transcript asked for), review, approved: one moment each.
    count = 4 + len(nutri["lines"]) + len(nutri["fields"]) + len(nutri["foods"])
    assert len(states) == count + len(nutri["agenda"])
    assert [s["step"] for s in states] == list(range(len(states)))
    assert [s["t"] for s in states] == sorted({s["t"] for s in states})
    recs = [s["rec"] for s in states]
    assert recs == sorted(recs)
    # The live region speaks while playing only for the approval and the end.
    spoken = [s["announce"] for s in states if s["announce"]]
    assert spoken == [labels["say_approved"], f"{states[-1]['say']} Replay finished."]


def test_the_recording_stops_and_the_transcript_is_asked_for_before_any_line(
    client: Client, settings: Any
) -> None:
    """Review 7d-1 TEST-1: what a reader sees in the first three moments. Recording, with no
    request and no line; then stopped, with the request shown and the lines still hidden; then
    the first line. Fails on the old order (lines while recording) and without the label."""
    settings.FACTS_SHOW_DRAFTS = True
    nutri, labels = real_nutri()
    states = engine.nutri_states(nutri, labels, finished="")
    assert [s["recording"] for s in states[:3]] == [True, False, False]

    stage = stage_of(home(client))
    request = re.search(r'<p class="nu-requested" data-nu-step="(\d+)">([^<]+)</p>', stage)
    assert request, "the transcript request is not on the stage"
    assert request.group(2) == labels["requested"]
    line_steps = [int(n) for n in re.findall(r'class="nu-line[^"]*" data-nu-step="(\d+)"', stage)]
    assert int(request.group(1)) == 1
    assert min(line_steps) == 2


def test_the_last_step_names_the_last_appointment_then_the_end() -> None:
    """Round 1, AC-11: Step onto the last moment says Sofia's appointment, then "finished"."""
    nutri, labels = real_nutri()
    last = engine.nutri_states(nutri, labels, finished="Replay finished.")[-1]
    assert last["announce"].startswith(last["say"])
    assert nutri["agenda"][-1]["name"] in last["announce"]
    assert last["announce"].endswith("Replay finished.")


def test_the_agenda_tags_are_independent() -> None:
    """nutriapp-agenda: confirmed, reminded and online can hold together."""
    nutri, labels = real_nutri()
    final = engine.nutri_final(nutri, labels)
    tags = [[tag["key"] for tag in slot["tags"]] for slot in final["agenda"]]
    assert tags == [["confirmed", "reminder"], ["reminder"], ["confirmed", "online"]]


# --- the parser ------------------------------------------------------------------------------


def raw_nutri() -> dict[str, Any]:
    raw = yaml.safe_load((COPY_DIR / "home.yaml").read_text(encoding="utf-8"))
    return dict(raw["nutri_replay"])


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r.pop("pace"), "expected the keys"),
        (lambda r: r.update(facts=["nutriapp-nothing"]), "unknown facts"),
        (lambda r: r.update(lines=[]), "non-empty list"),
        (lambda r: r["lines"].append(["doctor", "Hello."]), "nutritionist|patient"),
        (lambda r: r["lines"].append([["patient"], "Hello."]), "nutritionist|patient"),
        (lambda r: r["lines"].append(["patient", "Fine. Thanks."]), "one sentence"),
        (lambda r: r["fields"][0].update(source=9), "no line 9"),
        (lambda r: r["fields"][0].update(source=0), "at least 1"),
        (lambda r: r["fields"][0].update(dose="yes"), "true or false"),
        (lambda r: r["fields"][0].pop("value"), "label, value, source"),
        (lambda r: r["foods"][0].update(kcal=-5), "whole number"),
        (lambda r: r["foods"][0].update(protein=True), "whole number"),
        (lambda r: r["foods"][0].update(carbs="58 g"), "whole number"),
        (lambda r: r["foods"][0].pop("fat"), "expected the keys"),
        (lambda r: r["agenda"][0].update(time="9am"), "HH:MM"),
        (lambda r: r["agenda"][1].update(time="08:00"), "in order of time"),
        (lambda r: r["agenda"][0].update(online="no"), "true or false"),
        (lambda r: r.update(pace=0), "at least 1"),
    ],
)
def test_an_inconsistent_consultation_is_refused(change: Any, message: str) -> None:
    nutri = raw_nutri()
    nutri = yaml.safe_load(yaml.safe_dump(nutri, allow_unicode=True))
    change(nutri)
    with pytest.raises(CopyError, match=message):
        parse_nutri_replay(nutri, load_factbook(FACTS_FILE))


def test_the_engine_words_are_checked_without_the_quiz_replay(tmp_path: Path) -> None:
    """Round 1, F-1: the nutriapp replay uses interface.replay's words (controls, finished...),
    so they are checked even when the QuizLive replay is not in the copy."""
    site = yaml.safe_load((COPY_DIR / "site.yaml").read_text(encoding="utf-8"))
    del site["interface"]["replay"]["restarted"]
    page = yaml.safe_load((COPY_DIR / "home.yaml").read_text(encoding="utf-8"))
    del page["replay"]
    (tmp_path / "site.yaml").write_text(yaml.safe_dump(site, allow_unicode=True), "utf-8")
    (tmp_path / "home.yaml").write_text(yaml.safe_dump(page, allow_unicode=True), "utf-8")
    with pytest.raises(CopyError, match=r"interface\.replay\.restarted is missing"):
        load_copy(tmp_path, load_factbook(FACTS_FILE))


def test_a_missing_label_is_refused(tmp_path: Path) -> None:
    site = yaml.safe_load((COPY_DIR / "site.yaml").read_text(encoding="utf-8"))
    del site["interface"]["nutri"]["approved"]
    (tmp_path / "site.yaml").write_text(yaml.safe_dump(site, allow_unicode=True), "utf-8")
    (tmp_path / "home.yaml").write_text((COPY_DIR / "home.yaml").read_text("utf-8"), "utf-8")
    with pytest.raises(CopyError, match=r"interface\.nutri\.approved is missing"):
        load_copy(tmp_path, load_factbook(FACTS_FILE))


def test_the_clock_and_the_totals_keep_the_room_of_every_shape() -> None:
    """Item 7a: each text the script writes has an invisible copy of its shape (the digits are
    tabular, so "REC 12:41" takes the room of "REC 12:40")."""
    nutri, labels = real_nutri()
    states = engine.nutri_states(nutri, labels, finished="")
    final = engine.nutri_final(nutri, labels)

    def shape(text: str) -> str:
        return re.sub(r"\d", "0", text)

    recs = {shape(text) for text in final["rec_layers"]}
    for state in states:
        for key in ("rec", "recorded"):
            # The clock runs up to a pace past the state while it records.
            for seconds in (state["rec"], state["rec"] + nutri["pace"]):
                text = labels[key].replace("{time}", engine.mmss(seconds))
                assert shape(typeset_plain(text)) in recs, text
        for key, total in state["totals"].items():
            assert shape(total) in {shape(t) for t in final["total_layers"][key]}, total
    assert final["status_layers"] == [labels["approve"], labels["approved"]]
