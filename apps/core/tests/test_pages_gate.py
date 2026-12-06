"""The Pages publish gate (scripts/pages_gate.py; ADR-0008, the launch gate).

The script is loaded by path, since `scripts/` is not a package. The GitHub API never runs
here: `fetch_visibility` gets an opener that returns a fixed answer or raises.
"""

from __future__ import annotations

import http.client
import importlib.util
import io
import json
import sys
import urllib.error
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "pages_gate.py"
SHA = "a" * 40
OTHER = "b" * 40
REPO = "antonywilms/antonywilms.github.io"


@pytest.fixture(scope="module")
def gate() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("pages_gate", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["pages_gate"] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules["pages_gate"]


def launch(gate: ModuleType, **changes: Any) -> Any:
    """A dispatch that publishes: every condition holds. Each test breaks one."""
    run = gate.Run(
        event="workflow_dispatch",
        ref="refs/heads/main",
        sha=SHA,
        publish_site="true",
        publish_auto="",
        mode="publish",
        approved_sha=SHA,
        visibility="public",
    )
    return replace(run, **changes)


# --- decide -------------------------------------------------------------------------------------


def test_the_launch_dispatch_publishes_the_approved_commit(gate: ModuleType) -> None:
    decision = gate.decide(launch(gate))
    assert decision.publish is True
    assert SHA in decision.reason


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"ref": "refs/heads/feature"}, "is not refs/heads/main"),
        ({"ref": "refs/tags/v1"}, "is not refs/heads/main"),
        ({"ref": ""}, "no ref"),
        ({"publish_site": ""}, "PUBLISH_SITE"),
        ({"publish_site": "True"}, "PUBLISH_SITE"),
        ({"publish_site": "yes"}, "PUBLISH_SITE"),
        ({"visibility": "private"}, "not known to be public"),
        ({"visibility": "internal"}, "not known to be public"),
        ({"visibility": None}, "not known to be public"),
        ({"mode": "dry-run"}, "not publish"),
        ({"mode": ""}, "empty"),
        ({"approved_sha": ""}, "40-character"),
        ({"approved_sha": SHA[:7]}, "40-character"),
        ({"approved_sha": SHA.upper()}, "40-character"),
        ({"approved_sha": OTHER}, "is not this run's"),
        ({"event": "pull_request"}, "never publishes"),
        ({"event": "workflow_run"}, "never publishes"),
        ({"event": ""}, "unknown"),
    ],
)
def test_one_missing_condition_stops_the_publication(
    gate: ModuleType, changes: dict[str, Any], reason: str
) -> None:
    decision = gate.decide(launch(gate, **changes))
    assert decision.publish is False
    assert reason in decision.reason


@pytest.mark.parametrize("event", ["push", "schedule"])
def test_push_and_schedule_publish_only_with_publish_auto(gate: ModuleType, event: str) -> None:
    automatic = launch(gate, event=event, mode="", approved_sha="")
    assert gate.decide(automatic).publish is False
    assert "PUBLISH_AUTO" in gate.decide(automatic).reason
    assert gate.decide(replace(automatic, publish_auto="true")).publish is True
    # The other conditions still hold them back.
    on = replace(automatic, publish_auto="true")
    assert gate.decide(replace(on, visibility="private")).publish is False
    assert gate.decide(replace(on, publish_site="")).publish is False
    assert gate.decide(replace(on, ref="refs/heads/other")).publish is False


def test_publish_auto_never_opens_a_dispatch(gate: ModuleType) -> None:
    """The automatic switch does not let a dispatch skip its approved SHA."""
    run = launch(gate, publish_auto="true", approved_sha=OTHER)
    assert gate.decide(run).publish is False


# --- fetch_visibility ---------------------------------------------------------------------------


class Answer:
    def __init__(self, body: bytes) -> None:
        self.body = io.BytesIO(body)

    def __enter__(self) -> io.BytesIO:
        return self.body

    def __exit__(self, *args: object) -> None:
        return None


def answering(body: Any) -> Any:
    raw = body if isinstance(body, bytes) else json.dumps(body).encode()
    seen: list[Any] = []

    def opener(request: Any) -> Answer:
        seen.append(request)
        return Answer(raw)

    opener.seen = seen  # type: ignore[attr-defined]
    return opener


def raising(error: BaseException) -> Any:
    def opener(request: Any) -> Answer:
        raise error

    return opener


@pytest.mark.parametrize("visibility", ["public", "private", "internal"])
def test_the_visibility_is_read_from_the_api(gate: ModuleType, visibility: str) -> None:
    opener = answering({"full_name": REPO, "visibility": visibility})
    assert gate.fetch_visibility(REPO, "token", opener) == visibility
    request = opener.seen[0]
    assert request.full_url == f"https://api.github.com/repos/{REPO}"
    assert request.get_header("Authorization") == "Bearer token"


@pytest.mark.parametrize(
    "opener_factory",
    [
        lambda: raising(urllib.error.HTTPError("u", 404, "Not Found", {}, None)),  # type: ignore[arg-type]
        lambda: raising(urllib.error.URLError("no network")),
        lambda: raising(TimeoutError("slow")),
        lambda: raising(http.client.IncompleteRead(b"{", 10)),
        lambda: answering(b"not json"),
        lambda: answering(["a", "list"]),
        lambda: answering({"full_name": REPO}),
        lambda: answering({"full_name": REPO, "visibility": None}),
        lambda: answering({"full_name": "someone/else", "visibility": "public"}),
    ],
    ids=[
        "404",
        "network",
        "timeout",
        "truncated",
        "not-json",
        "not-object",
        "no-field",
        "null",
        "other-repo",
    ],
)
def test_any_doubt_about_the_visibility_is_none(gate: ModuleType, opener_factory: Any) -> None:
    assert gate.fetch_visibility(REPO, "token", opener_factory()) is None


# --- main ---------------------------------------------------------------------------------------


def env_for(tmp_path: Path, **values: str) -> dict[str, str]:
    base = {
        "GITHUB_EVENT_NAME": "schedule",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_SHA": SHA,
        "GITHUB_REPOSITORY": REPO,
        "GH_TOKEN": "token",
        "PUBLISH_SITE": "true",
        "PUBLISH_AUTO": "true",
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_OUTPUT": str(tmp_path / "output"),
    }
    return {**base, **values}


def test_main_writes_the_decision_for_the_next_jobs(
    gate: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The weekly schedule on a public repository with both switches on publishes."""
    env = env_for(tmp_path)
    opener = answering({"full_name": REPO, "visibility": "public"})
    assert gate.main(env, opener) == 0
    assert (tmp_path / "output").read_text(encoding="utf-8") == "publish=true\nattempt=1\n"
    assert capsys.readouterr().out.startswith("publish=true: schedule publishes")


def test_main_says_no_while_the_repository_is_private(gate: ModuleType, tmp_path: Path) -> None:
    env = env_for(tmp_path)
    assert gate.main(env, answering({"full_name": REPO, "visibility": "private"})) == 0
    assert (tmp_path / "output").read_text(encoding="utf-8") == "publish=false\nattempt=1\n"


def test_main_without_a_token_never_asks_and_says_no(gate: ModuleType, tmp_path: Path) -> None:
    env = env_for(tmp_path, GH_TOKEN="")
    opener = answering({"full_name": REPO, "visibility": "public"})
    gate.main(env, opener)
    assert opener.seen == []
    assert (tmp_path / "output").read_text(encoding="utf-8") == "publish=false\nattempt=1\n"


def test_main_reads_the_dispatch_inputs(gate: ModuleType, tmp_path: Path) -> None:
    env = env_for(
        tmp_path,
        GITHUB_EVENT_NAME="workflow_dispatch",
        PUBLISH_AUTO="",
        MODE="publish",
        APPROVED_SHA=f" {SHA}\n",
    )
    gate.main(env, answering({"full_name": REPO, "visibility": "public"}))
    assert (tmp_path / "output").read_text(encoding="utf-8") == "publish=true\nattempt=1\n"


def test_main_without_an_output_file_only_prints(
    gate: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    env = env_for(tmp_path)
    del env["GITHUB_OUTPUT"]
    assert gate.main(env, answering({"full_name": REPO, "visibility": "private"})) == 0
    assert capsys.readouterr().out.startswith("publish=false")


@pytest.mark.parametrize(
    "changes",
    [{"PUBLISH_SITE": ""}, {"GITHUB_REF": "refs/heads/other"}],
    ids=["switch-off", "other-branch"],
)
def test_main_never_asks_the_api_when_a_local_condition_fails(
    gate: ModuleType, tmp_path: Path, changes: dict[str, str]
) -> None:
    """A switched-off site does not depend on the network: not even a failing API is called."""
    calls: list[Any] = []

    def opener(request: Any) -> Any:
        calls.append(request)
        raise http.client.IncompleteRead(b"", 10)

    assert gate.main(env_for(tmp_path, **changes), opener) == 0
    assert calls == []
    assert (tmp_path / "output").read_text(encoding="utf-8").startswith("publish=false\n")


def test_a_truncated_api_answer_still_writes_a_decision(gate: ModuleType, tmp_path: Path) -> None:
    def opener(request: Any) -> Any:
        raise http.client.IncompleteRead(b'{"full_name"', 100)

    assert gate.main(env_for(tmp_path), opener) == 0
    assert (tmp_path / "output").read_text(encoding="utf-8") == "publish=false\nattempt=1\n"


def test_the_decision_names_its_attempt(gate: ModuleType, tmp_path: Path) -> None:
    env = env_for(tmp_path, GITHUB_RUN_ATTEMPT="3")
    gate.main(env, answering({"full_name": REPO, "visibility": "public"}))
    assert (tmp_path / "output").read_text(encoding="utf-8") == "publish=true\nattempt=3\n"


def test_the_workflow_hands_the_gate_every_name_it_reads() -> None:
    """A name renamed on one side only would never publish, silently (the gate fails closed).
    The gate job runs outside the github-pages environment, so PUBLISH_SITE and PUBLISH_AUTO
    are read as repository variables: an environment variable of the same name is not seen
    (found on launch day, 2026-12-06)."""
    import re

    import yaml

    read = set(re.findall(r'env\.get\("([A-Z_]+)"', SCRIPT.read_text(encoding="utf-8")))
    needed = {name for name in read if not name.startswith("GITHUB_")}  # GitHub sets those
    pages = ROOT / ".github" / "workflows" / "pages.yml"
    gate = yaml.safe_load(pages.read_text(encoding="utf-8"))["jobs"]["gate"]
    run = "python scripts/pages_gate.py"
    step = next(s for s in gate["steps"] if s.get("run", "").strip() == run)
    assert needed <= set(step["env"]), sorted(needed - set(step["env"]))
    assert "environment" not in gate
    assert step["env"]["PUBLISH_SITE"] == "${{ vars.PUBLISH_SITE }}"
    assert step["env"]["PUBLISH_AUTO"] == "${{ vars.PUBLISH_AUTO }}"
