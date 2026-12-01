"""Serve the static build the way GitHub Pages does, for the browser tests and Lighthouse CI.

GitHub Pages compresses text with gzip and answers a missing path with the site's 404.html and
status 404 (ADR-0008). Python's http.server does neither, and both change what a browser test or
a Lighthouse run measures, so this small server adds them. It binds to 127.0.0.1 only and serves
files under its root only: a path that resolves outside the root is a 404.

Usage:
    uv run python scripts/serve_build.py build --port 8790
The browser tests start it in a thread (apps/core/tests/e2e/conftest.py).
"""

from __future__ import annotations

import argparse
import gzip
import mimetypes
import posixpath
import sys
import threading
import urllib.parse
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
# Compressed when the browser accepts gzip, as GitHub Pages does for text.
COMPRESSED = frozenset(
    {
        "text/html",
        "text/css",
        "text/javascript",
        "application/javascript",
        "application/json",
        "image/svg+xml",
        "application/pdf",
        "text/plain",
        "application/xml",
    }
)


def resolve(root: Path, url_path: str) -> Path | None:
    """The file a URL path names under ``root``, or None when it names nothing there or would
    leave the root (``..``, encoded or not, absolute and backslash paths)."""
    path = urllib.parse.unquote(urllib.parse.urlsplit(url_path).path)
    if "\\" in path or "\x00" in path:
        return None
    parts = [p for p in posixpath.normpath("/" + path).split("/") if p]
    if any(p in {".", ".."} for p in parts):
        return None
    candidate = root.joinpath(*parts)
    if path.endswith("/") or candidate.is_dir():
        candidate = candidate / "index.html"
    try:
        real = candidate.resolve(strict=True)
    except OSError:
        return None
    if not real.is_relative_to(root.resolve()) or not real.is_file():
        return None
    return real


def accepts_gzip(header: str) -> bool:
    """Whether an Accept-Encoding header accepts gzip: its token (any case) or ``*``, with a
    weight above zero. ``gzip;q=0`` refuses it, and an explicit gzip entry wins over ``*``."""
    weights: dict[str, float] = {}
    for part in header.split(","):
        token, _, params = part.strip().partition(";")
        token = token.strip().lower()
        if not token:
            continue
        weight = 1.0
        for param in params.split(";"):
            name, _, value = param.strip().partition("=")
            if name.strip().lower() == "q":
                try:
                    weight = float(value)
                except ValueError:
                    weight = 0.0
        weights[token] = weight
    if "gzip" in weights:
        return weights["gzip"] > 0
    return weights.get("*", 0.0) > 0


def content_type(path: Path) -> str:
    if path.suffix == ".js":
        return "text/javascript"
    guessed, _ = mimetypes.guess_type(path.name)
    return guessed or "application/octet-stream"


class Handler(BaseHTTPRequestHandler):
    root: Path

    def __init__(self, *args: object, root: Path, **kwargs: object) -> None:
        self.root = root
        super().__init__(*args, **kwargs)  # type: ignore[arg-type]

    def do_GET(self) -> None:
        self.answer(body=True)

    def do_HEAD(self) -> None:
        self.answer(body=False)

    def answer(self, *, body: bool) -> None:
        path = resolve(self.root, self.path)
        status = HTTPStatus.OK
        if path is None:
            status = HTTPStatus.NOT_FOUND
            path = resolve(self.root, "/404.html")
        data = path.read_bytes() if path else b"Not Found"
        kind = content_type(path) if path else "text/plain"
        encoding = None
        accepted = accepts_gzip(self.headers.get("Accept-Encoding", ""))
        if kind.split(";")[0] in COMPRESSED and accepted:
            data = gzip.compress(data, compresslevel=9, mtime=0)
            encoding = "gzip"
        self.send_response(status)
        self.send_header(
            "Content-Type", f"{kind}; charset=utf-8" if kind.startswith("text/") else kind
        )
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Vary", "Accept-Encoding")
        if encoding:
            self.send_header("Content-Encoding", encoding)
        self.end_headers()
        if body:
            self.wfile.write(data)

    def log_message(self, format: str, *args: object) -> None:  # the base signature
        return None


def make_server(root: Path, port: int = 0) -> ThreadingHTTPServer:
    """A server for ``root`` on 127.0.0.1; port 0 picks a free one (``server.server_port``)."""
    return ThreadingHTTPServer((HOST, port), partial(Handler, root=root.resolve()))


def serve_in_thread(root: Path) -> tuple[ThreadingHTTPServer, str]:
    server = make_server(root)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://{HOST}:{server.server_port}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=8790)
    args = parser.parse_args(argv)
    if not (args.root / "index.html").is_file():
        print(f"{args.root} holds no index.html: run build_static first")
        return 2
    server = make_server(args.root, args.port)
    # Lighthouse CI waits for this line (startServerReadyPattern in lighthouserc.json).
    print(f"Serving {args.root} at http://{HOST}:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
