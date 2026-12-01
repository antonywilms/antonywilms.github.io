"""Decide whether a run of the Pages workflow publishes the site (ADR-0008, launch gate).

The decision lives here, not in a workflow expression, so every case has a test
(apps/core/tests/test_pages_gate.py). A run publishes only when all of these hold:

- it runs on ``refs/heads/main``;
- the repository variable ``PUBLISH_SITE`` is ``true`` (Antony sets it at launch, after
  ``/release-check`` passes);
- the GitHub API says the repository is public (asked, never assumed; any doubt means no);
- and either it is a manual dispatch with ``mode: publish`` whose ``approved_sha`` is the
  commit being built, or it is a push or the weekly schedule and the variable ``PUBLISH_AUTO``
  is ``true`` (decided after launch).

Anything else, including every dry run, does not publish. The decision also names the run
attempt it was made in, so re-running build or deploy alone goes through the gate again.

The script never fails the run: it writes ``publish=true`` or ``publish=false`` and the
attempt to ``$GITHUB_OUTPUT`` and prints the reason.

Usage (in the workflow's ``gate`` job, with the environment it sets):
    python3 scripts/pages_gate.py
"""

from __future__ import annotations

import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

MAIN = "refs/heads/main"
SHA = re.compile(r"[0-9a-f]{40}")
API = "https://api.github.com/repos/"
AUTOMATIC_EVENTS = frozenset({"push", "schedule"})

Opener = Callable[[urllib.request.Request], Any]


@dataclass(frozen=True)
class Run:
    event: str
    ref: str
    sha: str
    publish_site: str
    publish_auto: str
    mode: str
    approved_sha: str
    visibility: str | None


@dataclass(frozen=True)
class Decision:
    publish: bool
    reason: str


def decide(run: Run) -> Decision:
    """Every condition must hold; the first that does not is the reason."""
    if run.ref != MAIN:
        return Decision(False, f"{run.ref or 'no ref'} is not {MAIN}")
    if run.publish_site != "true":
        return Decision(False, "PUBLISH_SITE is not 'true' (set at launch, after /release-check)")
    if run.visibility != "public":
        return Decision(False, f"the repository is not known to be public ({run.visibility})")
    if run.event == "workflow_dispatch":
        if run.mode != "publish":
            return Decision(False, f"dispatch mode is {run.mode or 'empty'}, not publish")
        if not SHA.fullmatch(run.approved_sha):
            return Decision(False, "approved_sha is not a full 40-character commit SHA")
        if run.approved_sha != run.sha:
            return Decision(False, f"approved_sha {run.approved_sha} is not this run's {run.sha}")
        return Decision(True, f"dispatch publishes the approved commit {run.sha}")
    if run.event in AUTOMATIC_EVENTS:
        if run.publish_auto != "true":
            return Decision(False, f"{run.event} publishes only when PUBLISH_AUTO is 'true'")
        return Decision(True, f"{run.event} publishes {run.sha} (PUBLISH_AUTO is on)")
    return Decision(False, f"event {run.event or 'unknown'} never publishes")


def fetch_visibility(repository: str, token: str, opener: Opener | None = None) -> str | None:
    """The repository's visibility from the GitHub API, or None when the answer is not certain:
    an HTTP or network error, a body that is not JSON, another repository, or no field."""
    request = urllib.request.Request(  # noqa: S310  # a fixed https URL
        API + repository,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    # The URL is the fixed https API above; only the repository name is appended.
    open_url = opener or (lambda r: urllib.request.urlopen(r, timeout=20))  # noqa: S310  # nosec B310
    try:
        with open_url(request) as response:
            data = json.loads(response.read().decode("utf-8"))
    # A truncated body (IncompleteRead) is an HTTPException, not an OSError.
    except urllib.error.URLError, http.client.HTTPException, OSError, ValueError:
        return None
    if not isinstance(data, dict):
        return None
    if str(data.get("full_name", "")).lower() != repository.lower():
        return None
    visibility = data.get("visibility")
    return visibility if isinstance(visibility, str) else None


def run_from_env(env: Mapping[str, str], visibility: str | None) -> Run:
    return Run(
        event=env.get("GITHUB_EVENT_NAME", ""),
        ref=env.get("GITHUB_REF", ""),
        sha=env.get("GITHUB_SHA", ""),
        publish_site=env.get("PUBLISH_SITE", ""),
        publish_auto=env.get("PUBLISH_AUTO", ""),
        mode=env.get("MODE", ""),
        approved_sha=env.get("APPROVED_SHA", "").strip(),
        visibility=visibility,
    )


def main(env: Mapping[str, str] | None = None, opener: Opener | None = None) -> int:
    env = os.environ if env is None else env
    repository = env.get("GITHUB_REPOSITORY", "")
    token = env.get("GH_TOKEN", "")
    local = run_from_env(env, visibility=None)
    # The API is asked only once the local conditions hold, so a switched-off site never
    # depends on the network.
    asks = local.ref == MAIN and local.publish_site == "true" and bool(repository and token)
    visibility = fetch_visibility(repository, token, opener) if asks else None
    decision = decide(run_from_env(env, visibility))
    print(f"publish={str(decision.publish).lower()}: {decision.reason}")
    output = env.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"publish={str(decision.publish).lower()}\n")
            # The attempt this decision belongs to: a re-run of build or deploy alone reuses
            # this output, and the workflow refuses it unless the gate ran in the same attempt.
            handle.write(f"attempt={env.get('GITHUB_RUN_ATTEMPT', '')}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
