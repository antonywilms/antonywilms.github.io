"""The résumé PDF (V.7 item 7b2; ADR-0011).

The reader WeasyPrint uses (``apps.core.pdf``), the PDF the view makes, the route that exists only
where WeasyPrint runs, and ``check_pdf``, which opens the written file the way a reader would.
"""

from __future__ import annotations

import builtins
import importlib
import re
from collections.abc import Iterator
from io import BytesIO
from pathlib import Path
from typing import Any
from unittest import mock

import pytest
from django.test import Client
from django.urls import NoReverseMatch, clear_url_caches, reverse
from django.utils import timezone
from pypdf import PdfReader

from apps.core.pdf import PdfError, render_pdf
from apps.core.static_build import PDF_FONT_PREFIX, check_pdf

from .test_resume import FACTS_FILE, claim, facts_with
from .test_static_build import point_to_build

ROOT = Path(__file__).resolve().parents[3]
SITE_CSS = ROOT / "static" / "dist" / "site.css"
ORIGIN = "https://antonywilms.github.io"

needs_css = pytest.mark.skipif(
    not SITE_CSS.exists(), reason="static/dist/site.css is not built (npm run build:css)"
)


def flat(text: str) -> str:
    """Extracted text with plain spaces and apostrophes, as one line."""
    return " ".join(text.replace(chr(0x00A0), " ").replace(chr(0x2019), "'").split())


def read(data: bytes) -> tuple[PdfReader, str]:
    reader = PdfReader(BytesIO(data))
    return reader, flat(" ".join(page.extract_text() for page in reader.pages))


def links(reader: PdfReader) -> list[str]:
    found = []
    for page in reader.pages:
        for annot in page.get("/Annots", None) or []:
            action = annot.get_object().get("/A")
            if action and "/URI" in action:
                found.append(str(action["/URI"]))
    return found


def pdf_of(client: Client) -> bytes:
    response = client.get("/resume.pdf")
    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"
    return bytes(response.content)


# --- the reader: only the site's own static files ------------------------------------------


@pytest.fixture
def static_root(tmp_path: Path) -> Path:
    root = tmp_path / "static"
    (root / "dist").mkdir(parents=True)
    (root / "dist" / "site.css").write_text("body{margin:0}", encoding="utf-8")
    (root / "fonts").mkdir()
    (root / "fonts" / "a.woff2").write_bytes(b"wOF2")
    (root / "js").mkdir()
    (root / "js" / "replay.js").write_text("", encoding="utf-8")
    (tmp_path / "secret.css").write_text("body{}", encoding="utf-8")
    return root


def fetcher(root: Path) -> Any:
    from apps.core.pdf import LocalStaticFetcher

    return LocalStaticFetcher([root])


@pytest.mark.parametrize(
    "url",
    [
        f"{ORIGIN}/static/dist/site.css",
        f"{ORIGIN}:443/static/dist/site.css",  # the default port, written
        f"{ORIGIN}/static/dist/site.css?v=1#x",
        f"{ORIGIN}/static/fonts/a.woff2",
    ],
)
def test_the_reader_resolves_the_sites_static_files(static_root: Path, url: str) -> None:
    assert fetcher(static_root).resolve(url).parent.parent == static_root.resolve()


@pytest.mark.parametrize(
    "url",
    [
        "https://evil.example/static/dist/site.css",  # another host
        "http://antonywilms.github.io/static/dist/site.css",  # another scheme, same host
        f"{ORIGIN}:8443/static/dist/site.css",  # another port
        f"{ORIGIN}:99999/static/dist/site.css",  # not a port at all
        f"{ORIGIN}:0/static/dist/site.css",  # port 0 is a port, not the default (Codex round 2)
        "file:///etc/passwd",
        "data:text/css,body{}",
        f"{ORIGIN}/dist/site.css",  # not under STATIC_URL
        f"{ORIGIN}/static/../secret.css",
        f"{ORIGIN}/static/%2e%2e/secret.css",  # an encoded "..", decoded before the check
        f"{ORIGIN}/static/dist%2f..%2f..%2fsecret.css",
        f"{ORIGIN}/static/dist\\..\\..\\secret.css",
        f"{ORIGIN}/static//dist/site.css",
        f"{ORIGIN}/static/js/replay.js",  # a script is never needed
        f"{ORIGIN}/static/dist/missing.css",
    ],
)
def test_the_reader_refuses_everything_else(static_root: Path, url: str) -> None:
    with pytest.raises(PdfError, match="refused"):
        fetcher(static_root).resolve(url)


def test_a_link_that_leaves_the_static_folder_is_refused(static_root: Path) -> None:
    link = static_root / "dist" / "escape.css"
    try:
        link.symlink_to(static_root.parent / "secret.css")
    except OSError:  # Windows without developer mode cannot make symbolic links
        pytest.skip("this system cannot create a symbolic link")
    with pytest.raises(PdfError, match="no such file"):
        fetcher(static_root).resolve(f"{ORIGIN}/static/dist/escape.css")


def test_the_build_reads_the_collected_tree_only(settings: Any, tmp_path: Path) -> None:
    from apps.core.pdf import static_roots

    settings.STATIC_BUILD = True
    settings.STATIC_ROOT = tmp_path / "build" / "static"
    assert static_roots() == (tmp_path / "build" / "static",)
    settings.STATIC_BUILD = False
    assert ROOT / "static" in static_roots()


# --- rendering: a refused or missing resource stops it --------------------------------------


def page(head: str = "", body: str = "<p>Hello</p>") -> str:
    return (
        f'<!doctype html><html lang="en"><head><title>T</title>{head}</head>'
        f"<body>{body}</body></html>"
    )


def test_a_page_renders_with_its_local_stylesheet(static_root: Path) -> None:
    html = page('<link rel="stylesheet" href="/static/dist/site.css">')
    data = render_pdf(html, base_url=f"{ORIGIN}/resume.pdf", roots=[static_root])
    assert data.startswith(b"%PDF-")


@pytest.mark.parametrize(
    ("head", "body"),
    [
        ('<link rel="stylesheet" href="/static/dist/missing.css">', "<p>x</p>"),
        ('<link rel="stylesheet" href="https://evil.example/x.css">', "<p>x</p>"),
        ("", '<img src="https://evil.example/pixel.png" alt="">'),
        ('<link rel="stylesheet" href="/static/dist/nested.css">', "<p>x</p>"),
    ],
)
def test_a_refused_or_missing_resource_stops_the_render(
    static_root: Path, head: str, body: str
) -> None:
    # A stylesheet that imports another origin: refused when WeasyPrint follows the import.
    (static_root / "dist" / "nested.css").write_text(
        '@import url("https://evil.example/more.css");', encoding="utf-8"
    )
    with pytest.raises(PdfError, match="refused"):
        render_pdf(page(head, body), base_url=f"{ORIGIN}/resume.pdf", roots=[static_root])


def test_a_local_file_stops_the_render_without_being_read(
    static_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``file:`` is refused like any other URL (Codex review, item 7b2, AC-3)."""
    secret = tmp_path / "secret.png"
    secret.write_bytes(b"not read")
    reads: list[Path] = []
    original = Path.read_bytes

    def spy(path: Path) -> bytes:
        reads.append(path)
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", spy)
    html = page(body=f'<p>x</p><img src="{secret.as_uri()}" alt="">')
    with pytest.raises(PdfError, match=r"refused 'file:"):
        render_pdf(html, base_url=f"{ORIGIN}/resume.pdf", roots=[static_root])
    assert secret not in reads


def test_the_screen_fallback_fonts_never_reach_print() -> None:
    """Their ``local()`` sources name files on the machine: declared for the screen only."""
    css = (ROOT / "assets" / "css" / "input.css").read_text(encoding="utf-8")
    outside = re.sub(r"@media screen \{.*?\n\}\n", "", css, flags=re.S)
    assert "src: local(" in css
    assert "src: local(" not in outside


def test_without_pango_the_error_says_how_to_install_it(monkeypatch: pytest.MonkeyPatch) -> None:
    real_import = builtins.__import__

    def no_pango(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "weasyprint":
            raise OSError("cannot load library 'libgobject-2.0-0'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_pango)
    with pytest.raises(PdfError, match=r"pacman -S mingw-w64-ucrt-x86_64-pango.*libgobject"):
        render_pdf(page(), base_url=f"{ORIGIN}/resume.pdf", roots=[])


# --- the route: the build, the preview and the tests; never production ---------------------


@pytest.fixture
def urls_without_pdf(settings: Any) -> Iterator[None]:
    import config.urls

    settings.RESUME_PDF = False
    importlib.reload(config.urls)
    clear_url_caches()
    yield
    settings.RESUME_PDF = True
    importlib.reload(config.urls)
    clear_url_caches()


def test_production_has_no_pdf_route_and_no_link_to_it(
    client: Client, settings: Any, urls_without_pdf: None
) -> None:
    with pytest.raises(NoReverseMatch):
        reverse("resume_pdf")
    assert client.get("/resume.pdf").status_code == 404
    settings.FACTS_SHOW_DRAFTS = False
    home = client.get("/").content.decode()
    assert 'href="/resume.pdf"' not in home
    assert "Résumé PDF" in home  # drawn as "not available yet", as before item 7b2
    assert 'href="/resume.pdf"' not in client.get("/resume/").content.decode()


def test_only_the_build_preview_and_tests_turn_the_route_on() -> None:
    settings_dir = ROOT / "config" / "settings"
    base = (settings_dir / "base.py").read_text(encoding="utf-8")
    assert re.search(r"^RESUME_PDF = False$", base, re.M)
    for module in ("static", "dev", "test"):
        text = (settings_dir / f"{module}.py").read_text(encoding="utf-8")
        assert re.search(r"^RESUME_PDF = True$", text, re.M), module
    assert "RESUME_PDF" not in (settings_dir / "prod.py").read_text(encoding="utf-8")


# --- the PDF the view makes (the real template, copy, stylesheet and fonts) ------------------


@needs_css
def test_the_pdf_is_the_resume(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = False
    response = client.get("/resume.pdf")
    assert set(response["Cache-Control"].split(", ")) == {"private", "no-store"}
    reader, text = read(bytes(response.content))
    assert 1 <= len(reader.pages) <= 4
    assert text.startswith("Antony Wilms")
    for heading in ("AVAILABILITY", "SKILLS", "PROJECTS", "CAREER", "EDUCATION", "LANGUAGES"):
        assert heading in text
    assert claim("quizlive-what") in text
    today = timezone.localdate().isoformat()
    assert text.endswith(f"Generated from content/facts.yaml on {today}.")
    assert "Download PDF" not in text  # no button, and no link to itself
    assert not any(uri.endswith("/resume.pdf") for uri in links(reader))
    metadata: Any = reader.metadata or {}
    assert metadata["/Title"] == "Résumé · Antony Wilms"
    assert metadata["/Author"] == "Antony Wilms"
    assert str(reader.root_object["/Lang"]) == "en"


@needs_css
def test_the_pdf_passes_its_own_check_with_the_sites_fonts(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    settings.FACTS_SHOW_DRAFTS = False
    target = tmp_path / "resume.pdf"
    target.write_bytes(pdf_of(client))
    report, errors = check_pdf(target, font_prefix=PDF_FONT_PREFIX)
    assert errors == []
    assert report is not None
    assert report.page_count <= 4
    uris = links(PdfReader(target))
    assert "https://www.linkedin.com/in/antony-wilms/" in uris
    assert all(uri.startswith(("https://", "mailto:")) for uri in uris)


@needs_css
def test_links_on_the_site_become_absolute_on_its_origin(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = False
    settings.SITE_LINKS = {**settings.SITE_LINKS, "email": "someone@example.com"}
    reader, _ = read(pdf_of(client))
    uris = links(reader)
    assert "mailto:someone@example.com" in uris
    assert not any("testserver" in uri for uri in uris)


@needs_css
def test_the_view_resolves_internal_links_on_the_site_origin(client: Client, settings: Any) -> None:
    """Codex review round 2: the case study (item 7c) is an internal link; in the PDF it is
    the full address on SITE_ORIGIN, whatever that origin is."""
    from apps.core import services

    real = services.destinations

    def with_case_study(*args: Any, **kwargs: Any) -> dict[str, services.Destination]:
        links = real(*args, **kwargs)
        links["case_quizlive"] = services.Destination("case_quizlive", "/work/quizlive/")
        return links

    settings.FACTS_SHOW_DRAFTS = False
    settings.SITE_ORIGIN = "https://portfolio.example"
    with mock.patch.object(services, "destinations", with_case_study):
        reader, _ = read(pdf_of(client))
    assert "https://portfolio.example/work/quizlive/" in links(reader)


@needs_css
def test_production_leaves_the_drafts_out(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = False
    _, text = read(pdf_of(client))
    assert "nutriapp" not in text
    assert claim("education-lean-six-sigma-yellow-belt") not in text
    assert "DRAFT" not in text.upper()


@needs_css
def test_the_preview_shows_drafts_with_their_badge(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    _, text = read(pdf_of(client))
    belt = claim("education-lean-six-sigma-yellow-belt")
    assert belt in text
    after = text[text.index(belt) : text.index("LANGUAGES")]
    assert after.rstrip().endswith("DRAFT")  # the badge follows its line (uppercase in CSS)


@needs_css
def test_a_private_fact_stays_out_even_in_the_preview(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    facts_with(tmp_path, settings, skills_backend={"public": False})
    settings.FACTS_SHOW_DRAFTS = True
    _, text = read(pdf_of(client))
    assert claim("skills-backend") not in text
    assert claim("skills-frontend") in text


@needs_css
def test_a_draft_profile_leaves_no_name_and_no_author(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    import yaml

    raw = yaml.safe_load(FACTS_FILE.read_text(encoding="utf-8"))
    raw["profile"]["status"] = "draft"
    target = tmp_path / "facts.yaml"
    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = target
    settings.FACTS_SHOW_DRAFTS = False
    reader, text = read(pdf_of(client))
    assert text.startswith("Résumé")
    assert "Antony Wilms" not in text
    assert "/Author" not in (reader.metadata or {})


# --- check_pdf: the file as a reader opens it -----------------------------------------------


def make_pdf(tmp_path: Path, body: str, head: str = "") -> Path:
    target = tmp_path / "resume.pdf"
    target.write_bytes(render_pdf(page(head, body), base_url=f"{ORIGIN}/resume.pdf", roots=[]))
    return target


def test_a_link_inside_the_site_becomes_its_full_address(tmp_path: Path) -> None:
    """Codex review, item 7b2 (AC-2): a path such as the case study's (item 7c) resolves on
    SITE_ORIGIN, the published site, never on the test client's host."""
    target = make_pdf(tmp_path, '<p><a href="/work/quizlive/">Case study</a></p>')
    assert links(PdfReader(target)) == [f"{ORIGIN}/work/quizlive/"]
    assert check_pdf(target, font_prefix=None)[1] == []


@pytest.mark.parametrize(
    "uri",
    [
        "https:/resume/",  # https without a host
        "mailto:",  # mailto without anyone to write to
        "https://example.com/?next=testserver",  # the test host outside the host part
        "https://testserver/resume/",
    ],
)
def test_a_bad_link_in_the_written_pdf_fails(tmp_path: Path, uri: str) -> None:
    """Codex review round 2 (AC-2): every link annotation, decoded, as a reader follows it."""
    from pypdf import PdfWriter
    from pypdf.generic import NameObject, TextStringObject

    target = make_pdf(tmp_path, '<p><a href="https://example.com/">x</a></p>')
    writer = PdfWriter(clone_from=target)
    annots: Any = writer.pages[0]["/Annots"]
    for annot in annots:
        action: Any = annot.get_object()["/A"]
        action[NameObject("/URI")] = TextStringObject(uri)
    with target.open("wb") as out:
        writer.write(out)
    _, errors = check_pdf(target, font_prefix=None)
    assert any(repr(uri) in error for error in errors), errors


def test_a_plain_a4_pdf_passes(tmp_path: Path) -> None:
    target = make_pdf(tmp_path, '<p>Hello <a href="https://example.com/">there</a></p>')
    report, errors = check_pdf(target, font_prefix=None)
    assert errors == []
    assert report is not None
    assert report.page_count == 1


def test_a_file_that_is_not_a_pdf_fails(tmp_path: Path) -> None:
    target = tmp_path / "resume.pdf"
    target.write_bytes(b"<html>")
    assert check_pdf(target) == (None, ["resume.pdf is not a PDF."])
    target.write_bytes(b"%PDF-1.7 broken")
    report, errors = check_pdf(target)
    assert report is None
    assert "cannot be read" in errors[0]


@pytest.mark.parametrize(
    ("body", "head", "kwargs", "expected"),
    [
        ("<p>x</p>" * 5, "<style>p{break-after:page}</style>", {}, "5 pages"),
        ("<p>x</p>", "<style>@page{size:letter}</style>", {}, "not A4"),
        ("<p>x</p>", "", {"budget": 100}, "over the budget"),
        ("<p>x</p>", "", {"font_prefix": "AW-"}, "not the site's"),
        ('<p><a href="http://example.com/">x</a></p>', "", {}, "not a full https"),
        ('<p><a href="https://testserver/x">x</a></p>', "", {}, "the test host"),
        ("<p>testserver</p>", "", {}, "contains 'testserver'"),
        ("<p></p>", "", {}, "no text"),
    ],
)
def test_check_pdf_finds_each_problem(
    tmp_path: Path, body: str, head: str, kwargs: dict[str, Any], expected: str
) -> None:
    kwargs.setdefault("font_prefix", None)
    _, errors = check_pdf(make_pdf(tmp_path, body, head), **kwargs)
    assert any(expected in error for error in errors), errors


def test_a_pdf_without_a_language_fails(tmp_path: Path) -> None:
    target = tmp_path / "resume.pdf"
    html = "<!doctype html><html><head><title>T</title></head><body><p>x</p></body></html>"
    target.write_bytes(render_pdf(html, base_url=f"{ORIGIN}/resume.pdf", roots=[]))
    _, errors = check_pdf(target, font_prefix=None)
    assert "resume.pdf has no language (/Lang)." in errors


def rewrite_fonts(target: Path, change: Any) -> None:
    """Apply ``change`` to every font dictionary of the PDF at ``target``."""
    from pypdf import PdfWriter

    writer = PdfWriter(clone_from=target)
    for pdf_page in writer.pages:
        resources: Any = pdf_page["/Resources"]
        for font in resources["/Font"].values():
            change(font.get_object())
    with target.open("wb") as out:
        writer.write(out)


def test_a_font_that_is_only_named_fails(tmp_path: Path) -> None:
    """Codex review, item 7b2 (AC-2): the name alone would pass; a reader replaces the font."""
    from pypdf.generic import NameObject

    target = make_pdf(tmp_path, "<p>Hello</p>")
    assert check_pdf(target, font_prefix=None)[1] == []

    def drop_program(font: Any) -> None:
        holder = font["/DescendantFonts"][0].get_object() if "/DescendantFonts" in font else font
        descriptor = holder["/FontDescriptor"].get_object()
        for key in ("/FontFile", "/FontFile2", "/FontFile3"):
            descriptor.pop(NameObject(key), None)

    rewrite_fonts(target, drop_program)
    _, errors = check_pdf(target, font_prefix=None)
    assert any("not embedded" in error for error in errors), errors


def test_a_font_that_is_not_a_subset_fails(tmp_path: Path) -> None:
    from pypdf.generic import NameObject

    target = make_pdf(tmp_path, "<p>Hello</p>")

    def full_name(font: Any) -> None:
        own = str(font["/BaseFont"]).split("+")[-1]
        font[NameObject("/BaseFont")] = NameObject(f"/{own}")

    rewrite_fonts(target, full_name)
    _, errors = check_pdf(target, font_prefix=None)
    assert any("not a subset" in error for error in errors), errors


def test_a_pdf_without_a_title_fails(tmp_path: Path) -> None:
    target = tmp_path / "resume.pdf"
    html = "<!doctype html><html><body><p>x</p></body></html>"
    target.write_bytes(render_pdf(html, base_url=f"{ORIGIN}/resume.pdf", roots=[]))
    _, errors = check_pdf(target, font_prefix=None)
    assert "resume.pdf has no title." in errors


# --- the build publishes it (the real stylesheet and fonts) ----------------------------------


@needs_css
def test_the_build_publishes_the_pdf_and_checks_it(settings: Any, tmp_path: Path) -> None:
    from apps.core.static_build import build_site

    settings.STATIC_BUILD = True
    settings.FACTS_SHOW_DRAFTS = False
    settings.STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
    }
    out = tmp_path / "build"
    point_to_build(settings, out)
    report = build_site(out, allow_provisional=True)  # the real font rule: PDF_FONT_PREFIX
    pdf_file = out / "resume.pdf"
    assert pdf_file.read_bytes().startswith(b"%PDF-")
    assert [d.url for d in report.documents] == ["/resume.pdf"]
    assert report.documents[0].size == pdf_file.stat().st_size
    # The PDF is a file, not a page: no HTML checks, no resume.pdf/index.html.
    assert [p.url for p in report.pages] == ["/", "/resume/", "/404.html"]
    assert not (out / "resume.pdf" / "index.html").exists()
    for html_page in ("index.html", "resume/index.html"):
        assert 'href="/resume.pdf"' in (out / html_page).read_text(encoding="utf-8")
    reader = PdfReader(pdf_file)
    assert str(reader.root_object["/Lang"]) == "en"
    assert "Generated from content/facts.yaml on" in flat(reader.pages[-1].extract_text())


def test_a_route_with_a_file_name_is_written_as_that_file(tmp_path: Path) -> None:
    from apps.core.static_build import page_file

    assert page_file(tmp_path, "/resume.pdf") == tmp_path / "resume.pdf"
    assert page_file(tmp_path, "/resume/") == tmp_path / "resume" / "index.html"
    assert page_file(tmp_path, "/v1.2/") == tmp_path / "v1.2" / "index.html"
