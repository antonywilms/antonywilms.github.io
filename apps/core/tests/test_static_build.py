"""The guarantees of ``manage.py build_static`` (ADR-0008).

Integration tests build into a temporary directory with synthetic static files, synthetic facts
and the real ``ManifestStaticFilesStorage``, so they need no npm. The modules under test are
imported inside the test functions (not at collection) so that a failing test reports a failure
instead of an import error. Small checks of the link and weight logic run on hand-made trees.
"""

from __future__ import annotations

import copy
import gzip
import html
import io
import os
import re
import shutil
import subprocess  # nosec B404  # fixed argument lists, no user input
import sys
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest import mock

import pytest
import yaml
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.core.tests.content import (
    DRAFT_PROFILE_FACTS,
    FACTS,
    NUTRI_READY_FACTS,
    use_content,
)

ROOT = Path(__file__).resolve().parents[3]

CSS_A = "body{margin:0}@font-face{font-family:x;src:url(../fonts/aw-sans-roman.woff2)}"
CSS_B = "body{margin:1px}@font-face{font-family:x;src:url(../fonts/aw-sans-roman.woff2)}"

EXPECTED_CSP = {
    "default-src": ["'self'"],
    "script-src": ["'self'"],
    "style-src": ["'self'"],
    "img-src": ["'self'", "data:"],
    "font-src": ["'self'"],
    "connect-src": ["'self'"],
    "base-uri": ["'self'"],
    "form-action": ["'self'"],
    "object-src": ["'none'"],
}


@dataclass
class BuildEnv:
    out: Path
    src: Path
    templates: Path


def gz(data: bytes) -> int:
    return len(gzip.compress(data, compresslevel=9))


def write(root: Path, subpath: str, content: bytes | str) -> Path:
    target = root / subpath
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, str):
        target.write_text(content, encoding="utf-8")
    else:
        target.write_bytes(content)
    return target


def point_to_build(settings: Any, out: Path) -> None:
    settings.STATIC_BUILD_DIR = out
    settings.STATIC_ROOT = out / "static"


@pytest.fixture
def env(settings: Any, tmp_path: Path) -> BuildEnv:
    """Settings that mimic ``config.settings.static`` on top of the test settings."""
    src = tmp_path / "src"
    write(src, "dist/site.css", CSS_A)
    write(src, "fonts/aw-sans-roman.woff2", os.urandom(3000))
    write(src, "favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>')
    write(src, "img/antony-192.webp", os.urandom(2000))
    write(src, "img/social-card.png", os.urandom(1500))  # the og:image in base.html
    write(src, "js/replay.js", (ROOT / "static" / "js" / "replay.js").read_text(encoding="utf-8"))
    viewer = (ROOT / "static" / "js" / "viewer" / "viewer.js").read_text(encoding="utf-8")
    write(src, "js/viewer/viewer.js", viewer)
    # nutriapp's screens: the real case study draws them once their facts are approved.
    for shot in (ROOT / "static" / "img" / "nutriapp").glob("*.webp"):
        write(src, f"img/nutriapp/{shot.name}", shot.read_bytes())
    templates = tmp_path / "templates"
    templates.mkdir()
    use_content(settings, tmp_path / "content")
    out = tmp_path / "build"
    settings.STATIC_BUILD = True
    settings.FACTS_SHOW_DRAFTS = False
    settings.STATICFILES_DIRS = [src]
    settings.STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
    }
    point_to_build(settings, out)
    return BuildEnv(out=out, src=src, templates=templates)


def override_home(settings: Any, build_env: BuildEnv, body: str) -> None:
    """Replace the home page template with ``body`` (inside the base template's content)."""
    write(
        build_env.templates,
        "core/home.html",
        '{% extends "base.html" %}{% load static %}{% block content %}' + body + "{% endblock %}",
    )
    templates = copy.deepcopy(settings.TEMPLATES)
    templates[0]["DIRS"] = [build_env.templates, *templates[0]["DIRS"]]
    settings.TEMPLATES = templates


def build(build_env: BuildEnv, **kwargs: Any) -> Any:
    from apps.core.static_build import build_site

    # The synthetic stylesheet has no site fonts, so the PDF is drawn in a system font; the
    # font rule is tested on the real build (test_resume_pdf.py).
    kwargs.setdefault("pdf_font_prefix", None)
    return build_site(build_env.out, **kwargs)


def csp_content(page: str) -> str:
    match = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)"', page)
    assert match, "no CSP meta tag"
    return html.unescape(match.group(1))


def parse_csp(content: str) -> dict[str, list[str]]:
    directives = {}
    for part in content.split(";"):
        name, *values = part.split()
        directives[name] = values
    return directives


# --- the build writes the site ------------------------------------------------------------


def test_build_writes_pages_hashed_static_files_and_markers(env: BuildEnv) -> None:
    report = build(env)
    assert (env.out / "index.html").is_file()
    assert (env.out / "404.html").is_file()
    assert (env.out / ".nojekyll").is_file()
    page = (env.out / "index.html").read_text(encoding="utf-8")
    css_href = re.search(r'href="(/static/dist/site\.[0-9a-f]{12}\.css)"', page)
    assert css_href, "the stylesheet is not referenced by its hashed name"
    assert (env.out / css_href.group(1).lstrip("/")).is_file()
    assert not (env.out / "static" / "staticfiles.json").exists()
    assert not (env.out / "static" / "admin").exists()
    assert [p.url for p in report.pages] == ["/", "/resume/", "/work/quizlive/", "/404.html"]


def test_a_case_study_that_may_not_exist_is_left_out_not_failed(env: BuildEnv) -> None:
    """Without nutriapp's required facts the build passes, writes no page and says so."""
    report = build(env)
    assert report.left_out == ("/work/nutriapp/",)
    assert "/work/nutriapp/" not in [p.url for p in report.pages]
    assert not (env.out / "work" / "nutriapp").exists()
    for name in ("index.html", "resume/index.html", "work/quizlive/index.html"):
        assert "/work/nutriapp/" not in (env.out / name).read_text(encoding="utf-8"), name


def invented(env: BuildEnv, settings: Any, tmp_path: Path, **status: str) -> None:
    """The real copy and facts with nutriapp invented and its case study ready
    (content.invented_nutriapp); ``status`` changes facts, ``nutriapp_problem="draft"``."""
    import yaml

    from apps.core.tests.content import invented_nutriapp

    facts, settings.COPY_DIR = invented_nutriapp(tmp_path / "invented")
    raw = yaml.safe_load(facts.read_text(encoding="utf-8"))
    for fact in raw["facts"]:
        fact["status"] = status.get(fact["id"].replace("-", "_"), fact["status"])
    facts.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = facts
    # The real Experience section shows the organisations' logos.
    shutil.copytree(ROOT / "static" / "img" / "logos", env.src / "img" / "logos")


def pdf_links(path: Path) -> list[str]:
    from pypdf import PdfReader

    return [
        str(annotation.get_object()["/A"]["/URI"])
        for page in PdfReader(path).pages
        for annotation in page.get("/Annots", [])
        if "/URI" in annotation.get_object().get("/A", {})
    ]


def test_a_ready_case_study_is_published_and_linked(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """The page, Home's link, the résumé's link and the PDF's link annotation."""
    invented(env, settings, tmp_path)
    report = build(env, allow_provisional=True)
    assert report.left_out == ()
    assert "/work/nutriapp/" in [p.url for p in report.pages]
    page = (env.out / "work" / "nutriapp" / "index.html").read_text(encoding="utf-8")
    assert '<h1 class="case-name" id="case-name">Test Nutri</h1>' in page
    home = (env.out / "index.html").read_text(encoding="utf-8")
    assert 'href="/work/nutriapp/" class="link link-tap"' in home
    resume = (env.out / "resume" / "index.html").read_text(encoding="utf-8")
    assert '<a href="/work/nutriapp/" class="link resume-link">Case study</a>' in resume
    assert any(link.endswith("/work/nutriapp/") for link in pdf_links(env.out / "resume.pdf"))


def test_replay_approved_and_a_required_draft_publish_nothing_about_nutriapp(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """The main negative case: the replay's facts approved, the problem a draft.
    The build passes and writes nothing about nutriapp: no page, no panel, no JSON, no link."""
    invented(env, settings, tmp_path, nutriapp_problem="draft")
    report = build(env, allow_provisional=True)
    assert report.left_out == ("/work/nutriapp/",)
    assert not (env.out / "work" / "nutriapp").exists()
    home = (env.out / "index.html").read_text(encoding="utf-8")
    for absent in ("project-nutriapp", "nu-replay-data", "/work/nutriapp/", "Test Nutri"):
        assert absent not in home, absent
    resume = (env.out / "resume" / "index.html").read_text(encoding="utf-8")
    assert "Test Nutri" not in resume
    assert "/work/nutriapp/" not in resume
    assert not any(link.endswith("/work/nutriapp/") for link in pdf_links(env.out / "resume.pdf"))


@pytest.mark.parametrize("ready", [False, True])
def test_the_case_study_route_missing_from_the_urls_fails_in_either_state(
    env: BuildEnv, settings: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ready: bool
) -> None:
    """Classification comes before the readiness rule: a missing pattern always fails."""
    from django.urls import URLPattern, URLResolver, path

    from apps.core import static_build, views
    from apps.work import views as work_views

    if ready:
        invented(env, settings, tmp_path)
    patterns: list[URLPattern | URLResolver] = [
        path("", views.home, name="home"),
        path("resume/", views.resume, name="resume"),
        path("work/quizlive/", work_views.quizlive, name="work_quizlive"),
        path("resume.pdf", views.resume_pdf, name="resume_pdf"),
    ]
    original = static_build.classify_routes
    monkeypatch.setattr(static_build, "classify_routes", lambda: original(patterns))
    with pytest.raises(
        static_build.BuildError, match=r"missing from the URL configuration.*work_nutriapp"
    ):
        build(env, allow_provisional=True)


def test_a_ready_case_study_without_its_page_fails_the_build(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """Ready facts but no page copy: the page answers 404, which a ready route may not do."""
    from apps.core import static_build

    use_content(settings, tmp_path / "nutri", facts=NUTRI_READY_FACTS)
    with pytest.raises(static_build.BuildError, match=r"/work/nutriapp/ answered 404"):
        build(env)


def test_the_build_publishes_the_case_study(env: BuildEnv) -> None:
    """/work/quizlive/ is a published page, with its own title and its way back."""
    build(env)
    page = (env.out / "work" / "quizlive" / "index.html").read_text(encoding="utf-8")
    assert "<title>Test Quiz case study · Test Person</title>" in page
    assert '<h1 class="case-name" id="case-name">Test Quiz</h1>' in page
    assert "Quiz project claim text." in page
    assert "Draft claim text." not in page
    # The synthetic Home draws no Work section, so "Back to Work" goes to Home itself.
    assert '<a href="/" class="link link-tap">Back to Work</a>' in page
    # Every way in leads to it: the internal-link check passed, and the file is there.
    assert re.search(r'href="/static/dist/site\.[0-9a-f]{12}\.css"', page)


def test_a_case_study_without_a_visible_project_fails_the_build(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """While QuizLive's only fact is a draft its page is a 404, and the build stops
    rather than publish a site without the page its links point to."""
    from apps.core import static_build

    approved = (
        'claim: Quiz project claim text.\n    evidence: {type: self, ref: "test"}\n'
        "    public: true\n    status: approved"
    )
    assert FACTS.count(approved) == 1
    use_content(
        settings, tmp_path / "draft-project", facts=FACTS.replace(approved, approved[:-8] + "draft")
    )
    error = r"/work/quizlive/ answered 404, expected 200"
    with pytest.raises(static_build.BuildError, match=error):
        build(env)


def test_only_approved_facts_are_published(env: BuildEnv) -> None:
    build(env)
    for name in ("index.html", "resume/index.html", "work/quizlive/index.html", "404.html"):
        page = (env.out / name).read_text(encoding="utf-8")
        assert "draft-badge" not in page
        assert "Local preview" not in page
    home = (env.out / "index.html").read_text(encoding="utf-8")
    assert '<a href="https://evidence.example/approved" class="link">Approved</a> claim' in home
    assert "Draft claim text." not in home
    assert "Hidden claim text." not in home
    # A sentence that cites an approved and a draft fact is a draft as a whole.
    assert "Mixed approved and draft text." not in home


def test_draft_profile_is_not_published(env: BuildEnv, tmp_path: Path, settings: Any) -> None:
    use_content(settings, tmp_path / "draft-profile", facts=DRAFT_PROFILE_FACTS)
    build(env)
    home = (env.out / "index.html").read_text(encoding="utf-8")
    assert "Test Person" not in home
    assert "draft-badge" not in home


def test_build_refuses_a_draft_run(env: BuildEnv, settings: Any) -> None:
    from apps.core.static_build import BuildError

    settings.FACTS_SHOW_DRAFTS = True
    with pytest.raises(BuildError, match="draft"):
        build(env)


def test_build_refuses_without_the_static_marker(env: BuildEnv, settings: Any) -> None:
    from apps.core.static_build import BuildError

    settings.STATIC_BUILD = False
    with pytest.raises(BuildError, match=r"config\.settings\.static"):
        build(env)
    assert not env.out.exists()


def test_build_refuses_when_static_root_is_elsewhere(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    from apps.core.static_build import BuildError

    settings.STATIC_ROOT = tmp_path / "staticfiles"
    with pytest.raises(BuildError, match="STATIC_ROOT"):
        build(env)


# --- provisional files (ADR-0010) --------------------------------------------------------

LOGO_HEADER = """# Logos

| File | Organisation | Source | Added | Before launch | Status |
| --- | --- | --- | --- | --- | --- |
"""
LOGO_ROW_A = "| `a.png` | A | somewhere | 2026-11-22 | official file | {a} |\n"
LOGO_ROW_B = "| `b.svg` | B | somewhere | 2026-11-22 | official file | {b} |\n"
LOGO_TABLE = LOGO_HEADER + LOGO_ROW_A + LOGO_ROW_B


def write_logos(build_env: BuildEnv, readme: str | None, files: tuple[str, ...] = ()) -> None:
    """Logo files (synthetic bytes) and, unless ``readme`` is None, their README."""
    for name in files or ("a.png", "b.svg"):
        write(build_env.src, f"img/logos/{name}", os.urandom(200))
    if readme is not None:
        write(build_env.src, "img/logos/README.md", readme)


def test_build_refuses_provisional_logos(env: BuildEnv) -> None:
    from apps.core.static_build import BuildError

    write_logos(env, LOGO_TABLE.format(a="provisional", b="official"))
    with pytest.raises(BuildError, match=r"not cleared for publication.*: a\.png$"):
        build(env)
    assert not env.out.exists()


def test_official_logos_build(env: BuildEnv) -> None:
    write_logos(env, LOGO_TABLE.format(a="official", b="Official"))
    assert build(env).provisional == ()


def test_the_quality_gate_may_build_provisional_logos_and_says_so(env: BuildEnv) -> None:
    write_logos(env, LOGO_TABLE.format(a="provisional", b="Provisional"))
    assert build(env, allow_provisional=True).provisional == ("a.png", "b.svg")


# A registry the gate cannot read fails closed: an unreadable row could hide a provisional file.
# Each case also fails with --allow-provisional, which only lets provisional files through.
BROKEN_REGISTRIES = {
    "a row without backticks": LOGO_HEADER
    + "| a.png | A | somewhere | 2026-11-22 | official file | provisional |\n"
    + LOGO_ROW_B.format(b="official"),
    "a row without the closing pipe": LOGO_HEADER
    + "| `a.png` | A | somewhere | 2026-11-22 | official file | provisional\n"
    + LOGO_ROW_B.format(b="official"),
    "a row in an HTML comment": LOGO_HEADER
    + "<!-- | `a.png` | A | somewhere | 2026-11-22 | official file | provisional | -->\n"
    + LOGO_ROW_B.format(b="official"),
    "an unknown status": LOGO_TABLE.format(a="approved", b="official"),
    "a row with a missing cell": LOGO_HEADER
    + "| `a.png` | A | somewhere | official file | official |\n"
    + LOGO_ROW_B.format(b="official"),
    "a file with two rows": LOGO_TABLE.format(a="official", b="official")
    + LOGO_ROW_A.format(a="official"),
    "a row for a file that does not exist": LOGO_TABLE.format(a="official", b="official")
    + "| `c.png` | C | somewhere | 2026-11-22 | official file | official |\n",
    "a table without its separator row": LOGO_TABLE.format(a="official", b="official").replace(
        "| --- | --- | --- | --- | --- | --- |\n", ""
    ),
    "a table with other columns": LOGO_TABLE.format(a="official", b="official").replace(
        "| Status |", "| State |"
    ),
}


@pytest.mark.parametrize("allow_provisional", [False, True])
@pytest.mark.parametrize("case", sorted(BROKEN_REGISTRIES))
def test_an_unreadable_logo_registry_stops_the_build(
    env: BuildEnv, case: str, allow_provisional: bool
) -> None:
    from apps.core.static_build import BuildError

    write_logos(env, BROKEN_REGISTRIES[case])
    with pytest.raises(BuildError, match=r"img/logos/README\.md"):
        build(env, allow_provisional=allow_provisional)
    assert not env.out.exists()


@pytest.mark.parametrize("allow_provisional", [False, True])
def test_a_logo_without_a_row_stops_the_build(env: BuildEnv, allow_provisional: bool) -> None:
    from apps.core.static_build import BuildError

    write_logos(env, LOGO_TABLE.format(a="official", b="official"), ("a.png", "b.svg", "c.png"))
    with pytest.raises(BuildError, match=r"c\.png has no row"):
        build(env, allow_provisional=allow_provisional)


@pytest.mark.parametrize("allow_provisional", [False, True])
def test_logos_without_a_readme_stop_the_build(env: BuildEnv, allow_provisional: bool) -> None:
    from apps.core.static_build import BuildError

    write_logos(env, None)
    with pytest.raises(BuildError, match=r"no img/logos/README\.md"):
        build(env, allow_provisional=allow_provisional)


@pytest.mark.parametrize("allow_provisional", [False, True])
def test_a_readme_that_is_not_utf8_stops_the_build_with_its_path(
    env: BuildEnv, allow_provisional: bool
) -> None:
    from apps.core.static_build import BuildError

    write_logos(env, None)
    write(
        env.src,
        "img/logos/README.md",
        LOGO_TABLE.format(a="official", b="official").encode() + b"\xff",
    )
    with pytest.raises(BuildError, match=r"img/logos/README\.md: cannot read it as UTF-8"):
        build(env, allow_provisional=allow_provisional)


def test_the_command_warns_that_a_provisional_build_is_not_publishable(settings: Any) -> None:
    from apps.core.static_build import BuildReport, PageReport

    settings.SETTINGS_MODULE = PUBLISH_MODULE
    report = BuildReport(pages=(PageReport("/", 1024),), file_count=3, provisional=("a.png",))
    out = io.StringIO()
    with mock.patch(
        "apps.core.management.commands.build_static.build_site", return_value=report
    ) as build_site:
        call_command("build_static", "--allow-provisional", stdout=out)
    assert build_site.call_args.kwargs["allow_provisional"] is True
    assert "NOT PUBLISHABLE: built with provisional files: a.png" in out.getvalue()


def test_the_real_logo_readme_is_read() -> None:
    """The gate reads the repository's README without errors, one row per logo file."""
    from apps.core.static_build import read_logo_registry

    static = ROOT / "static"
    files = sorted(p.name for p in (static / "img" / "logos").iterdir() if p.name != "README.md")
    registry = read_logo_registry(static)
    assert registry.errors == ()
    assert files == ["bme.png", "electrolux-group.svg", "fgv.svg", "ufpr.webp", "volvo.svg"]
    # Every logo is official since 2026-12-01: a publishing build is no longer refused for them.
    assert list(registry.provisional) == []


# --- CSP ----------------------------------------------------------------------------------


def test_every_page_carries_the_exact_csp_meta_first_in_head(env: BuildEnv) -> None:
    build(env)
    for name in ("index.html", "resume/index.html", "work/quizlive/index.html", "404.html"):
        page = (env.out / name).read_text(encoding="utf-8")
        content = csp_content(page)
        assert parse_csp(content) == EXPECTED_CSP
        assert "nonce" not in content
        for forbidden in ("frame-ancestors", "report-uri", "report-to"):
            assert forbidden not in content
        meta_at = page.index("Content-Security-Policy")
        assert meta_at < page.index("<link")
        assert meta_at < page.index("<title>")


def test_normal_render_keeps_the_header_and_has_no_meta(client: Any) -> None:
    response = client.get("/")
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert b'http-equiv="Content-Security-Policy"' not in response.content


def test_meta_csp_policy_drops_header_only_directives_and_nonces() -> None:
    from django.utils.csp import CSP

    from apps.core.static_build import meta_csp_policy

    policy = {
        "script-src": [CSP.SELF, CSP.NONCE],
        "frame-ancestors": [CSP.NONE],
        "report-uri": ["/csp"],
    }
    assert meta_csp_policy(policy) == "script-src 'self'"


def test_a_pdf_that_cannot_be_made_stops_the_build(env: BuildEnv) -> None:
    """Without Pango, say, the build stops with the reason instead of skipping the PDF."""
    from apps.core.pdf import PdfError
    from apps.core.static_build import BuildError

    with (
        mock.patch("apps.core.views.pdf.render_pdf", side_effect=PdfError("install Pango")),
        pytest.raises(BuildError, match=r"Rendering /resume\.pdf failed: install Pango"),
    ):
        build(env)


# --- routes -------------------------------------------------------------------------------


def test_routes_are_classified_by_name_and_reversed() -> None:
    from apps.core.static_build import Route, classify_routes

    assert classify_routes() == [
        Route(name="home", path="/"),
        Route(name="resume", path="/resume/"),
        Route(name="work_quizlive", path="/work/quizlive/"),
        Route(name="work_nutriapp", path="/work/nutriapp/"),
        Route(name="resume_pdf", path="/resume.pdf"),
    ]


def test_a_changed_admin_prefix_still_passes() -> None:
    from django.contrib import admin
    from django.urls import URLPattern, URLResolver, path

    from apps.core import views
    from apps.core.static_build import classify_routes
    from apps.work import views as work_views

    patterns: list[URLPattern | URLResolver] = [
        path("", views.home, name="home"),
        path("resume/", views.resume, name="resume"),
        path("work/quizlive/", work_views.quizlive, name="work_quizlive"),
        path("work/nutriapp/", work_views.nutriapp, name="work_nutriapp"),
        path("resume.pdf", views.resume_pdf, name="resume_pdf"),
        path("healthz", views.healthz, name="healthz"),
        path("somewhere-else/", admin.site.urls),
    ]
    assert [r.name for r in classify_routes(patterns)] == [
        "home",
        "resume",
        "work_quizlive",
        "work_nutriapp",
        "resume_pdf",
    ]


def test_an_unclassified_pattern_fails() -> None:
    from django.urls import path

    from apps.core import views
    from apps.core.static_build import BuildError, classify_routes

    patterns = [path("", views.home, name="home"), path("new/", views.home, name="new")]
    with pytest.raises(BuildError, match="neither published nor excluded"):
        classify_routes(patterns)
    with pytest.raises(BuildError, match="neither published nor excluded"):
        classify_routes([path("noname/", views.home)])


def test_an_unclassified_resolver_fails() -> None:
    from django.urls import include, path

    from apps.core.static_build import BuildError, classify_routes

    with pytest.raises(BuildError, match="neither published nor excluded"):
        classify_routes([path("blog/", include("apps.core.tests.test_static_build"))])


def test_a_published_route_missing_from_the_urls_fails() -> None:
    from apps.core.static_build import BuildError, classify_routes

    with pytest.raises(BuildError, match="missing"):
        classify_routes([])


def test_a_route_that_cannot_be_reversed_fails() -> None:
    from django.urls import path

    from apps.core import views
    from apps.core.static_build import BuildError, classify_routes

    with pytest.raises(BuildError, match="cannot be reversed"):
        classify_routes([path("x/", views.home, name="ghost")], published=("ghost",))


def test_a_route_that_does_not_answer_200_fails(
    env: BuildEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    from apps.core import static_build

    monkeypatch.setattr(
        static_build, "classify_routes", lambda: [static_build.Route("home", "/nope/")]
    )
    with pytest.raises(static_build.BuildError, match="answered 404, expected 200"):
        build(env)


def test_page_file_maps_routes_to_index_files(tmp_path: Path) -> None:
    from apps.core.static_build import page_file

    assert page_file(tmp_path, "/") == tmp_path / "index.html"
    assert page_file(tmp_path, "/work/") == tmp_path / "work" / "index.html"
    assert page_file(tmp_path, "/work") == tmp_path / "work" / "index.html"


def test_not_found_page_is_usable_from_any_depth(env: BuildEnv) -> None:
    build(env)
    page = (env.out / "404.html").read_text(encoding="utf-8")
    assert "<title>Page not found" in page
    assert "<h1" in page
    assert 'href="#main"' in page
    assert 'id="main"' in page
    back = re.search(r"<a ([^>]*)>Back to the home page</a>", page)
    assert back
    assert 'href="/"' in back.group(1)
    # A 48 px button, not a 22 px text link (touch targets of at least 44 px).
    assert 'class="btn btn-primary"' in back.group(1)


# --- links, resources and weight ----------------------------------------------------------


def make_tree(
    root: Path, html_text: str, css: str = "body{}", font: bytes = b""
) -> dict[str, Path]:
    page = write(root, "index.html", html_text)
    write(root, "about/index.html", "<h1>About</h1>")
    write(root, "static/css/a.css", css)
    write(root, "static/fonts/f.woff2", font)
    return {"/": page}


def test_fragments_queries_and_directory_paths_resolve(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    pages = make_tree(
        tmp_path,
        '<a href="#main">x</a><a href="/about">a</a><a href="/about/#team">b</a>'
        '<a href="mailto:a@example.org">m</a><a href="https://example.org/x">e</a>'
        '<link rel="stylesheet" href="/static/css/a.css?v=1#frag">',
    )
    _, errors = check_site(tmp_path, pages)
    assert errors == []


def test_a_missing_link_or_resource_fails(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    pages = make_tree(
        tmp_path,
        '<a href="/gone/">x</a><script src="/static/missing.js"></script>'
        '<link rel="stylesheet" href="/static/css/a.css">',
        css="@font-face{src:url(../fonts/missing.woff2)}",
    )
    _, errors = check_site(tmp_path, pages)
    assert len(errors) == 3
    assert any("/gone/" in e for e in errors)
    assert any("missing.js" in e for e in errors)
    assert any("missing.woff2" in e for e in errors)


def test_a_link_leaving_the_build_dir_is_missing(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    outside = tmp_path / "outside.txt"
    outside.write_text("x")
    root = tmp_path / "root"
    pages = make_tree(root, '<a href="/../outside.txt">x</a><a href="/%2e%2e/outside.txt">y</a>')
    _, errors = check_site(root, pages)
    assert len(errors) == 2


def test_budget_metric_is_gzip_level_9_bytes_and_inclusive(tmp_path: Path) -> None:
    from apps.core.static_build import PAGE_BUDGET_BYTES, check_site

    assert PAGE_BUDGET_BYTES == 200 * 1024
    page = '<link rel="stylesheet" href="/static/css/a.css">'
    pages = make_tree(tmp_path, page, css="body{margin:0}" * 50)
    expected = gz(page.encode()) + gz(("body{margin:0}" * 50).encode())
    reports, errors = check_site(tmp_path, pages, page_budget=expected)
    assert reports[0].weight == expected
    assert errors == []
    _, errors = check_site(tmp_path, pages, page_budget=expected - 1)
    assert len(errors) == 1
    assert "over the budget" in errors[0]


def test_a_font_found_through_css_counts_towards_the_budget(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    font = os.urandom(6000)
    page = '<link rel="stylesheet" href="/static/css/a.css">'
    without = make_tree(tmp_path / "a", page, css="body{}", font=font)
    with_font = make_tree(
        tmp_path / "b", page, css="@font-face{src:url('../fonts/f.woff2')}", font=font
    )
    assert check_site(tmp_path / "a", without, page_budget=3000)[1] == []
    _, errors = check_site(tmp_path / "b", with_font, page_budget=3000)
    assert len(errors) == 1


def test_a_font_in_preload_and_css_is_counted_once(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    font = os.urandom(6000)
    css = "@font-face{src:url(../fonts/f.woff2)}"
    page = (
        '<link rel="preload" href="/static/fonts/f.woff2" as="font">'
        '<link rel="stylesheet" href="/static/css/a.css">'
    )
    pages = make_tree(tmp_path, page, css=css, font=font)
    reports, errors = check_site(tmp_path, pages)
    assert errors == []
    assert reports[0].weight == gz(page.encode()) + gz(css.encode()) + gz(font)


def test_lazy_images_are_left_out_of_the_budget_but_limited_on_disk(tmp_path: Path) -> None:
    from apps.core.static_build import LAZY_IMAGE_LIMIT_BYTES, check_site

    assert LAZY_IMAGE_LIMIT_BYTES == 150 * 1024
    page = '<img src="/static/shot.webp" loading="lazy" width="1" height="1" alt="">'
    pages = make_tree(tmp_path, page)
    write(tmp_path, "static/shot.webp", os.urandom(100_000))
    reports, errors = check_site(tmp_path, pages, page_budget=gz(page.encode()) + 10)
    assert errors == []
    assert reports[0].weight == gz(page.encode())
    # The same image, not lazy, counts and blows the budget.
    eager = page.replace(' loading="lazy"', "")
    (tmp_path / "index.html").write_text(eager, encoding="utf-8")
    _, errors = check_site(tmp_path, pages, page_budget=gz(eager.encode()) + 10)
    assert len(errors) == 1
    # A lazy image over the on-disk limit fails whatever the page weighs.
    write(tmp_path, "static/shot.webp", os.urandom(150 * 1024 + 1))
    (tmp_path / "index.html").write_text(page, encoding="utf-8")
    _, errors = check_site(tmp_path, pages)
    assert len(errors) == 1
    assert "lazy image" in errors[0]


def test_the_test_host_name_in_any_generated_file_fails(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    pages = make_tree(tmp_path, "<h1>x</h1>", css="/* http://testserver/ */")
    _, errors = check_site(tmp_path, pages)
    assert errors == ["static/css/a.css contains 'testserver'."]


# --- failures of a real build -------------------------------------------------------------


def test_a_broken_internal_link_fails_the_build(env: BuildEnv, settings: Any) -> None:
    from apps.core.static_build import BuildError

    override_home(settings, env, '<h1>x</h1><a href="/missing/">gone</a>')
    with pytest.raises(BuildError, match="/missing/"):
        build(env)


def test_a_page_over_budget_fails_the_build(env: BuildEnv) -> None:
    from apps.core.static_build import BuildError

    with pytest.raises(BuildError, match="over the budget"):
        build(env, page_budget=100)


def test_testserver_in_a_page_fails_the_build(env: BuildEnv, settings: Any) -> None:
    from apps.core.static_build import BuildError

    override_home(settings, env, "<h1>x</h1><p>http://testserver/</p>")
    with pytest.raises(BuildError, match=r"index\.html contains 'testserver'"):
        build(env)


def test_lazy_screenshot_stays_out_of_the_page_weight(env: BuildEnv, settings: Any) -> None:
    write(env.src, "img/shot.webp", os.urandom(100_000))
    baseline = build(env).pages[0].weight
    image = '<img src="{% static \'img/shot.webp\' %}" width="1" height="1" alt="" LAZY>'
    override_home(settings, env, "<h1>x</h1>" + image.replace("LAZY", 'loading="lazy"'))
    build(env, page_budget=baseline + 2000)
    override_home(settings, env, "<h1>x</h1>" + image.replace("LAZY", ""))
    from apps.core.static_build import BuildError

    with pytest.raises(BuildError, match="over the budget"):
        build(env, page_budget=baseline + 2000)


def test_lazy_screenshot_over_150_kb_fails_the_build(env: BuildEnv, settings: Any) -> None:
    from apps.core.static_build import BuildError

    write(env.src, "img/shot.webp", os.urandom(150 * 1024 + 1))
    override_home(
        settings,
        env,
        '<h1>x</h1><img src="{% static \'img/shot.webp\' %}" width="1" height="1" '
        'alt="" loading="lazy">',
    )
    with pytest.raises(BuildError, match="lazy image"):
        build(env)


def test_a_missing_static_reference_fails_the_build(env: BuildEnv) -> None:
    from apps.core.static_build import BuildError

    write(env.src, "dist/site.css", "@font-face{src:url(../fonts/gone.woff2)}")
    with pytest.raises(BuildError, match="collectstatic failed"):
        build(env)


def test_a_missing_manifest_entry_names_the_css_build(env: BuildEnv) -> None:
    from apps.core.static_build import BuildError

    (env.src / "dist" / "site.css").unlink()
    with pytest.raises(BuildError, match="npm run build:css"):
        build(env)


def test_two_builds_in_one_process_do_not_share_a_manifest(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    build(env)
    first = (env.out / "index.html").read_text(encoding="utf-8")
    first_css = re.search(r'href="(/static/dist/site\.[0-9a-f]{12}\.css)"', first)
    assert first_css

    write(env.src, "dist/site.css", CSS_B)
    second_out = tmp_path / "second" / "build"
    second_out.parent.mkdir()
    point_to_build(settings, second_out)
    build(BuildEnv(out=second_out, src=env.src, templates=env.templates))
    second = (second_out / "index.html").read_text(encoding="utf-8")
    second_css = re.search(r'href="(/static/dist/site\.[0-9a-f]{12}\.css)"', second)
    assert second_css
    assert second_css.group(1) != first_css.group(1)
    assert (
        (second_out / second_css.group(1).lstrip("/"))
        .read_text(encoding="utf-8")
        .startswith("body{margin:1px}")
    )
    assert not (second_out / first_css.group(1).lstrip("/")).exists()


# --- cleaning the output directory --------------------------------------------------------


def test_a_second_build_removes_stale_files(env: BuildEnv) -> None:
    build(env)
    stale = write(env.out, "old/stale.html", "stale")
    build(env)
    assert not stale.exists()
    assert (env.out / "index.html").is_file()


def make_link(link: Path, target: Path) -> None:
    """A symbolic link, or a junction on Windows without the privilege for symlinks."""
    try:
        link.symlink_to(target, target_is_directory=True)
        return
    except OSError:
        pass
    if sys.platform != "win32":
        pytest.skip("cannot create a symbolic link here")
    completed = subprocess.run(  # noqa: S603  # nosec B603
        [os.environ.get("COMSPEC", "cmd"), "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        pytest.skip("cannot create a junction here")


def test_a_link_at_the_target_is_never_followed(env: BuildEnv, tmp_path: Path) -> None:
    from apps.core.static_build import BuildError

    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    sentinel = write(elsewhere, "keep.txt", "keep")
    make_link(env.out, elsewhere)
    with pytest.raises(BuildError, match="symbolic link or junction"):
        build(env)
    assert sentinel.read_text() == "keep"
    assert [p.name for p in elsewhere.iterdir()] == ["keep.txt"]


def test_only_the_configured_build_directory_is_cleaned(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    from apps.core.static_build import BuildError, build_site, prepare_output_dir

    other = write(tmp_path / "other", "keep.txt", "keep").parent
    with pytest.raises(BuildError, match="STATIC_ROOT"):
        build_site(other)
    # Right location, wrong name: refused before anything is removed.
    not_build = tmp_path / "docs"
    not_build.mkdir()
    sentinel = write(not_build, "keep.txt", "keep")
    point_to_build(settings, not_build)
    with pytest.raises(BuildError, match="not the configured build dir"):
        build_site(not_build)
    assert sentinel.exists()
    # A path that differs from the configuration is refused too.
    point_to_build(settings, env.out)
    with pytest.raises(BuildError, match="not the configured build dir"):
        prepare_output_dir(tmp_path / "somewhere" / "build")


def test_a_file_at_the_target_fails(env: BuildEnv) -> None:
    from apps.core.static_build import BuildError

    env.out.write_text("not a directory")
    with pytest.raises(BuildError, match="not a directory"):
        build(env)


# --- the command --------------------------------------------------------------------------


PUBLISH_MODULE = "config.settings.static"


def fake_report() -> Any:
    from apps.core.static_build import BuildReport, DocumentReport, PageReport

    return BuildReport(
        pages=(PageReport("/", 2048), PageReport("/404.html", 1024)),
        file_count=7,
        documents=(DocumentReport("/resume.pdf", 27648, 3),),
    )


def test_command_builds_the_repository_build_dir_and_reports_every_page(settings: Any) -> None:
    from django.conf import settings as django_settings

    settings.STATIC_BUILD_DIR = django_settings.BASE_DIR / "build"
    settings.SETTINGS_MODULE = PUBLISH_MODULE  # last: another override resets it
    out = io.StringIO()
    with mock.patch(
        "apps.core.management.commands.build_static.build_site", return_value=fake_report()
    ) as build_site:
        call_command("build_static", stdout=out)
    build_site.assert_called_once_with(
        django_settings.BASE_DIR / "build",
        allowed_dir=django_settings.BASE_DIR / "build",
        allow_provisional=False,
    )
    text = out.getvalue()
    assert "/: 2.0 KB compressed" in text
    assert "/404.html: 1.0 KB compressed" in text
    assert "/resume.pdf: 27.0 KB, 3 pages" in text
    assert "Built 2 pages, 7 files." in text


@pytest.mark.parametrize(
    "module",
    ["apps.core.tests.settings_static_build", "config.settings.dev", "config.settings.test"],
)
@pytest.mark.parametrize("target", ["temporary", "repository"])
def test_command_refuses_any_other_module_before_touching_anything(
    env: BuildEnv, settings: Any, module: str, target: str
) -> None:
    from django.conf import settings as django_settings

    if target == "repository":  # even when it points at the canonical build directory
        settings.STATIC_BUILD_DIR = django_settings.BASE_DIR / "build"
    settings.SETTINGS_MODULE = module  # STATIC_BUILD is still True
    sentinel = write(env.out, "sentinel.html", "keep")
    with (
        mock.patch("apps.core.management.commands.build_static.build_site") as build_site,
        mock.patch("apps.core.static_build.shutil.rmtree") as rmtree,
        pytest.raises(CommandError, match=r"config\.settings\.static"),
    ):
        call_command("build_static")
    build_site.assert_not_called()
    rmtree.assert_not_called()
    assert sentinel.read_text(encoding="utf-8") == "keep"


def test_command_refuses_the_flag_off(env: BuildEnv, settings: Any) -> None:
    settings.STATIC_BUILD = False
    settings.SETTINGS_MODULE = PUBLISH_MODULE
    with pytest.raises(CommandError, match=r"config\.settings\.static"):
        call_command("build_static")
    assert not env.out.exists()


def test_publishing_settings_only_clean_the_repository_build_dir(
    env: BuildEnv, settings: Any
) -> None:
    settings.SETTINGS_MODULE = PUBLISH_MODULE
    write(env.out, "stale.html", "stale")  # a real `build` directory, but not the repository's
    with (
        mock.patch("apps.core.static_build.shutil.rmtree") as rmtree,
        pytest.raises(CommandError, match="may only write to"),
    ):
        call_command("build_static")
    rmtree.assert_not_called()
    assert (env.out / "stale.html").exists()


def test_an_external_build_dir_is_refused_before_any_removal(env: BuildEnv) -> None:
    from django.conf import settings as django_settings

    from apps.core.static_build import BuildError, build_site

    write(env.out, "keep.txt", "keep")
    with (
        mock.patch("apps.core.static_build.shutil.rmtree") as rmtree,
        pytest.raises(BuildError, match="may only write to"),
    ):
        build_site(env.out, allowed_dir=django_settings.BASE_DIR / "build")
    rmtree.assert_not_called()
    assert (env.out / "keep.txt").exists()


def test_command_turns_a_build_error_into_a_command_error(settings: Any) -> None:
    from apps.core.static_build import BuildError

    settings.SETTINGS_MODULE = PUBLISH_MODULE
    with (
        mock.patch(
            "apps.core.management.commands.build_static.build_site",
            side_effect=BuildError("Static build failed:\n- /: broken"),
        ),
        pytest.raises(CommandError, match="Static build failed"),
    ):
        call_command("build_static")


def run_manage(extra_env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # nosec B603
        [sys.executable, "manage.py", "build_static"],
        cwd=ROOT,
        env={**os.environ, **extra_env},
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_with_other_settings_fails_and_leaves_staticfiles_alone(tmp_path: Path) -> None:
    staticfiles = ROOT / "staticfiles"

    def snapshot() -> list[Path]:
        return sorted(staticfiles.rglob("*")) if staticfiles.exists() else []

    before = snapshot()
    build_dir_existed = (ROOT / "build").exists()
    for module in ("config.settings.dev", "config.settings.test"):
        completed = run_manage({"DJANGO_SETTINGS_MODULE": module})
        assert completed.returncode != 0
        assert "config.settings.static" in completed.stderr
    assert snapshot() == before
    assert (ROOT / "build").exists() == build_dir_existed


def test_the_environment_cannot_change_the_publishing_settings(tmp_path: Path) -> None:
    code = (
        "from django.conf import settings; "
        "print(settings.FACTS_FILE); print(settings.STATIC_BUILD_DIR); "
        "print(settings.DEPLOY_DATE)"
    )
    completed = subprocess.run(  # noqa: S603  # nosec B603
        [sys.executable, "-c", code],
        cwd=ROOT,
        env={
            **os.environ,
            "DJANGO_SETTINGS_MODULE": "config.settings.static",
            "STATIC_BUILD_FACTS": str(tmp_path / "other.yaml"),
            "STATIC_BUILD_DIR": str(tmp_path / "build"),
        },
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    facts, build_dir, deploy_date = completed.stdout.split("\n")[:3]
    assert Path(facts) == ROOT / "content" / "facts.yaml"
    assert Path(build_dir) == ROOT / "build"
    # The footer's date is the day of the build, in UTC, set by the settings themselves.
    today = datetime.now(UTC).date()
    assert deploy_date in {today.isoformat(), (today - timedelta(days=1)).isoformat()}


# --- responsive images, the publication origin and duplicate names ----------------------


def test_srcset_candidates_are_checked_in_img_and_picture_sources(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    page = (
        '<picture><source srcset="/static/ok.webp 1x, /static/gone.webp 2x">'
        '<img src="/static/ok.webp" srcset="/static/also-gone.webp 2x" alt=""></picture>'
    )
    pages = make_tree(tmp_path, page)
    write(tmp_path, "static/ok.webp", b"x")
    _, errors = check_site(tmp_path, pages)
    assert len(errors) == 2
    assert any("gone.webp" in e for e in errors)
    assert any("also-gone.webp" in e for e in errors)


def test_the_heaviest_eager_srcset_candidate_counts_towards_the_budget(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    page = '<img src="/static/s.webp" srcset="/static/s.webp 1x, /static/b.webp 2x" alt="">'
    pages = make_tree(tmp_path, page)
    write(tmp_path, "static/s.webp", os.urandom(500))
    write(tmp_path, "static/b.webp", os.urandom(6000))
    reports, errors = check_site(tmp_path, pages, page_budget=3000)
    assert len(errors) == 1
    assert reports[0].weight == gz(page.encode()) + gz((tmp_path / "static/b.webp").read_bytes())


@pytest.mark.parametrize(
    ("srcset", "expected"),
    [
        (
            "/static/shot,wide.webp 1x, /static/retina.webp 2x",
            ["/static/shot,wide.webp", "/static/retina.webp"],
        ),
        ("/static/a.webp,, /static/b.webp 2x", ["/static/a.webp", "/static/b.webp"]),
        (
            "  /static/a.webp  (odd, descriptor) 1x ,/static/b.webp",
            ["/static/a.webp", "/static/b.webp"],
        ),
        ("/static/only.webp", ["/static/only.webp"]),
        (" , ", []),
    ],
)
def test_srcset_is_parsed_by_the_html_grammar(srcset: str, expected: list[str]) -> None:
    from apps.core.static_build import extract_references

    refs = extract_references(f'<img srcset="{srcset}" alt="">')
    assert [ref.url for ref in refs] == expected


def test_a_srcset_url_with_a_comma_resolves(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    pages = make_tree(
        tmp_path, '<img srcset="/static/shot,wide.webp 1x, /static/retina.webp 2x" alt="">'
    )
    write(tmp_path, "static/shot,wide.webp", b"x")
    write(tmp_path, "static/retina.webp", b"y")
    assert check_site(tmp_path, pages)[1] == []


def test_the_heaviest_candidate_is_chosen_by_compressed_size(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    page = '<img srcset="/static/flat.webp 1x, /static/noisy.webp 2x" alt="">'
    pages = make_tree(tmp_path, page)
    write(tmp_path, "static/flat.webp", bytes(220_000))  # larger on disk, tiny compressed
    noisy = write(tmp_path, "static/noisy.webp", os.urandom(10_000))
    reports, errors = check_site(tmp_path, pages, page_budget=5_000)
    assert reports[0].weight == gz(page.encode()) + gz(noisy.read_bytes())
    assert len(errors) == 1
    assert "over the budget" in errors[0]


def test_lazy_picture_sources_follow_the_img_loading_policy(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    page = (
        '<picture><source srcset="/static/big.webp">'
        '<img src="/static/small.webp" loading="lazy" alt=""></picture>'
    )
    pages = make_tree(tmp_path, page)
    write(tmp_path, "static/small.webp", os.urandom(100))
    write(tmp_path, "static/big.webp", os.urandom(150 * 1024 + 1))
    reports, errors = check_site(tmp_path, pages)
    assert len(errors) == 1
    assert "lazy image" in errors[0]
    assert reports[0].weight == gz(page.encode())


@pytest.mark.parametrize(
    "href",
    [
        "/missing/",
        "https://antonywilms.github.io/missing/",
        "//antonywilms.github.io/missing/",
        "https://antonywilms.github.io:443/missing/",
        "HTTPS://AntonyWilms.GitHub.io:443/missing/",
    ],
)
def test_links_to_the_publication_origin_are_checked(tmp_path: Path, href: str) -> None:
    from apps.core.static_build import check_site

    pages = make_tree(tmp_path, f'<a href="{href}">x</a>')
    _, errors = check_site(tmp_path, pages)
    assert len(errors) == 1
    assert "/missing/" in errors[0]


def test_a_real_external_link_is_not_checked(tmp_path: Path) -> None:
    from apps.core.static_build import check_site

    pages = make_tree(
        tmp_path,
        '<a href="https://example.org/missing/">x</a><a href="//example.org/y">y</a>'
        '<a href="https://antonywilms.github.io/about/">ok</a>'
        '<a href="https://antonywilms.github.io:8443/missing/">other port</a>'
        '<a href="https://antonywilms.github.io:notaport/missing/">bad port</a>',
    )
    assert check_site(tmp_path, pages)[1] == []


def test_two_patterns_with_the_same_published_name_fail() -> None:
    from django.urls import get_resolver

    from apps.core.static_build import BuildError, classify_routes

    patterns = get_resolver("apps.core.tests.urls_duplicate_name").url_patterns
    with pytest.raises(BuildError, match=r"used by two patterns.*'' and 'welcome/'"):
        classify_routes(patterns)


# --- the real Home in the published tree ---------------------------------------------------


def test_the_real_home_publishes_working_links_and_anchors(env: BuildEnv, settings: Any) -> None:
    """The real facts and copy: every in-page link has its target in the page it points to."""
    settings.FACTS_FILE = ROOT / "content" / "facts.yaml"
    settings.COPY_DIR = ROOT / "content" / "copy"
    # The experience cards show the real logos; they are provisional until launch (README).
    shutil.copytree(ROOT / "static" / "img" / "logos", env.src / "img" / "logos")
    build(env, allow_provisional=True)
    home = (env.out / "index.html").read_text(encoding="utf-8")
    home_ids = set(re.findall(r'\sid="([^"]+)"', home))
    for name in ("index.html", "resume/index.html", "work/quizlive/index.html", "404.html"):
        page = (env.out / name).read_text(encoding="utf-8")
        assert 'href="#"' not in page
        for fragment in re.findall(r'href="/#([^"]+)"', page):
            assert fragment in home_ids, f"{name}: /#{fragment} has no target on the home page"
        for fragment in re.findall(r'href="#([^"]+)"', page):
            assert f'id="{fragment}"' in page, f"{name}: #{fragment} has no target"
    assert 'href="/#work"' in home
    assert 'href="/#experience"' in home  # the Experience section
    assert 'href="/#skills"' in home  # the Skills section
    # The replay script is published under its hashed name, and the 404 page has none.
    script = re.search(r'<script src="(/static/js/replay\.[0-9a-f]{12}\.js)" defer>', home)
    assert script, "the replay script is not referenced by its hashed name"
    assert (env.out / script.group(1).lstrip("/")).is_file()
    assert "<script" not in (env.out / "404.html").read_text(encoding="utf-8")
    # The case study: every way in, and its own replay under the same hashed name.
    resume = (env.out / "resume" / "index.html").read_text(encoding="utf-8")
    case = (env.out / "work" / "quizlive" / "index.html").read_text(encoding="utf-8")
    assert '<a href="/work/quizlive/" class="link link-tap">Read the case study</a>' in home
    assert '<a href="/work/quizlive/" class="link">QuizLive</a>' in home
    assert '<a href="/work/quizlive/" class="link resume-link">Case study</a>' in resume
    assert f'<script src="{script.group(1)}" defer>' in case


def test_the_published_home_shows_both_products(env: BuildEnv, settings: Any) -> None:
    """Since the business partner agreed (2026-12-02) the built Home shows nutriapp first,
    with its replay, beside QuizLive, under the two-product heading; the case study is built."""
    settings.FACTS_FILE = ROOT / "content" / "facts.yaml"
    settings.COPY_DIR = ROOT / "content" / "copy"
    shutil.copytree(ROOT / "static" / "img" / "logos", env.src / "img" / "logos")
    report = build(env, allow_provisional=True)
    assert report.left_out == ()
    home = (env.out / "index.html").read_text(encoding="utf-8")
    heading = re.search(r'<h2[^>]*id="work-heading">(.*?)</h2>', home)
    assert heading
    assert re.sub(r"<[^>]+>", "", heading.group(1)) == "Two products, built end to end."
    assert home.index('id="project-nutriapp"') < home.index('id="project-quizlive"')
    for present in ('data-replay="nutri"', "nu-replay-data", 'href="/work/nutriapp/"'):
        assert present in home, present
    assert (env.out / "work" / "nutriapp" / "index.html").is_file()


# --- nutriapp's screens follow the page -------------------------------


def real_content(
    settings: Any, env: BuildEnv, tmp_path: Path, drafts: tuple[str, ...] = ()
) -> None:
    raw = yaml.safe_load((ROOT / "content" / "facts.yaml").read_text(encoding="utf-8"))
    for fact in raw["facts"]:
        if fact["id"] in drafts:
            fact["status"] = "draft"
    facts = tmp_path / "real-facts.yaml"
    facts.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = facts
    settings.COPY_DIR = ROOT / "content" / "copy"
    shutil.copytree(ROOT / "static" / "img" / "logos", env.src / "img" / "logos")


def screen_files(env: BuildEnv, folder: str = "img/nutriapp") -> list[str]:
    root = env.out / "static" / folder
    return sorted(p.name for p in root.rglob("*") if p.is_file()) if root.is_dir() else []


def test_only_the_screens_the_page_draws_are_published(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """Every screen drawn: its three widths ship, hashed, and nothing else of the folder (the
    unhashed originals collectstatic leaves are removed)."""
    real_content(settings, env, tmp_path)
    build(env, allow_provisional=True)
    files = screen_files(env)
    assert len(files) == 15
    assert all(re.fullmatch(r"nutriapp-[a-z-]+-\d+\.[0-9a-f]{12}\.webp", name) for name in files)
    page = (env.out / "work" / "nutriapp" / "index.html").read_text(encoding="utf-8")
    assert all(name in page for name in files)
    # The script that opens a screen full size ships with the gallery, hashed, named by it.
    viewer = screen_files(env, "js/viewer")
    assert len(viewer) == 1
    assert re.fullmatch(r"viewer\.[0-9a-f]{12}\.js", viewer[0])
    assert f"/static/js/viewer/{viewer[0]}" in page


def test_a_withdrawn_screen_leaves_the_published_files(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    real_content(settings, env, tmp_path, drafts=("nutriapp-screen-finances",))
    build(env, allow_provisional=True)
    files = screen_files(env)
    assert len(files) == 12
    assert not [name for name in files if name.startswith("nutriapp-finances-")]


def test_no_screen_file_ships_without_the_gallery(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """The note withdrawn takes the gallery, and so every screen file, out of the build."""
    real_content(settings, env, tmp_path, drafts=("nutriapp-screens",))
    build(env, allow_provisional=True)
    page = (env.out / "work" / "nutriapp" / "index.html").read_text(encoding="utf-8")
    assert screen_files(env) == []
    # Nothing to open, so no viewer: neither its script nor its dialog.
    assert screen_files(env, "js/viewer") == []
    assert "viewer" not in page


def test_prune_keeps_what_a_page_names_and_nothing_else(tmp_path: Path) -> None:
    from apps.core import static_build

    folder = tmp_path / "static" / "img" / "nutriapp"
    folder.mkdir(parents=True)
    for name in ("a.1.webp", "a.webp", "b.2.webp"):
        (folder / name).write_bytes(b"x")
    page = tmp_path / "index.html"
    page.write_text('<img src="/static/img/nutriapp/a.1.webp">', encoding="utf-8")
    removed = static_build.prune_unused_static(tmp_path, {"/": page})
    assert removed == ["img/nutriapp/a.webp", "img/nutriapp/b.2.webp"]
    assert [p.name for p in folder.iterdir()] == ["a.1.webp"]


ASSISTANT = "Claude Code"


def assistant_named(texts: dict[str, str]) -> list[str]:
    """The published files that name the coding assistant: HTML by its markup and by the text it
    shows (a tag or an entity inside the name does not hide it), the rest as written."""
    from apps.core.tests.test_confidential import html_holds

    return [
        name
        for name, text in sorted(texts.items())
        if (
            html_holds(text, ASSISTANT)
            if name.endswith(".html")
            else ASSISTANT.casefold() in " ".join(text.split()).casefold()
        )
    ]


def test_the_assistant_is_found_written_split_or_in_data() -> None:
    assert assistant_named({"a.html": "<p>Built with Claude <strong>Code</strong>.</p>"}) == [
        "a.html"
    ]
    assert assistant_named({"b.html": "<p>Claude&nbsp;Code</p>"}) == ["b.html"]
    assert assistant_named({"e.html": '<img alt="Claude&nbsp;Code" src="x.webp">'}) == ["e.html"]
    assert assistant_named({"f.html": '<a aria-label="Claude&#32;Code" href="/">x</a>'}) == [
        "f.html"
    ]
    assert assistant_named({"c.json": '{"say": "claude code"}', "d.html": "<p>Code</p>"}) == [
        "c.json"
    ]


def test_the_published_site_never_names_the_coding_assistant(
    env: BuildEnv, settings: Any, tmp_path: Path
) -> None:
    """How the code is built is told by the repositories, not the site (Antony, 2026-12-04,
    after the recruiter review): no page, script or data file, nor the résumé PDF, says it."""
    from pypdf import PdfReader

    real_content(settings, env, tmp_path)
    build(env, allow_provisional=True)
    texts = {
        path.relative_to(env.out).as_posix(): path.read_text(encoding="utf-8", errors="ignore")
        for pattern in ("*.html", "*.js", "*.json")
        for path in env.out.rglob(pattern)
    }
    pdf = env.out / "resume.pdf"
    assert pdf.is_file(), "the build has no résumé PDF to check"
    texts["resume.pdf"] = " ".join(page.extract_text() for page in PdfReader(pdf).pages)
    assert assistant_named(texts) == []
