"""The local server for the browser tests and Lighthouse CI (scripts/serve_build.py)."""

from __future__ import annotations

import gzip
import http.client
import importlib.util
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "serve_build.py"


@pytest.fixture(scope="module")
def serve() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("serve_build", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["serve_build"] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules["serve_build"]


@pytest.fixture
def site(tmp_path: Path) -> Path:
    build = tmp_path / "build"
    (build / "resume").mkdir(parents=True)
    (build / "static").mkdir()
    (build / "index.html").write_text("<p>home</p>" * 50, encoding="utf-8")
    (build / "resume" / "index.html").write_text("<p>resume</p>", encoding="utf-8")
    (build / "404.html").write_text("<p>not found page</p>", encoding="utf-8")
    (build / "static" / "site.css").write_text("body{margin:0}" * 50, encoding="utf-8")
    (build / "static" / "replay.js").write_text("let a = 1;" * 50, encoding="utf-8")
    (build / "static" / "logo.png").write_bytes(b"\x89PNG not really")
    (tmp_path / "outside.txt").write_text("synthetic secret outside build", encoding="utf-8")
    return build


@pytest.fixture
def server(serve: ModuleType, site: Path) -> Iterator[int]:
    running, _ = serve.serve_in_thread(site)
    yield running.server_port
    running.shutdown()
    running.server_close()


def get(port: int, path: str, *, gzip_ok: bool = True) -> http.client.HTTPResponse:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {"Accept-Encoding": "gzip, deflate"} if gzip_ok else {}
    connection.request("GET", path, headers=headers)
    return connection.getresponse()


@pytest.mark.parametrize(
    ("path", "kind"),
    [
        ("/", "text/html"),
        ("/resume/", "text/html"),
        ("/static/site.css", "text/css"),
        ("/static/replay.js", "text/javascript"),
    ],
)
def test_text_is_gzipped_when_the_browser_accepts_it(server: int, path: str, kind: str) -> None:
    response = get(server, path)
    assert response.status == 200
    assert response.getheader("Content-Encoding") == "gzip"
    assert response.getheader("Content-Type", "").startswith(kind)
    assert response.getheader("Vary") == "Accept-Encoding"
    assert gzip.decompress(response.read())


def test_without_gzip_the_bytes_are_plain(server: int) -> None:
    response = get(server, "/static/site.css", gzip_ok=False)
    assert response.getheader("Content-Encoding") is None
    assert response.read().startswith(b"body{margin:0}")


@pytest.mark.parametrize(
    ("header", "gzipped"),
    [
        ("gzip", True),
        ("GZIP", True),
        ("deflate, gzip;q=0.5", True),
        ("gzip;q=1.0, br", True),
        ("*", True),
        ("gzip;q=0", False),
        ("gzip; q=0.0", False),
        ("*, gzip;q=0", False),
        ("*;q=0", False),
        ("deflate, br", False),
        ("", False),
        ("gzip;q=nonsense", False),
    ],
)
def test_the_encoding_header_is_read_as_tokens_and_weights(
    serve: ModuleType, header: str, gzipped: bool
) -> None:
    """Not a substring search: `gzip;q=0` refuses gzip, and case does not matter."""
    assert serve.accepts_gzip(header) is gzipped


def test_a_refused_gzip_is_not_sent(server: int) -> None:
    connection = http.client.HTTPConnection("127.0.0.1", server, timeout=5)
    connection.request("GET", "/static/site.css", headers={"Accept-Encoding": "gzip;q=0"})
    response = connection.getresponse()
    assert response.getheader("Content-Encoding") is None
    assert response.read().startswith(b"body{margin:0}")


def test_images_are_not_recompressed(server: int) -> None:
    response = get(server, "/static/logo.png")
    assert response.getheader("Content-Encoding") is None
    assert response.getheader("Content-Type") == "image/png"


@pytest.mark.parametrize(
    "path",
    [
        "/missing/",
        "/../outside.txt",
        "/%2e%2e/outside.txt",
        "/static/%2e%2e/%2e%2e/outside.txt",
        "/static/..%2f..%2foutside.txt",
        "/..\\outside.txt",
        "/static/%5c..%5c..%5coutside.txt",
        "//outside.txt",
    ],
)
def test_nothing_outside_the_root_and_a_missing_path_is_the_404_page(
    server: int, path: str
) -> None:
    """GitHub Pages answers a missing path with 404.html and status 404; so does this server,
    and a path that would leave build/ is just missing."""
    response = get(server, path, gzip_ok=False)
    assert response.status == 404
    body = response.read()
    assert body == b"<p>not found page</p>"
    assert b"secret" not in body


def test_head_sends_no_body(server: int) -> None:
    connection = http.client.HTTPConnection("127.0.0.1", server, timeout=5)
    connection.request("HEAD", "/")
    response = connection.getresponse()
    assert response.status == 200
    assert response.read() == b""


def test_it_listens_on_the_loopback_only(serve: ModuleType, site: Path) -> None:
    running = serve.make_server(site)
    try:
        assert running.server_address[0] == "127.0.0.1"
    finally:
        running.server_close()


def test_the_command_refuses_a_folder_without_a_site(serve: ModuleType, tmp_path: Path) -> None:
    assert serve.main([str(tmp_path)]) == 2
