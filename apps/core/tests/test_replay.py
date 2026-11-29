"""The QuizLive replay (V.7 item 6, part 1b's engine): one list of states, the last one rendered
without script, and the JSON block the replay script reads."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
from django.test import Client

from apps.core import replay as engine
from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy

ROOT = Path(__file__).resolve().parents[3]
NBSP = chr(0x00A0)


@pytest.fixture
def real() -> Any:
    book = load_factbook(ROOT / "content" / "facts.yaml")
    copy = load_copy(ROOT / "content" / "copy", book)
    assert copy.replay is not None
    return copy.replay, copy.interface["replay"]


def test_one_state_per_moment(real: Any) -> None:
    replay, labels = real
    states = engine.replay_states(replay, labels, finished="Done.")
    # Per question: sent, timer started, one per arrival, time up, reveal, leaderboard.
    arrivals = sum(len(q["arrivals"]) for q in replay["questions"])
    assert len(states) == 5 * len(replay["questions"]) + arrivals == 29
    assert states[0]["say"] == "Question 1 sent to 5 players — 4 options, no correct answer"
    # Time runs forward; the timer never counts below zero.
    assert [s["t"] for s in states] == sorted(s["t"] for s in states)
    assert all(0 <= s["timer"] <= s["seconds"] for s in states)


def test_only_reveals_and_the_end_are_announced(real: Any) -> None:
    replay, labels = real
    states = engine.replay_states(replay, labels, finished="Done.")
    announced = [s["announce"] for s in states if s["announce"]]
    assert announced == [
        "Reveal sent — correct answer: Django",
        "Reveal sent — correct answer: JavaScript",
        "Reveal sent — correct answer: PostgreSQL",
        "Done.",
    ]


def test_the_answer_is_hidden_until_the_reveal(real: Any) -> None:
    """quizlive-server-authority, illustrated: no tile is marked right before the reveal, and
    the phone says only "Answer sent" until then."""
    replay, labels = real
    for state in engine.replay_states(replay, labels, finished="Done."):
        marked = [o["text"] for o in state["options"] if o["correct"]]
        revealed = state["say"].startswith("Reveal") or state["say"] == "Leaderboard sent"
        assert bool(marked) == revealed, state["say"]
        assert any(o["dim"] for o in state["options"]) == revealed
        if not revealed:
            assert state["player"]["status"]["text"] not in (labels["correct"], labels["wrong"])
            assert state["player"]["gain"] == ""


def test_the_answers_bar_follows_the_arrivals(real: Any) -> None:
    replay, labels = real
    states = engine.replay_states(replay, labels, finished="Done.")
    shares = [s["share"] for s in states[:8]]  # question 1: sent, timer, four arrivals, up, reveal
    assert shares == [0.0, 0.0, 0.2, 0.4, 0.6, 0.8, 0.8, 0.8]
    assert states[1]["count"] == "0 of 5 answered"


def test_the_phone_shows_the_points_won_and_the_rank(real: Any) -> None:
    replay, labels = real
    states = engine.replay_states(replay, labels, finished="Done.")
    # Alex answers question 1 right: 700 points after the first leaderboard, third place.
    board_1 = next(s for s in states if s["say"] == "Leaderboard sent")
    assert board_1["player"]["status"]["text"] == "Correct"
    assert board_1["player"]["gain"] == "+700"
    assert board_1["player"]["rank"] == "Rank 3 of 5"
    assert board_1["player"]["points"] == "700"
    # Question 3 is wrong: no gain, fourth place.
    last = states[-1]
    assert last["player"]["status"]["text"] == "Wrong"
    assert last["player"]["gain"] == ""
    assert last["player"]["rank"] == "Rank 4 of 5"


def test_replay_states_end_in_the_rendered_state(real: Any) -> None:
    """One timeline, two renderers: the no-script HTML is the last state of the data."""
    replay, labels = real
    last = engine.replay_states(replay, labels, finished="Done.")[-1]
    final = engine.final_state(replay, labels)
    for key in ("label", "question", "count", "share", "options", "caption", "rows", "player"):
        assert final[key] == last[key], key
    assert final["timer"] == f"0{NBSP}s"
    assert final["phone_name"] == "Alex\u2019s phone"
    # The script writes the timer from labels.seconds: the states carry no timer text.
    assert "timerText" not in last
    # The ring's default (CSS) is empty and the bar's value comes from the HTML: both match.
    assert last["timer"] == 0
    assert (final["pin_key"], final["pin_value"]) == ("PIN", "000 000")


def test_the_replay_data_is_a_json_block_not_a_script(client: Client) -> None:
    """The only executable script is the same-origin replay script; the data is JSON."""
    page = client.get("/").content.decode()
    pattern = r'<script id="ql-replay-data" type="application/json">(.*?)</script>'
    blocks = re.findall(pattern, page, re.S)
    assert len(blocks) == 1
    data = json.loads(blocks[0])
    assert len(data["snapshots"]) == 29
    for key in ("pause", "play", "step", "step_name", "controls", "seconds", "glyph_correct"):
        assert data["labels"][key], key
    others = re.findall(r'<script(?! id="ql-replay-data")[^>]*>', page)
    assert others == ['<script src="/static/js/replay.js" defer>']
    # The block sits inside the stage the script drives, beside its live region.
    stage = page[page.index('data-replay="quiz"') :]
    assert stage.index("data-replay-live") < stage.index('id="ql-replay-data"')


def test_the_live_region_is_empty_until_the_script_speaks(client: Client) -> None:
    assert (
        '<p class="sr-only" role="status" data-replay-live></p>' in client.get("/").content.decode()
    )


def test_the_script_writes_no_words_of_its_own() -> None:
    """Every word replay.js writes comes from the data (ADR-0009): no English in the file
    outside comments, and no inline style attribute (CSP)."""
    script = (ROOT / "static" / "js" / "replay.js").read_text(encoding="utf-8")
    code = re.sub(r"//[^\n]*", "", script)
    for word in ("Pause", "Play", "Step", "Correct", "Replay", "Leaderboard"):
        assert f'"{word}' not in code, word
    assert 'setAttribute("style"' not in code
    assert ".innerHTML" not in code
