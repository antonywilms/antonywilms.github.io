"""Browser tests of the published build (ADR-0012).

They run against ``build/`` exactly as ``build_static`` wrote it, served by
``scripts/serve_build.py`` the way GitHub Pages serves it (gzip, 404.html). Run them with::

    export DJANGO_SETTINGS_MODULE=config.settings.static
    uv run python manage.py build_static --allow-provisional
    uv run pytest -m e2e --no-cov

Every page fixture listens for console errors, uncaught exceptions and Content Security Policy
violations from the first byte, so a test that only looks at layout still fails on any of them.
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Browser, BrowserContext, Page

ROOT = Path(__file__).resolve().parents[4]
BUILD = ROOT / "build"
AXE = ROOT / "node_modules" / "axe-core" / "axe.min.js"
ARTIFACTS = ROOT / "e2e-artifacts"

# Every page the real build holds. The nutriapp case study is a conditional route (ADR-0008): it
# joins the layout and axe runs whenever the build has it (review 7d-3 AC-5).
PAGES = ("/", "/resume/", "/work/quizlive/", "/404.html") + (
    ("/work/nutriapp/",) if (BUILD / "work" / "nutriapp" / "index.html").is_file() else ()
)

# Collected in the page before any of its own scripts run; the listener is installed by the
# browser, not by the page, so the CSP does not apply to it.
LISTEN = """
window.__cspViolations = [];
document.addEventListener("securitypolicyviolation", (e) => {
  window.__cspViolations.push(`${e.violatedDirective} ${e.blockedURI}`);
});
"""


def _load_server() -> Any:
    spec = importlib.util.spec_from_file_location(
        "serve_build", ROOT / "scripts" / "serve_build.py"
    )
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["serve_build"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def site() -> Iterator[str]:
    if not (BUILD / "index.html").is_file():
        pytest.fail("build/ holds no site: run build_static first (see this file's docstring)")
    server, url = _load_server().serve_in_thread(BUILD)
    yield url
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="session")
def artifacts() -> Path:
    (ARTIFACTS / "screenshots").mkdir(parents=True, exist_ok=True)
    return ARTIFACTS


@dataclass
class Watched:
    """A page and what went wrong on it."""

    page: Page
    console_errors: list[str] = field(default_factory=list)
    page_errors: list[str] = field(default_factory=list)

    def csp_violations(self) -> list[str]:
        # The listener is a script: with JavaScript off there is none, and nothing to read.
        if not self.page.context.pages or self.page.is_closed():
            return []
        try:
            return list(self.page.evaluate("window.__cspViolations || []"))
        except Exception:  # noqa: BLE001  # a page without scripts cannot answer
            return []

    def problems(self) -> list[str]:
        return [*self.console_errors, *self.page_errors, *self.csp_violations()]


def open_context(
    browser: Browser, *, width: int, reduced: bool = False, javascript: bool = True
) -> BrowserContext:
    context = browser.new_context(
        viewport={"width": width, "height": 900},
        reduced_motion="reduce" if reduced else "no-preference",
        java_script_enabled=javascript,
    )
    context.add_init_script(LISTEN)
    if AXE.is_file():
        context.add_init_script(path=str(AXE))
    return context


def watch(context: BrowserContext) -> Watched:
    page = context.new_page()
    watched = Watched(page)
    page.on(
        "console",
        lambda message: (
            watched.console_errors.append(message.text) if message.type == "error" else None
        ),
    )
    page.on("pageerror", lambda error: watched.page_errors.append(str(error)))
    return watched


def visitor(browser: Browser, base: str) -> Iterator[Any]:
    """``visit(path, width=..., reduced=..., javascript=...)`` opens a watched page of ``base``."""
    contexts: list[BrowserContext] = []
    pages: list[Watched] = []

    def open_page(
        path: str, *, width: int = 390, reduced: bool = False, javascript: bool = True
    ) -> Watched:
        context = open_context(browser, width=width, reduced=reduced, javascript=javascript)
        contexts.append(context)
        watched = watch(context)
        pages.append(watched)
        watched.page.goto(base + path, wait_until="load")
        watched.page.evaluate("document.fonts.ready") if javascript else None
        return watched

    yield open_page
    # Checked once the test is done, so an error a click or a keypress causes counts as much
    # as one during loading.
    problems = [problem for watched in pages for problem in watched.problems()]
    for context in contexts:
        context.close()
    if problems:
        pytest.fail(f"errors on the page: {problems}")


@pytest.fixture
def visit(browser: Browser, site: str) -> Iterator[Any]:
    """A watched page of the real build."""
    yield from visitor(browser, site)


# The approved build (item 7d, reviews R2-5 and AC-11): a build where nutriapp's case study is
# ready, from content whose every word about nutriapp is invented (content.invented_nutriapp).
# Being fiction, it may go to the CI artifact, and Lighthouse measures it
# (scripts/lighthouse_ci.py --root e2e-artifacts/approved-site/build).
APPROVED = ARTIFACTS / "approved-site"


@pytest.fixture(scope="session")
def approved_build(tmp_path_factory: pytest.TempPathFactory) -> Path:
    import shutil

    from django.test import override_settings

    from apps.core.static_build import build_site
    from apps.core.tests.content import invented_nutriapp

    shutil.rmtree(APPROVED, ignore_errors=True)
    # The inputs (a copy of the real copy, edited) stay in a temporary folder, never in
    # e2e-artifacts: only the built pages may reach the CI artifact (review SEC-1).
    facts, copy_dir = invented_nutriapp(tmp_path_factory.mktemp("invented-inputs"))
    out = APPROVED / "build"
    with override_settings(
        FACTS_FILE=facts,
        COPY_DIR=copy_dir,
        FACTS_SHOW_DRAFTS=False,
        DEBUG=False,
        STATIC_BUILD=True,
        STATIC_BUILD_DIR=out,
        STATIC_ROOT=out / "static",
        STORAGES={
            "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
            "staticfiles": {
                "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
            },
        },
    ):
        report = build_site(out, allowed_dir=out, allow_provisional=True)
    assert "/work/nutriapp/" in [page.url for page in report.pages]
    return out


@pytest.fixture(scope="session")
def approved_site(approved_build: Path) -> Iterator[str]:
    server, url = _load_server().serve_in_thread(approved_build)
    yield url
    server.shutdown()
    server.server_close()


@pytest.fixture
def visit_approved(browser: Browser, approved_site: str) -> Iterator[Any]:
    """A watched page of the approved build."""
    yield from visitor(browser, approved_site)
