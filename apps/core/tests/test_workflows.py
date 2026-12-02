"""The GitHub Actions policy (ADR-0008; F3 "Pages" item).

Each rule is a function that returns the problems it finds, run on the real workflows (none) and
on a copy broken on purpose (at least one), so a rule that stopped looking would fail here. The
publish decision itself is tested in test_pages_gate.py; this file checks the wiring around it.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
WORKFLOWS = ROOT / ".github" / "workflows"
ACTIONS = ROOT / ".github" / "actions"
REMOTE_USES = re.compile(r"^(?P<what>[\w.-]+/[\w./-]+)@(?P<ref>\S+)$")
PINNED = re.compile(r"[0-9a-f]{40}")
VERSION_COMMENT = re.compile(r"@[0-9a-f]{40}['\"]? # v\d+(\.\d+)*$")
# Only these may be granted, and only these jobs may write to Pages or ask for an OIDC token.
ALLOWED_PERMISSIONS = {"contents": "read", "pull-requests": "read"}
PAGES_ONLY = {"pages": "write", "id-token": "write"}
PUBLISH_IF = (
    "needs.gate.outputs.publish == 'true' && "
    "needs.gate.outputs.attempt == format('{0}', github.run_attempt)"
)
DRY_RUN_IF = "github.event_name == 'workflow_dispatch' && inputs.mode == 'dry-run'"
# The one job that may write to Pages or ask for an OIDC token, by file and name.
PAGES_DEPLOY = ("pages.yml", "deploy")


def load(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), path
    # YAML 1.1 reads the key `on` as True; give it its name back.
    if True in data:
        data["on"] = data.pop(True)
    return data


def files(root: Path = ROOT) -> list[Path]:
    """Every workflow and local action GitHub would read, whichever of its extensions."""
    workflows = root / ".github" / "workflows"
    actions = root / ".github" / "actions"
    return sorted(
        [
            *workflows.glob("*.yml"),
            *workflows.glob("*.yaml"),
            *actions.glob("*/action.yml"),
            *actions.glob("*/action.yaml"),
        ]
    )


def steps_of(doc: dict[str, Any]) -> Iterator[dict[str, Any]]:
    if "runs" in doc:
        yield from doc["runs"].get("steps", [])
    for job in doc.get("jobs", {}).values():
        yield from job.get("steps", [])


def uses_of(doc: dict[str, Any]) -> Iterator[str]:
    for job in doc.get("jobs", {}).values():
        if "uses" in job:
            yield job["uses"]
    for step in steps_of(doc):
        if "uses" in step:
            yield step["uses"]


# --- the rules ------------------------------------------------------------------------------


def unpinned(doc: dict[str, Any]) -> list[str]:
    """Every remote action is pinned to a full commit SHA; local ones (./) are part of the repo."""
    problems = []
    for uses in uses_of(doc):
        if uses.startswith("./"):
            continue
        match = REMOTE_USES.match(uses)
        if not match or not PINNED.fullmatch(match["ref"]):
            problems.append(uses)
    return problems


def unversioned(text: str) -> list[str]:
    """A SHA pin carries its version as a comment, which Dependabot reads and updates."""
    return [
        line.strip()
        for line in text.splitlines()
        if re.search(r"uses: ['\"]?\w[\w.-]*/", line) and not VERSION_COMMENT.search(line.rstrip())
    ]


def loose_permissions(doc: dict[str, Any], *, file: str) -> list[str]:
    """Nothing by default; each job names what it needs, from a short list. Pages and OIDC
    rights belong to one job of one file (PAGES_DEPLOY), never to a namesake elsewhere."""
    if "jobs" not in doc:
        return []
    problems = []
    if doc.get("permissions") != {}:
        problems.append(f"top-level permissions are {doc.get('permissions')!r}, not {{}}")
    for name, job in doc["jobs"].items():
        granted = job.get("permissions")
        if not isinstance(granted, dict):
            problems.append(f"{name}: no explicit permissions")
            continue
        pages = (file, name) == PAGES_DEPLOY
        allowed = {**ALLOWED_PERMISSIONS, **(PAGES_ONLY if pages else {})}
        for scope, level in granted.items():
            if allowed.get(scope) != level:
                problems.append(f"{name}: {scope}: {level}")
    return problems


def persisted_credentials(doc: dict[str, Any]) -> list[str]:
    """No checkout leaves the token in .git/config for later steps."""
    return [
        step["uses"]
        for step in steps_of(doc)
        if str(step.get("uses", "")).startswith("actions/checkout@")
        and (step.get("with") or {}).get("persist-credentials") is not False
    ]


def pages_wiring(doc: dict[str, Any]) -> list[str]:
    """Build and deploy run only on the gate's word, after the checks; the dry run never deploys."""
    jobs = doc["jobs"]
    problems = []
    checks = jobs["checks"]
    if checks.get("uses") != "./.github/workflows/ci.yml":
        problems.append("checks does not call ci.yml")
    if "secrets" in checks:
        problems.append("checks passes secrets to ci.yml")
    if jobs["gate"].get("permissions") != {"contents": "read"}:
        problems.append("gate has more than contents: read")
    if set(jobs["build"].get("needs", [])) != {"checks", "gate"}:
        problems.append(f"build needs {jobs['build'].get('needs')}")
    if set(jobs["deploy"].get("needs", [])) != {"checks", "gate", "build"}:
        problems.append(f"deploy needs {jobs['deploy'].get('needs')}")
    for name in ("build", "deploy"):
        if jobs[name].get("if") != PUBLISH_IF:
            problems.append(f"{name} runs on {jobs[name].get('if')!r}")
    # One queue for the whole run: a queue per job lets another run in between build and deploy.
    queue = doc.get("concurrency") or {}
    if queue.get("group") != "pages" or queue.get("cancel-in-progress") is not False:
        problems.append("the run is not in the pages queue")
    for name, job in jobs.items():
        if "concurrency" in job:
            problems.append(f"{name} takes a queue of its own")
    # The gate runs on the project's Python: the runner's python3 is older than the script.
    gate_steps = jobs["gate"].get("steps", [])
    setup = [
        i
        for i, s in enumerate(gate_steps)
        if str(s.get("uses", "")).startswith("actions/setup-python@")
    ]
    run = [i for i, s in enumerate(gate_steps) if "pages_gate.py" in str(s.get("run", ""))]
    if not setup or not run or setup[0] > run[0]:
        problems.append("gate does not set up Python before the script")
    elif (gate_steps[setup[0]].get("with") or {}).get("python-version-file") != ".python-version":
        problems.append("gate's Python is not the project's")
    if jobs["deploy"].get("environment", {}).get("name") != "github-pages":
        problems.append("deploy is not in the github-pages environment")
    dry = jobs["dry-run"]
    if dry.get("permissions") != {"contents": "read"}:
        problems.append("dry-run has more than contents: read")
    if dry.get("if") != DRY_RUN_IF:
        problems.append(f"dry-run runs on {dry.get('if')!r}")
    if dry.get("needs") != ["checks"]:
        problems.append(f"dry-run needs {dry.get('needs')}")
    # Only the quality gates may build with provisional files; publishing never does.
    for step in jobs["build"].get("steps", []):
        builds = step.get("uses") == "./.github/actions/build-site"
        if builds and (step.get("with") or {}).get("allow-provisional", "false") != "false":
            problems.append("the publishing build allows provisional files")
    gate_outputs = jobs["gate"].get("outputs", {})
    if gate_outputs.get("attempt") != "${{ steps.decide.outputs.attempt }}":
        problems.append("gate does not pass on its attempt")
    if any("pages" in str(uses) for uses in (s.get("uses", "") for s in dry.get("steps", []))):
        problems.append("dry-run uses a Pages action")
    on = doc["on"]
    if on.get("push", {}).get("branches") != ["main"]:
        problems.append("push is not limited to main")
    return problems


def ci_is_callable(doc: dict[str, Any]) -> list[str]:
    problems = []
    browser = doc.get("jobs", {}).get("browser")
    if browser is None:
        problems.append("ci.yml has no browser job")
    else:
        steps = browser.get("steps", [])
        build = [s for s in steps if s.get("uses") == "./.github/actions/build-site"]
        if not build or (build[0].get("with") or {}).get("allow-provisional") != "true":
            problems.append("the browser job does not build like the quality gate")
        runs = " ".join(str(s.get("run", "")) for s in steps)
        for command in (
            "pytest -m e2e --no-cov",
            "python scripts/lighthouse_ci.py",
            "--root e2e-artifacts/approved-site/build",
        ):
            if command not in runs:
                problems.append(f"the browser job does not run {command}")
    if "workflow_call" not in doc["on"]:
        problems.append("ci.yml cannot be called")
    if not str(doc.get("concurrency", {}).get("group", "")).startswith("${{ github.workflow }}"):
        problems.append("ci.yml's queue does not carry the workflow's name")
    return problems


# --- on the real files ------------------------------------------------------------------------


def test_the_workflows_and_actions_are_the_expected_ones() -> None:
    names = [str(p.relative_to(ROOT)).replace("\\", "/") for p in files()]
    assert sorted(names) == [
        ".github/actions/build-site/action.yml",
        ".github/workflows/ci.yml",
        ".github/workflows/pages.yml",
    ]


@pytest.mark.parametrize(
    "path", files(), ids=lambda p: p.name if p.name != "action.yml" else p.parent.name
)
def test_the_real_files_follow_every_rule(path: Path) -> None:
    doc = load(path)
    assert unpinned(doc) == []
    assert unversioned(path.read_text(encoding="utf-8")) == []
    assert loose_permissions(doc, file=path.name) == []
    assert persisted_credentials(doc) == []


def test_the_pages_workflow_is_wired_to_its_gate() -> None:
    assert pages_wiring(load(WORKFLOWS / "pages.yml")) == []


def test_ci_can_be_called_without_sharing_a_queue() -> None:
    assert ci_is_callable(load(WORKFLOWS / "ci.yml")) == []


def test_the_gate_reads_the_switches_and_the_inputs_from_the_environment() -> None:
    """Values from outside reach the script through env, never inside a shell command."""
    gate = load(WORKFLOWS / "pages.yml")["jobs"]["gate"]
    step = gate["steps"][-1]
    assert step["run"] == "python scripts/pages_gate.py"
    assert step["env"]["PUBLISH_SITE"] == "${{ vars.PUBLISH_SITE }}"
    assert step["env"]["APPROVED_SHA"] == "${{ inputs.approved_sha }}"
    for doc in (load(p) for p in files()):
        for each in steps_of(doc):
            assert "${{" not in str(each.get("run", "")), each.get("name")


# --- each rule catches its own break ----------------------------------------------------------


def broken_pages(change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    doc = copy.deepcopy(load(WORKFLOWS / "pages.yml"))
    change(doc)
    return doc


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d["jobs"]["build"].update({"if": "needs.gate.outputs.publish == 'true' || true"}),
        lambda d: d["jobs"]["deploy"].update({"if": "always()"}),
        lambda d: d["jobs"]["deploy"].update({"needs": ["checks", "gate"]}),
        lambda d: d["jobs"]["build"].update({"needs": ["gate"]}),
        lambda d: d["jobs"]["checks"].update({"secrets": "inherit"}),
        lambda d: d["jobs"]["checks"].update(
            {"uses": "someone/else/.github/workflows/ci.yml@main"}
        ),
        lambda d: d["jobs"]["gate"]["permissions"].update({"pull-requests": "read"}),
        lambda d: d["jobs"]["dry-run"]["permissions"].update({"pages": "write"}),
        lambda d: d["jobs"]["dry-run"].update({"if": "github.event_name == 'workflow_dispatch'"}),
        lambda d: d["jobs"]["deploy"].pop("environment"),
        lambda d: d["concurrency"].update({"cancel-in-progress": True}),
        lambda d: d.pop("concurrency"),
        lambda d: d["jobs"]["build"].update({"concurrency": {"group": "pages"}}),
        lambda d: d["on"]["push"].update({"branches": ["main", "release"]}),
        lambda d: d["jobs"]["dry-run"].update({"if": DRY_RUN_IF + " || true"}),
        lambda d: d["jobs"]["dry-run"].pop("needs"),
        lambda d: d["jobs"]["deploy"].update({"if": "needs.gate.outputs.publish == 'true'"}),
        lambda d: d["jobs"]["gate"]["outputs"].pop("attempt"),
        lambda d: d["jobs"]["gate"]["steps"].pop(1),
        lambda d: d["jobs"]["gate"]["steps"].insert(3, d["jobs"]["gate"]["steps"].pop(1)),
        lambda d: d["jobs"]["gate"]["steps"][1].update({"with": {"python-version": "3.12"}}),
    ],
    ids=[
        "build-or",
        "deploy-always",
        "deploy-without-build",
        "build-without-checks",
        "secrets-inherit",
        "remote-ci",
        "gate-extra",
        "dry-run-pages",
        "dry-run-any-mode",
        "no-environment",
        "cancel-run",
        "no-run-queue",
        "job-queue",
        "push-other-branch",
        "dry-run-or-true",
        "dry-run-without-checks",
        "deploy-any-attempt",
        "gate-without-attempt",
        "gate-no-python",
        "gate-python-after",
        "gate-other-python",
    ],
)
def test_a_broken_wiring_is_caught(change: Callable[[dict[str, Any]], None]) -> None:
    assert pages_wiring(broken_pages(change)) != []


@pytest.mark.parametrize(
    ("change", "file"),
    [
        (lambda d: d.update({"permissions": {"contents": "read"}}), "pages.yml"),
        (lambda d: d.pop("permissions"), "pages.yml"),
        (lambda d: d["jobs"]["build"]["permissions"].update({"id-token": "write"}), "pages.yml"),
        (lambda d: d["jobs"]["gate"]["permissions"].update({"contents": "write"}), "pages.yml"),
        (lambda d: d["jobs"]["gate"].pop("permissions"), "pages.yml"),
        # The same deploy job in another file: its Pages rights are no longer allowed.
        (lambda d: None, "ci.yml"),
    ],
    ids=[
        "top-level-grant",
        "no-top-level",
        "id-token-in-build",
        "write-contents",
        "no-job-grant",
        "deploy-in-another-file",
    ],
)
def test_a_loose_permission_is_caught(change: Callable[[dict[str, Any]], None], file: str) -> None:
    assert loose_permissions(broken_pages(change), file=file) != []


def test_an_unpinned_or_unversioned_action_is_caught() -> None:
    doc = broken_pages(
        lambda d: d["jobs"]["gate"]["steps"][0].update({"uses": "actions/checkout@v7"})
    )
    assert unpinned(doc) == ["actions/checkout@v7"]
    assert unpinned({"runs": {"steps": [{"uses": "owner/action@main"}]}}) == ["owner/action@main"]
    assert unpinned({"jobs": {"a": {"uses": "./.github/workflows/ci.yml"}}}) == []
    sha = "3d3c42e5aac5ba805825da76410c181273ba90b1"
    assert unversioned(f"      - uses: actions/checkout@{sha}\n") != []
    assert unversioned(f"      - uses: actions/checkout@{sha} # v7.0.1\n") == []
    assert unversioned(f'      - uses: "actions/checkout@{sha}"\n') != []
    assert unversioned(f"      - uses: 'actions/checkout@{sha}'\n") != []
    assert unversioned(f'      - uses: "actions/checkout@{sha}" # v7.0.1\n') == []


def test_a_checkout_that_keeps_its_token_is_caught() -> None:
    doc = broken_pages(lambda d: d["jobs"]["gate"]["steps"][0].pop("with"))
    assert persisted_credentials(doc) != []


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d["jobs"].pop("browser"),
        lambda d: d["jobs"]["browser"]["steps"][1].pop("with"),
        lambda d: d["jobs"]["browser"]["steps"].pop(3),
        lambda d: d["jobs"]["browser"].update(
            steps=[s for s in d["jobs"]["browser"]["steps"] if "lighthouse" not in str(s)]
        ),
        lambda d: d["jobs"]["browser"].update(
            steps=[s for s in d["jobs"]["browser"]["steps"] if "approved-site" not in str(s)]
        ),
    ],
    ids=[
        "no-browser-job",
        "strict-browser-build",
        "no-e2e",
        "no-lighthouse",
        "no-approved-lighthouse",
    ],
)
def test_a_missing_browser_gate_is_caught(change: Callable[[dict[str, Any]], None]) -> None:
    doc = copy.deepcopy(load(WORKFLOWS / "ci.yml"))
    change(doc)
    assert ci_is_callable(doc) != []


def test_a_publishing_build_with_provisional_files_is_caught() -> None:
    doc = broken_pages(
        lambda d: d["jobs"]["build"]["steps"][1].update({"with": {"allow-provisional": "true"}})
    )
    assert pages_wiring(doc) != []


def test_ci_without_its_call_or_queue_is_caught() -> None:
    doc = copy.deepcopy(load(WORKFLOWS / "ci.yml"))
    doc["on"].pop("workflow_call")
    doc["concurrency"]["group"] = "ci-${{ github.ref }}"
    assert len(ci_is_callable(doc)) == 2


def test_a_yaml_workflow_is_checked_too(tmp_path: Path) -> None:
    """GitHub reads .yaml as well as .yml: a workflow under the other extension is not skipped."""
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    extra = workflows / "extra.yaml"
    extra.write_text(
        "on: push\npermissions: {}\njobs:\n  a:\n    runs-on: ubuntu-24.04\n"
        "    permissions: {contents: read}\n    steps:\n      - uses: actions/checkout@v7\n",
        encoding="utf-8",
    )
    assert files(tmp_path) == [extra]
    assert unpinned(load(extra)) == ["actions/checkout@v7"]


def test_the_build_checks_its_tree_with_the_tested_script() -> None:
    steps = load(ACTIONS / "build-site" / "action.yml")["runs"]["steps"]
    assert steps[-1]["run"] == "uv run python scripts/check_publish_tree.py build"


UPLOADED = {
    "e2e-artifacts/screenshots/",
    "e2e-artifacts/axe-incomplete/",
    "e2e-artifacts/lighthouse/",
    "e2e-artifacts/lighthouse-approved/",
    "e2e-artifacts/approved-site/build/",
}


def uploaded_paths(doc: dict[str, Any]) -> set[str]:
    steps = doc["jobs"]["browser"]["steps"]
    upload = next(s for s in steps if str(s.get("uses", "")).startswith("actions/upload-artifact@"))
    return {line.strip() for line in str(upload["with"]["path"]).splitlines() if line.strip()}


def test_the_browser_report_holds_outputs_only() -> None:
    """Review SEC-1: the upload names each output folder; never e2e-artifacts/ as a whole,
    never the approved build's inputs."""
    assert uploaded_paths(load(WORKFLOWS / "ci.yml")) == UPLOADED


def test_a_planted_input_is_not_in_the_upload_selection(tmp_path: Path) -> None:
    """A marker only in an input folder is outside every uploaded path."""
    planted = tmp_path / "e2e-artifacts" / "approved-site" / "content" / "copy" / "home.yaml"
    planted.parent.mkdir(parents=True)
    planted.write_text("marker: ZZ-SYNTHETIC-INPUT-MARKER\n", encoding="utf-8")
    shipped = [
        path
        for folder in uploaded_paths(load(WORKFLOWS / "ci.yml"))
        for path in (tmp_path / folder).rglob("*")
    ]
    assert planted not in shipped
    widened = {"e2e-artifacts/"}
    assert planted in [p for folder in widened for p in (tmp_path / folder).rglob("*")]
