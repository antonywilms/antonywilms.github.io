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
from collections.abc import Iterable, Mapping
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
    states = replay_states(replay, labels, finished=finished)
    last = states[-1]
    pin_key, _, pin_value = replay["pin"].partition(" ")
    layers = quiz_layers(states)
    return {
        **last,
        "options": [
            {**option, "host_layers": layers["host"][i], "phone_layers": layers["phone"][i]}
            for i, option in enumerate(last["options"])
        ],
        "layers": layers,
        "pin_key": pin_key,
        "pin_value": pin_value,
        "timer": typeset_plain(_label(labels, "seconds", n=last["timer"])),
        "phone_name": typeset_plain(_label(labels, "player_screen", name=replay["player_view"])),
    }


def distinct(values: Iterable[Any]) -> list[Any]:
    """Each value once, in order of first appearance (values may be dicts, so no set)."""
    seen: list[Any] = []
    for value in values:
        if value not in seen:
            seen.append(value)
    return seen


def quiz_layers(states: list[dict[str, Any]]) -> dict[str, Any]:
    """Every version each changing block of the quiz shows across the replay. The template
    stacks them in one grid cell, invisible, under the live one, so each block takes the size
    of its largest version by CSS alone: no script measures anything (item 7a)."""
    count = max(len(state["options"]) for state in states)

    def tile(i: int, keys: tuple[str, ...]) -> list[Any]:
        return distinct(
            {key: state["options"][i][key] for key in keys}
            for state in states
            if i < len(state["options"])
        )

    return {
        "questions": distinct(state["question"] for state in states),
        "captions": distinct(state["caption"] for state in states),
        "results": distinct(state["player"] for state in states),
        "host": [tile(i, ("text", "correct")) for i in range(count)],
        "phone": [tile(i, ("text", "correct", "mine")) for i in range(count)],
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


# --------------------------------------------------------------------------- nutriapp (6b)

# The order of the consultation's moments; every one but "stopped" and "approved" reveals one
# element of the screens, which carries the moment's number as its step (data-nu-step).
# The consultation is recorded; the recording stops and the nutritionist asks for the transcript
# (one moment, so the screen never stands still: Antony, 2026-12-02); then it arrives, line by
# line, each speaker on their own lines (nutriapp ADR-0014; item 7d).
_NUTRI_ORDER = (
    "recording",
    "stopped",
    "line",
    "field",
    "review",
    "approved",
    "food",
    "slot",
)
_MANY = {"line": "lines", "field": "fields", "food": "foods", "slot": "agenda"}
FLAGS = ("confirmed", "reminder", "online")


def mmss(seconds: int) -> str:
    """The recording clock: minutes and seconds."""
    minutes, rest = divmod(seconds, 60)
    return f"{minutes:02d}:{rest:02d}"


def _nutri_moments(nutri: Mapping[str, Any]) -> list[tuple[str, int]]:
    """(kind, index) for each moment, in order: one per line, answer, food and appointment."""
    moments: list[tuple[str, int]] = []
    for kind in _NUTRI_ORDER:
        if kind in _MANY:
            moments += [(kind, i) for i in range(len(nutri[_MANY[kind]]))]
        else:
            moments.append((kind, 0))
    return moments


def _totals(labels: Mapping[str, str], foods: list[Mapping[str, Any]]) -> dict[str, str]:
    """The meal plan's running totals: summed from the foods added so far, never typed. Before
    the first food there is no total yet, so each reads the ``no_total`` mark, not a zero."""
    if not foods:
        empty = typeset_plain(_label(labels, "no_total"))
        return dict.fromkeys(("energy", "protein", "carbs", "fat"), empty)
    kcal, protein, carbs, fat = (
        sum(int(f[key]) for f in foods) for key in ("kcal", "protein", "carbs", "fat")
    )
    return {
        "energy": typeset_plain(_label(labels, "kcal", n=f"{kcal:,}")),
        "protein": typeset_plain(_label(labels, "grams", n=f"{protein:,}")),
        "carbs": typeset_plain(_label(labels, "grams", n=f"{carbs:,}")),
        "fat": typeset_plain(_label(labels, "grams", n=f"{fat:,}")),
    }


def _tags(labels: Mapping[str, str], slot: Mapping[str, Any]) -> list[dict[str, str]]:
    """An appointment's attributes that hold, each one independent (nutriapp-agenda)."""
    return [{"key": key, "text": labels[key]} for key in FLAGS if slot[key]]


def shapes(texts: Iterable[str]) -> list[str]:
    """One text per shape: with tabular digits, "REC 12:40" and "REC 12:42" take the same room,
    so only one of them needs an invisible copy."""
    kept: dict[str, str] = {}
    for text in texts:
        kept.setdefault(re.sub(r"\d", "0", text), text)
    return list(kept.values())


def _quote(text: str) -> str:
    return f"“{text}”"


def _nutri_say(
    nutri: Mapping[str, Any], labels: Mapping[str, str], kind: str, i: int
) -> tuple[str, str | None]:
    """The narration of one moment, and what the live region says of it while playing."""
    lines = nutri["lines"]
    if kind == "line":
        line = lines[i]
        return _label(labels, "say_line", speaker=labels[line["speaker"]], text=line["text"]), None
    if kind == "field":
        field = nutri["fields"][i]
        source = _quote(lines[field["source"] - 1]["text"])
        say = _label(labels, "say_field", label=field["label"], value=field["value"], source=source)
        if field["dose"]:
            say = " ".join((say, _label(labels, "say_dose", label=field["label"])))
        return say, None
    if kind == "food":
        food = nutri["foods"][i]
        totals = _totals(labels, nutri["foods"][: i + 1])
        say = _label(
            labels,
            "say_food",
            meal=food["meal"],
            food=food["food"],
            kcal=totals["energy"],
            protein=totals["protein"],
            carbs=totals["carbs"],
            fat=totals["fat"],
        )
        return say, None
    if kind == "slot":
        slot = nutri["agenda"][i]
        tags = ", ".join(tag["text"] for tag in _tags(labels, slot))
        return _label(labels, "say_slot", time=slot["time"], name=slot["name"], tags=tags), None
    say = labels[f"say_{kind}"]
    return say, (say if kind == "approved" else None)


def nutri_states(
    nutri: Mapping[str, Any], labels: Mapping[str, str], *, finished: str
) -> list[dict[str, Any]]:
    """The consultation as a list of states, one per moment. A state says the last step shown,
    the recording clock, whether the draft is approved, which lines are cited and the totals;
    the template renders the last one without script, replay.js steps through all of them."""
    states: list[dict[str, Any]] = []
    recording, approved = True, False
    rec = int(nutri["recorded"])
    shown = {"field": 0, "food": 0}
    for step, (kind, i) in enumerate(_nutri_moments(nutri)):
        t = step * int(nutri["pace"])
        # The clock runs up to the moment the recording stops, then stands still there.
        if recording:
            rec = int(nutri["recorded"]) + t
        if kind == "stopped":
            recording = False
        elif kind == "approved":
            approved = True
        elif kind in shown:
            shown[kind] = i + 1
        say, announce = _nutri_say(nutri, labels, kind, i)
        states.append(
            {
                "t": t,
                "step": step,
                "recording": recording,
                "rec": rec,
                "approved": approved,
                "cited": sorted({f["source"] for f in nutri["fields"][: shown["field"]]}),
                "totals": _totals(labels, nutri["foods"][: shown["food"]]),
                "say": typeset_plain(say),
                "announce": typeset_plain(announce) if announce else None,
            }
        )
    # The end is announced after the last moment's own narration, so the last Step (and the
    # end of a play) still says what that moment showed.
    last = states[-1]
    last["announce"] = " ".join(part for part in (last["say"], finished) if part)
    return states


def nutri_final(
    nutri: Mapping[str, Any], labels: Mapping[str, str], *, finished: str = ""
) -> dict[str, Any]:
    """The last state, shaped for the template, with each element's step: everything shown,
    the draft approved, the recording stopped."""
    states = nutri_states(nutri, labels, finished=finished)
    last = states[-1]
    steps: dict[str, list[int]] = {}
    for step, (kind, _) in enumerate(_nutri_moments(nutri)):
        steps.setdefault(kind, []).append(step)
    lines, fields = nutri["lines"], nutri["fields"]
    patient = str(nutri["patient"])
    return {
        **last,
        # The moment the recording stops and the transcript is asked for (its label appears then).
        "stopped_step": steps["stopped"][0],
        "consultation": typeset_plain(_label(labels, "consultation", patient=patient)),
        "initials": "".join(word[0] for word in patient.split() if word[0].isalpha()),
        "rec_text": typeset_plain(_label(labels, "recorded", time=mmss(last["rec"]))),
        "lines": [
            {
                "n": n,
                "speaker": line["speaker"],
                "who": labels[line["speaker"]],
                "text": line["text"],
                "step": steps["line"][n - 1],
                "cited": n in last["cited"],
            }
            for n, line in enumerate(lines, 1)
        ],
        "fields": [
            {**field, "quote": lines[field["source"] - 1]["text"], "step": steps["field"][i]}
            for i, field in enumerate(fields)
        ],
        "review": typeset_plain(
            _label(
                labels,
                "review",
                answers=len(fields),
                sources=len({field["source"] for field in fields}),
            )
        ),
        "review_step": steps["review"][0],
        "status": typeset_plain(labels["approved"]),
        "foods": [
            {"meal": f["meal"], "food": f["food"], "step": steps["food"][i]}
            for i, f in enumerate(nutri["foods"])
        ],
        "agenda": [
            {**slot, "tags": _tags(labels, slot), "step": steps["slot"][i]}
            for i, slot in enumerate(nutri["agenda"])
        ],
        # The versions the clock and the totals take, stacked invisible under the live text.
        "rec_layers": shapes(
            typeset_plain(_label(labels, key, time=mmss(state["rec"])))
            for state in states
            for key in ("rec", "recorded")
        ),
        "status_layers": [typeset_plain(labels[key]) for key in ("approve", "approved")],
        "total_layers": {
            key: shapes(state["totals"][key] for state in states) for key in last["totals"]
        },
        # The waveform's bars: drawing only (aria-hidden); their heights come from the CSS.
        "wave": range(140),
    }


def nutri_data(
    states: list[dict[str, Any]], labels: Mapping[str, str], engine: Mapping[str, str]
) -> dict[str, Any]:
    """What replay.js reads from the nutriapp JSON block: the states and every word it writes
    (the engine's own words, the controls and the restart, come in ``engine``)."""
    keys = ("rec", "recorded", "approve", "approved")
    return {
        "snapshots": states,
        "labels": {**{key: typeset_plain(labels[key]) for key in keys}, **engine},
    }
