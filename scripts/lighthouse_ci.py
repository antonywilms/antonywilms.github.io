"""Run Lighthouse CI on the build, served the way GitHub Pages serves it (ADR-0012).

Lighthouse measures transferred bytes, so the server it measures must compress as GitHub Pages
does. This script serves ``build/`` (scripts/serve_build.py) on the port lighthouserc.json names,
asks every page it will measure for gzip, and stops before the first Lighthouse run if any answer
comes back uncompressed. Then it runs ``lhci autorun`` with Playwright's Chromium.

Usage (CI's browser job and scripts/check.py):
    uv run python scripts/lighthouse_ci.py              # build/, every published page
    uv run python scripts/lighthouse_ci.py --root e2e-artifacts/approved-site/build \
        --path / --path /work/nutriapp/ --out e2e-artifacts/lighthouse-approved
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os

# Runs one fixed developer command; no user input reaches it.
import subprocess  # nosec B404
import sys
import threading
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
CONFIG = ROOT / "lighthouserc.json"
PORT = 8790
BASE = f"http://127.0.0.1:{PORT}"
PATHS = ("/", "/resume/", "/work/quizlive/", "/404.html")
# Pages a build holds only once they may be shown (apps.core.static_build.CONDITIONAL_ROUTES):
# measured whenever the build holds them, which check_publish_tree.py ties to the same rule.
CONDITIONAL_PATHS = ("/work/nutriapp/",)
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


def probe(base: str, opener: Opener | None = None, paths: Sequence[str] = PATHS) -> list[str]:
    """The pages Lighthouse will measure that do not come back gzipped."""
    open_url = opener or (lambda r: urllib.request.urlopen(r, timeout=10))  # noqa: S310  # nosec B310
    problems = []
    for path in paths:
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


def run_config(paths: Sequence[str], out: Path) -> Path:
    """lighthouserc.json with this run's pages and report folder: its assertions and budgets
    are the same for every build measured (ADR-0012)."""
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    config["ci"]["collect"]["url"] = [BASE + path for path in paths]
    config["ci"]["upload"]["outputDir"] = out.as_posix()
    target = ROOT / ".lighthouseci" / "run-config.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return target


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=BUILD, help="the built site (build/)")
    parser.add_argument(
        "--path", action="append", dest="paths", help="a page to measure (repeat; default: all)"
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "e2e-artifacts" / "lighthouse", help="report folder"
    )
    args = parser.parse_args(argv)
    args.paths = tuple(args.paths or default_paths(args.root))
    return args


def default_paths(root: Path) -> tuple[str, ...]:
    """Every page the build publishes: the fixed ones, and each conditional one it holds."""
    held = tuple(p for p in CONDITIONAL_PATHS if (root / p.strip("/") / "index.html").is_file())
    return PATHS + held


def main(
    argv: Sequence[str] = (),
    *,
    run: Callable[..., Any] = subprocess.run,
    find_chrome: Callable[[], str | None] = chrome_path,
    opener: Opener | None = None,
) -> int:
    args = parse(argv)
    root: Path = args.root
    if not (root / "index.html").is_file():
        print(f"{root} holds no site: run build_static first")
        return 2
    server = load_server().make_server(root, PORT)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        problems = probe(BASE, opener, args.paths)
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
        config = run_config(args.paths, args.out)
        completed = run(
            [str(LHCI), "autorun", f"--config={config}"], cwd=ROOT, env=env, check=False
        )
        return int(completed.returncode)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
