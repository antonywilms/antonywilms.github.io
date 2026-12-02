"""The Lighthouse CI wrapper (scripts/lighthouse_ci.py): no measurement without gzip."""

from __future__ import annotations

import importlib.util
import sys
import threading
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "lighthouse_ci.py"


@pytest.fixture(scope="module")
def wrapper() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("lighthouse_ci", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["lighthouse_ci"] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules["lighthouse_ci"]


@pytest.fixture
def built(wrapper: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """A synthetic build/, so these tests never depend on a real one (none in a clean checkout)."""
    (tmp_path / "index.html").write_text("<p>home</p>", encoding="utf-8")
    monkeypatch.setattr(wrapper, "BUILD", tmp_path)
    return tmp_path


class Answer:
    def __init__(self, encoding: str | None) -> None:
        self.headers = {"Content-Encoding": encoding} if encoding else {}

    def __enter__(self) -> Answer:
        return self

    def __exit__(self, *args: object) -> None:
        return None


def answering(encodings: dict[str, str | None]) -> Any:
    def opener(request: Any) -> Answer:
        path = request.full_url.split(":8790", 1)[1]
        return Answer(encodings.get(path, "gzip"))

    return opener


def test_each_run_measures_the_pages_it_probed(wrapper: ModuleType, tmp_path: Path) -> None:
    """The run's config is lighthouserc.json with this run's pages and report folder."""
    import json

    config = json.loads(wrapper.run_config(("/", "/work/nutriapp/"), tmp_path).read_text("utf-8"))
    assert config["ci"]["collect"]["url"] == [wrapper.BASE + "/", wrapper.BASE + "/work/nutriapp/"]
    assert config["ci"]["upload"] == {"target": "filesystem", "outputDir": tmp_path.as_posix()}
    base = json.loads(wrapper.CONFIG.read_text(encoding="utf-8"))
    assert config["ci"]["assert"] == base["ci"]["assert"]


def test_the_defaults_are_the_real_build_and_every_page(
    wrapper: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Review AC-8: a case study the build holds is measured; one it does not hold is not."""
    monkeypatch.setattr(wrapper, "BUILD", tmp_path)
    args = wrapper.parse([])
    assert args.root == tmp_path
    assert args.paths == wrapper.PATHS
    (tmp_path / "work" / "nutriapp").mkdir(parents=True)
    (tmp_path / "work" / "nutriapp" / "index.html").write_text("page", encoding="utf-8")
    assert wrapper.parse([]).paths == (*wrapper.PATHS, "/work/nutriapp/")
    approved = wrapper.parse(["--root", "x", "--path", "/", "--path", "/work/nutriapp/"])
    assert approved.paths == ("/", "/work/nutriapp/")


def test_every_page_gzipped_is_no_problem(wrapper: ModuleType) -> None:
    assert wrapper.probe(wrapper.BASE, answering({})) == []


@pytest.mark.parametrize("encoding", [None, "deflate", "br"])
def test_a_page_without_gzip_is_a_problem(wrapper: ModuleType, encoding: str | None) -> None:
    problems = wrapper.probe(wrapper.BASE, answering({"/resume/": encoding}))
    assert problems == [f"/resume/: Content-Encoding is {encoding!r}, not gzip"]


def test_an_unreachable_page_is_a_problem(wrapper: ModuleType) -> None:
    def opener(request: Any) -> Answer:
        raise ConnectionRefusedError("refused")

    assert len(wrapper.probe(wrapper.BASE, opener)) == len(wrapper.PATHS)


def test_no_lighthouse_run_without_gzip(
    wrapper: ModuleType, built: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The probe runs against the very server Lighthouse would measure; a miss stops it."""
    calls: list[Any] = []
    code = wrapper.main(
        run=lambda *a, **k: calls.append(a),
        find_chrome=lambda: "chrome",
        opener=answering({"/": None}),
    )
    assert code == 1
    assert calls == []
    assert "Not measuring" in capsys.readouterr().out


def test_with_gzip_lighthouse_runs_on_playwrights_chromium(
    wrapper: ModuleType, built: Path
) -> None:
    seen: dict[str, Any] = {}

    def run(command: list[str], **kwargs: Any) -> SimpleNamespace:
        seen["command"], seen["env"] = command, kwargs["env"]
        return SimpleNamespace(returncode=0)

    code = wrapper.main(run=run, find_chrome=lambda: "C:/chrome.exe", opener=answering({}))
    assert code == 0
    assert seen["command"][1] == "autorun"
    assert seen["command"][2].startswith("--config=")
    assert seen["env"]["LHCI_COLLECT__CHROME_PATH"] == "C:/chrome.exe"


def test_a_failed_lighthouse_assertion_fails_the_wrapper(wrapper: ModuleType, built: Path) -> None:
    code = wrapper.main(
        run=lambda *a, **k: SimpleNamespace(returncode=1),
        find_chrome=lambda: "chrome",
        opener=answering({}),
    )
    assert code == 1


def test_no_chromium_no_run(wrapper: ModuleType, built: Path) -> None:
    calls: list[Any] = []
    code = wrapper.main(
        run=lambda *a, **k: calls.append(a), find_chrome=lambda: None, opener=answering({})
    )
    assert code == 2
    assert calls == []


def test_the_real_probe_finds_the_real_server_compressing(wrapper: ModuleType) -> None:
    """The wrapper's own server answers its probe with gzip (needs build/)."""
    if not (wrapper.BUILD / "index.html").is_file():
        pytest.skip("no build/")
    server = wrapper.load_server().make_server(wrapper.BUILD, 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        assert wrapper.probe(f"http://127.0.0.1:{server.server_port}") == []
    finally:
        server.shutdown()
        server.server_close()


def test_main_needs_a_build(
    wrapper: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(wrapper, "BUILD", tmp_path)
    assert wrapper.main(run=lambda *a, **k: None, find_chrome=lambda: "c") == 2
