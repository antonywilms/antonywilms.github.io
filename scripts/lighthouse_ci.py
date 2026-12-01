"""Run Lighthouse CI on the build, served the way GitHub Pages serves it (ADR-0012).

Lighthouse measures transferred bytes, so the server it measures must compress as GitHub Pages
does. This script serves ``build/`` (scripts/serve_build.py) on the port lighthouserc.json names,
asks every page it will measure for gzip, and stops before the first Lighthouse run if any answer
comes back uncompressed. Then it runs ``lhci autorun`` with Playwright's Chromium.

Usage (CI's browser job and scripts/check.py):
    uv run python scripts/lighthouse_ci.py
"""

from __future__ import annotations

import importlib.util
import json
import os

# Runs one fixed developer command; no user input reaches it.
import subprocess  # nosec B404
import sys
import threading
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
CONFIG = ROOT / "lighthouserc.json"
PORT = 8790
BASE = f"http://127.0.0.1:{PORT}"
PATHS = ("/", "/resume/", "/work/quizlive/", "/404.html")
LHCI = ROOT / "node_modules" / ".bin" / ("lhci.cmd" if os.name == "nt" else "lhci")

Opener = Callable[[urllib.request.Request], Any]


def load_server() -> Any:
    spec = importlib.util.spec_from_file_location(
        "serve_build", ROOT / "scripts" / "serve_build.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("scripts/serve_build.py cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules["serve_build"] = module
    spec.loader.exec_module(module)
    return module


def probe(base: str, opener: Opener | None = None) -> list[str]:
    """The pages Lighthouse will measure that do not come back gzipped."""
    open_url = opener or (lambda r: urllib.request.urlopen(r, timeout=10))  # noqa: S310  # nosec B310
    problems = []
    for path in PATHS:
        request = urllib.request.Request(base + path, headers={"Accept-Encoding": "gzip"})  # noqa: S310
        try:
            with open_url(request) as response:
                encoding = response.headers.get("Content-Encoding")
        except OSError as error:
            problems.append(f"{path}: {error}")
            continue
        if encoding != "gzip":
            problems.append(f"{path}: Content-Encoding is {encoding!r}, not gzip")
    return problems


def chrome_path() -> str | None:
    """Playwright's Chromium, the browser the browser tests use."""
    try:
        # Imported here: only a Lighthouse run needs it.
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    with sync_playwright() as playwright:
        path = Path(playwright.chromium.executable_path)
    return str(path) if path.exists() else None


def configured_urls() -> list[str]:
    return list(json.loads(CONFIG.read_text(encoding="utf-8"))["ci"]["collect"]["url"])


def main(
    *,
    run: Callable[..., Any] = subprocess.run,
    find_chrome: Callable[[], str | None] = chrome_path,
    opener: Opener | None = None,
) -> int:
    if not (BUILD / "index.html").is_file():
        print("build/ holds no site: run build_static first")
        return 2
    if configured_urls() != [BASE + path for path in PATHS]:
        print(f"lighthouserc.json must measure {BASE} at {', '.join(PATHS)}")
        return 2
    server = load_server().make_server(BUILD, PORT)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        problems = probe(BASE, opener)
        if problems:
            print("Not measuring: the server does not compress like GitHub Pages.")
            for problem in problems:
                print(f"  {problem}")
            return 1
        chrome = find_chrome()
        if chrome is None:
            print("Playwright's Chromium is missing: run `uv run playwright install chromium`")
            return 2
        env = {**os.environ, "LHCI_COLLECT__CHROME_PATH": chrome}
        completed = run([str(LHCI), "autorun"], cwd=ROOT, env=env, check=False)
        return int(completed.returncode)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    sys.exit(main())
