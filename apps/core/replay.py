"""The QuizLive replay on Home (V.7 item 6; ADR-0010): one timeline, two renderers.

The invented game in ``content/copy/home.yaml`` (``replay:``) becomes a list of states, one per
moment of the game: a question sent, the timer started, each answer arriving, time up, the
reveal, the leaderboard. The template renders the last state, so the page is complete without
script; ``static/js/replay.js`` steps through all of them from a JSON block. Each moment keeps
its server-log line as narration: the reader who steps hears it in the live region.

Ported from V.7 part 1b (the parked engine) to direction C's screens: a countdown ring, an
answers bar, lettered answer tiles, a leaderboard of rank, player and points, and a phone that
shows the player's result, rank and points.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .page_copy import NBSP, typeset_plain

CORRECT = chr(0x2713)
# Correct, wrong (a multiplication sign: Plex has no ballot x) and waiting, drawn with the
# design system's outcome components.
GLYPH: dict[str, str] = {"correct": CORRECT, "wrong": chr(0x00D7), "pending": chr(0x2026)}
OUTCOME: dict[str, str] = {
    "correct": "outcome-correct",
    "wrong": "outcome-incorrect",
    "pending": "outcome-pending",
    "none": "outcome-none",
}
# The answer tiles' letters: an interface glyph, like the outcome marks.
LETTERS = "ABCDEFGH"
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

Board = tuple[tuple[str, str], ...]


def _label(labels: Mapping[str, str], key: str, **values: object) -> str:
    return labels[key].format(**values)


def _outcome(kind: str, text: str) -> dict[str, str]:
    return {"cls": OUTCOME[kind], "glyph": GLYPH.get(kind, ""), "text": text}


def _points(value: str) -> int:
    """A display value such as "1,750" as a number."""
    return int(value.replace(",", ""))


@dataclass(frozen=True)
class _Moment:
    """What changes from one moment of the game to the next."""

    t: int  # seconds since the replay started
    say: str  # the server-log line: the narration of this moment
    announce: str | None  # what the live region says while playing
    timer: int  # seconds left on the question
    timer_end: int | None  # when the timer reaches zero, while it runs
    phase: str  # sent, timer, answer, time_up, reveal, board
    answered: tuple[str, ...]
    caption: str
    board: Board


def _question_moments(
    replay: Mapping[str, Any], labels: Mapping[str, str], n: int, board: Board, finished: str
) -> list[_Moment]:
    """The moments of one question, with what the screens show at each."""
    question, log, seconds = replay["questions"][n], replay["log"], int(replay["seconds"])
    start = n * (seconds + 7)
    end = start + 1 + seconds
    caption = labels["board_start"] if n == 0 else _label(labels, "board_after", n=n)
    people, options = len(replay["players"]), len(question["options"])
    sent = _label(log, "sent", n=n + 1, players=people, options=options)
    started = typeset_plain(_label(log, "timer", seconds=seconds))
    moments = [
        _Moment(start, sent, None, seconds, None, "sent", (), caption, board),
        _Moment(start + 1, started, None, seconds, end, "timer", (), caption, board),
    ]
    answered: tuple[str, ...] = ()
    for player, at in question["arrivals"]:
        answered = (*answered, player)
        line = _label(log, "answer", player=player)
        moments.append(
            _Moment(
                start + 1 + at, line, None, seconds - at, end, "answer", answered, caption, board
            )
        )
    moments.append(_Moment(end, log["time_up"], None, 0, None, "time_up", answered, caption, board))
    reveal = _label(log, "reveal", answer=question["correct"])
    moments.append(_Moment(end + 1, reveal, reveal, 0, None, "reveal", answered, caption, board))
    final = finished if n == len(replay["questions"]) - 1 else None
    after = _label(labels, "board_after", n=n + 1)
    shown = tuple((name, str(value)) for name, value in replay["leaderboards"][n])
    moments.append(_Moment(end + 3, log["board"], final, 0, None, "board", answered, after, shown))
    return moments


def _choice(replay: Mapping[str, Any], n: int, m: _Moment) -> str | None:
    """The phone's player's choice, once their answer has arrived."""
    return str(replay["choices"][n]) if replay["player_view"] in m.answered else None


def _player(
    replay: Mapping[str, Any], labels: Mapping[str, str], n: int, m: _Moment
) -> dict[str, Any]:
    """The phone only knows "Answer sent" until the reveal (quizlive-server-authority)."""
    view, mine = replay["player_view"], _choice(replay, n, m)
    gain = ""
    if m.phase in ("reveal", "board") and mine is not None:
        right = mine == replay["questions"][n]["correct"]
        status = (
            _outcome("correct", labels["correct"]) if right else _outcome("wrong", labels["wrong"])
        )
        before = dict(replay["leaderboards"][n - 1]) if n else {}
        won = _points(str(dict(replay["leaderboards"][n])[view])) - _points(
            str(before.get(view, "0"))
        )
        if right and won > 0:
            gain = _label(labels, "gain", points=f"{won:,}")
    elif mine is not None:
        status = _outcome("pending", labels["sent_waiting"])
    else:
        total = len(replay["questions"])
        status = _outcome("none", _label(labels, "question_of", n=n + 1, total=total))
    names = [name for name, _ in m.board]
    return {
        "name": view,
        "status": status,
        "gain": gain,
        "rank": _label(labels, "rank_of", rank=names.index(view) + 1, total=len(names)),
        "points": dict(m.board)[view],
    }


def _state(
    replay: Mapping[str, Any], labels: Mapping[str, str], n: int, m: _Moment
) -> dict[str, Any]:
    """One state of the replay, as both renderers (template and replay.js) read it."""
    question = replay["questions"][n]
    total, people = len(replay["questions"]), len(replay["players"])
    seconds = int(replay["seconds"])
    revealed = m.phase in ("reveal", "board")
    mine = _choice(replay, n, m)
    return {
        "t": m.t,
        "label": _label(labels, "question_of", n=n + 1, total=total),
        "question": question["text"],
        "timer": m.timer,
        "timerEnd": m.timer_end,
        "seconds": seconds,
        "count": _label(labels, "answered_of", answered=len(m.answered), total=people),
        "share": round(len(m.answered) / people, 3),
        "options": [
            {
                "letter": LETTERS[i],
                "text": o,
                "correct": revealed and o == question["correct"],
                "dim": revealed and o != question["correct"],
                "mine": o == mine,
            }
            for i, o in enumerate(question["options"])
        ],
        "caption": m.caption,
        "rows": [{"rank": i + 1, "name": p, "points": v} for i, (p, v) in enumerate(m.board)],
        "player": _player(replay, labels, n, m),
        "say": m.say,
        "announce": m.announce,
    }


def replay_states(
    replay: Mapping[str, Any], labels: Mapping[str, str], *, finished: str
) -> list[dict[str, Any]]:
    """The replay as a list of states, one per moment. The page renders the last one without
    script; replay.js steps through all of them."""
    board: Board = tuple((p, "0") for p in replay["players"])
    states: list[dict[str, Any]] = []
    for n in range(len(replay["questions"])):
        moments = _question_moments(replay, labels, n, board, finished)
        states += [_state(replay, labels, n, m) for m in moments]
        board = moments[-1].board
    return states


def final_state(
    replay: Mapping[str, Any], labels: Mapping[str, str], *, finished: str = ""
) -> dict[str, Any]:
    """The last state, shaped for the template: the PIN, the timer as text and the phone's
    name (the script writes the timer itself, from ``labels.seconds``)."""
    last = replay_states(replay, labels, finished=finished)[-1]
    pin_key, _, pin_value = replay["pin"].partition(" ")
    return {
        **last,
        "pin_key": pin_key,
        "pin_value": pin_value,
        "timer": typeset_plain(_label(labels, "seconds", n=last["timer"])),
        "phone_name": typeset_plain(_label(labels, "player_screen", name=replay["player_view"])),
    }


def replay_data(
    states: list[dict[str, Any]], labels: Mapping[str, str], controls: Mapping[str, str]
) -> dict[str, Any]:
    """What replay.js reads from the page's JSON block: the states and every word it writes."""
    return {
        "snapshots": states,
        "labels": {
            **{key: typeset_plain(value) for key, value in labels.items()},
            # The timer's number and unit stay together while it counts down.
            "seconds": labels["seconds"].replace(" ", NBSP),
            "glyph_correct": GLYPH["correct"],
            **controls,
        },
    }


def finished_text(labels: Mapping[str, str], summary: str) -> str:
    """'Replay finished.' and the summary's last sentence (the final result)."""
    sentences = [part for part in _SENTENCE_END.split(summary.strip()) if part]
    return f"{labels['finished']} {sentences[-1]}" if sentences else labels["finished"]
