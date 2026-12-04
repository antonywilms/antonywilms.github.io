"""Static site generation (ADR-0008): the logic behind ``manage.py build_static``.

The site is rendered ahead of time with Django's test client and written to a directory
that GitHub Pages serves as is. The build is also the quality gate of the published site:
it fails on a route that does not answer 200, an internal link or resource missing from the
output, a page over the weight budget, a URL pattern nobody classified, and any trace of the
test host name in a generated file. The résumé PDF (item 7b2) is a published file, not a page:
it is checked on its own (``check_pdf``), as a reader would open it.
"""

from __future__ import annotations

import gzip
import os
import re
import shutil
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urljoin, urlsplit

from django.conf import settings
from django.contrib.staticfiles.storage import staticfiles_storage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client
from django.urls import NoReverseMatch, URLPattern, URLResolver, get_resolver, reverse
from django.utils.csp import build_policy
from django.utils.functional import empty

# Routes that are published, by URL name. Their paths come from ``reverse()``.
PUBLISHED_ROUTE_NAMES: tuple[str, ...] = (
    "home",
    "resume",
    "work_quizlive",
    "work_nutriapp",
    "resume_pdf",
)
# Published routes whose page may not exist yet, by URL name, with the case study each one is
# (services.case_study_ready, item 7d). They are classified like every published route (so a
# missing pattern still fails), but rendered only once ready; until then they are left out of
# the build, and nothing links to them. A ready page that does not answer 200 still fails.
CONDITIONAL_ROUTES: dict[str, str] = {"work_nutriapp": "nutriapp"}
# Static folders whose files are published only where a built page uses them: a file of a
# conditional page (nutriapp's screens, item 7d-3) leaves the build with the facts that let the
# page draw it, and collectstatic's unhashed originals never ship (review 7d-3 F-2).
CONDITIONAL_STATIC: tuple[str, ...] = ("img/nutriapp",)
# Published routes that are PDF files, not HTML pages: no page checks, ``check_pdf`` instead.
PDF_ROUTE_NAMES: frozenset[str] = frozenset({"resume_pdf"})
# Routes that exist for the running server only and never reach the published site.
EXCLUDED_ROUTE_NAMES: frozenset[str] = frozenset({"healthz"})
# The admin is excluded by namespace, so a different ADMIN_URL prefix still passes.
EXCLUDED_NAMESPACES: frozenset[str] = frozenset({"admin"})

# Page weight: gzip level 9 bytes of the HTML plus every same-origin file it loads.
PAGE_BUDGET_BYTES = 200 * 1024
# A lazy image is not part of the page weight but is limited on its own, on disk.
LAZY_IMAGE_LIMIT_BYTES = 150 * 1024
# The résumé PDF (item 7b2): its size on disk, its pages, and the fonts it may embed (the
# site's own families, "AW Sans" and "AW Mono"; a system font means a fallback crept in).
PDF_BUDGET_BYTES = 300 * 1024
PDF_MAX_PAGES = 4
PDF_FONT_PREFIX = "AW-"
# A subset font's name: six capital letters, "+", then the font's own name (PDF 32000, 9.6.4).
_SUBSET_NAME = re.compile(r"^[A-Z]{6}\+(.+)$")
# A4 in PostScript points, and how far a page may be from it (rounding).
A4_POINTS = (595.28, 841.89)
_A4_TOLERANCE = 1.0

# <meta http-equiv> cannot carry these directives (CSP spec, "delivered via meta").
META_FORBIDDEN_DIRECTIVES: frozenset[str] = frozenset(
    {"frame-ancestors", "report-uri", "report-to", "sandbox"}
)
# The only settings module the command accepts; it may only write to ``BASE_DIR / "build"``.
PUBLISH_SETTINGS_MODULE = "config.settings.static"
NOT_FOUND_PATH = "/__page-not-found__/"
TEST_HOST = "testserver"
# Link relations that describe the page and load nothing.
NON_LOADING_RELS: frozenset[str] = frozenset(
    {"canonical", "alternate", "prev", "next", "author", "me", "license", "help"}
)

# Logos are third-party files: each one's source and status is a row of this README, inside a
# static directory. A row marked "provisional" (a file not cleared for publication) stops the
# build until the official file replaces it (ADR-0010). The registry fails closed: a logo
# without a row, a row the gate cannot read or an unknown status also stops the build.
LOGO_DIR = Path("img/logos")
LOGO_README = LOGO_DIR / "README.md"
LOGO_COLUMNS: tuple[str, ...] = (
    "File",
    "Organisation",
    "Source",
    "Added",
    "Before launch",
    "Status",
)
LOGO_STATUSES: frozenset[str] = frozenset({"official", "provisional"})
_LOGO_FILE_CELL = re.compile(r"^`([^`]+)`$")
_TABLE_SEPARATOR_CELL = re.compile(r"^:?-{3,}:?$")

_DEFAULT_PORTS: dict[str, int] = {"http": 80, "https": 443}
# ASCII whitespace as the HTML standard defines it (srcset parsing).
_HTML_SPACE = " \t\n\f\r"

_CSS_URL = re.compile(r"""url\(\s*(['"]?)(.*?)\1\s*\)""", re.IGNORECASE)


class BuildError(Exception):
    """The build found something that must not be published."""


@dataclass(frozen=True)
class Route:
    name: str
    path: str


@dataclass(frozen=True)
class Reference:
    """A same-document-or-same-site URL found in a page."""

    tag: str
    url: str
    rel: str = ""
    lazy: bool = False
    # Images and sources that are alternatives of each other (srcset, <picture>) share a group:
    # the browser loads one of them.
    group: int | None = None


@dataclass(frozen=True)
class PageReport:
    url: str
    weight: int


@dataclass(frozen=True)
class DocumentReport:
    url: str
    size: int
    page_count: int


@dataclass(frozen=True)
class BuildReport:
    pages: tuple[PageReport, ...]
    file_count: int
    documents: tuple[DocumentReport, ...] = ()
    # Files built only because the caller allowed provisional files (never for publishing).
    provisional: tuple[str, ...] = ()
    # Conditional routes left out because their page may not exist yet (CONDITIONAL_ROUTES).
    left_out: tuple[str, ...] = ()


@dataclass
class _PageAnalysis:
    weight: int = 0
    errors: list[str] = field(default_factory=list)


def meta_csp_policy(policy: Mapping[str, Any]) -> str:
    """The ``SECURE_CSP`` policy as a ``<meta>`` value: no nonce and no header-only directives."""
    allowed = {k: v for k, v in policy.items() if k not in META_FORBIDDEN_DIRECTIVES}
    return build_policy(allowed, nonce=None)


def classify_routes(
    patterns: Sequence[URLPattern | URLResolver] | None = None,
    *,
    published: Sequence[str] = PUBLISHED_ROUTE_NAMES,
) -> list[Route]:
    """Return the routes to publish; fail on any pattern that is neither published nor excluded."""
    urlpatterns = get_resolver().url_patterns if patterns is None else patterns
    routes: list[Route] = []
    seen: dict[str, str] = {}
    for pattern in urlpatterns:
        if isinstance(pattern, URLResolver):
            if pattern.namespace in EXCLUDED_NAMESPACES:
                continue
            raise BuildError(
                f"URL resolver {str(pattern.pattern)!r} is neither published nor excluded; "
                "classify it in apps/core/static_build.py."
            )
        name = pattern.name
        if name in EXCLUDED_ROUTE_NAMES:
            continue
        if name is None or name not in published:
            raise BuildError(
                f"URL pattern {str(pattern.pattern)!r} (name {name!r}) is neither published nor "
                "excluded; classify it in apps/core/static_build.py."
            )
        if name in seen:
            raise BuildError(
                f"Published route name {name!r} is used by two patterns: "
                f"{seen[name]!r} and {str(pattern.pattern)!r}."
            )
        seen[name] = str(pattern.pattern)
        try:
            routes.append(Route(name=name, path=reverse(name)))
        except NoReverseMatch as exc:
            raise BuildError(f"Published route {name!r} cannot be reversed: {exc}") from exc
    missing = sorted(set(published) - {route.name for route in routes})
    if missing:
        raise BuildError(f"Published routes missing from the URL configuration: {missing}")
    return routes


def route_ready(name: str) -> bool:
    """Whether a published route renders in this build: always, unless it is conditional and
    its case study may not exist yet, with the facts the build itself publishes."""
    if name not in CONDITIONAL_ROUTES:
        return True
    from django.conf import settings

    from . import services
    from .facts import load_factbook

    return services.case_study_ready(
        load_factbook(), CONDITIONAL_ROUTES[name], show_drafts=settings.FACTS_SHOW_DRAFTS
    )


def conditional_pages() -> dict[str, bool]:
    """Each conditional page's file, relative to the build, and whether this build must hold
    it (scripts/check_publish_tree.py checks the published tree against it)."""
    root = Path("/build-root")
    return {
        page_file(root, reverse(name)).relative_to(root).as_posix(): route_ready(name)
        for name in CONDITIONAL_ROUTES
    }


def page_file(output_dir: Path, url_path: str) -> Path:
    """``/`` is ``index.html``; ``/work/`` is ``work/index.html``; ``/resume.pdf`` is itself."""
    subpath = url_path.strip("/")
    if not subpath:
        return output_dir / "index.html"
    if not url_path.endswith("/") and Path(subpath).suffix:
        return output_dir / subpath
    return output_dir / subpath / "index.html"


def prepare_output_dir(output_dir: Path, allowed_dir: Path | None = None) -> None:
    """Empty the output directory, refusing anything but the configured, real ``build`` dir.

    With ``allowed_dir`` (the command's path) the resolved target must also be exactly that
    directory, so a ``build`` folder elsewhere on the disk is never removed.
    """
    configured = Path(settings.STATIC_BUILD_DIR)
    if output_dir != configured or output_dir.name != "build":
        raise BuildError(f"Refusing to clean {output_dir}: it is not the configured build dir.")
    if allowed_dir is not None and output_dir.resolve() != allowed_dir.resolve():
        raise BuildError(
            f"Refusing to clean {output_dir}: the build may only write to {allowed_dir}."
        )
    if os.path.islink(output_dir) or output_dir.is_junction():
        raise BuildError(f"Refusing to clean {output_dir}: it is a symbolic link or junction.")
    if output_dir.exists():
        if not output_dir.is_dir():
            raise BuildError(f"{output_dir} exists and is not a directory.")
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)


def _require_static_settings(output_dir: Path) -> None:
    if not settings.STATIC_BUILD:
        raise BuildError(
            "Run the build with the static settings: "
            "DJANGO_SETTINGS_MODULE=config.settings.static uv run python manage.py build_static"
        )
    if settings.DEBUG or settings.FACTS_SHOW_DRAFTS:
        raise BuildError("The build must run with DEBUG off and without draft facts.")
    if Path(settings.STATIC_ROOT) != output_dir / "static":
        raise BuildError("STATIC_ROOT must be the 'static' directory inside the build directory.")


@dataclass(frozen=True)
class LogoRegistry:
    """What a static directory's logo README says, and why it cannot be trusted, if it cannot."""

    provisional: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()


def _table_cells(line: str) -> list[str] | None:
    """The cells of a Markdown table row written with both outer pipes, else None."""
    stripped = line.strip()
    if len(stripped) < 2 or not (stripped.startswith("|") and stripped.endswith("|")):
        return None
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def _parse_logo_table(text: str) -> tuple[dict[str, str], list[str]]:
    """Each file's status by name, and every line of the table the gate could not read.

    Every line that contains a pipe is part of the table: the header with exactly
    ``LOGO_COLUMNS``, the separator, then one row per file.
    """
    statuses: dict[str, str] = {}
    errors: list[str] = []
    lines = [line for line in text.splitlines() if "|" in line]
    if len(lines) < 2 or _table_cells(lines[0]) != list(LOGO_COLUMNS):
        return statuses, [f"the table must have the columns {' | '.join(LOGO_COLUMNS)}"]
    separator = _table_cells(lines[1]) or []
    if len(separator) != len(LOGO_COLUMNS) or not all(
        _TABLE_SEPARATOR_CELL.match(cell) for cell in separator
    ):
        errors.append(f"line {lines[1].strip()!r} is not the table's separator row")
    for line in lines[2:]:
        cells = _table_cells(line)
        file_cell = _LOGO_FILE_CELL.match(cells[0]) if cells else None
        if cells is None or len(cells) != len(LOGO_COLUMNS) or file_cell is None:
            errors.append(f"cannot read the row {line.strip()!r}")
            continue
        name, status = file_cell.group(1), cells[-1].lower()
        if status not in LOGO_STATUSES:
            errors.append(f"{name} has the unknown status {cells[-1]!r}")
        elif name in statuses:
            errors.append(f"{name} has two rows")
        else:
            statuses[name] = status
    return statuses, errors


def read_logo_registry(static_dir: Path) -> LogoRegistry:
    """Read ``LOGO_README`` in one static directory against the logo files beside it."""
    logo_dir = static_dir / LOGO_DIR
    readme = static_dir / LOGO_README
    files = (
        sorted(
            path.relative_to(logo_dir).as_posix()
            for path in logo_dir.rglob("*")
            if path.is_file() and path != readme
        )
        if logo_dir.is_dir()
        else []
    )
    if not readme.is_file():
        if files:
            return LogoRegistry(
                errors=(f"{static_dir}: logo files but no {LOGO_README.as_posix()}",)
            )
        return LogoRegistry()
    where = (static_dir / LOGO_README).as_posix()
    try:
        text = readme.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return LogoRegistry(errors=(f"{where}: cannot read it as UTF-8",))
    statuses, problems = _parse_logo_table(text)
    problems += [f"{name} has no row" for name in files if name not in statuses]
    problems += [f"{name} has a row but no file" for name in statuses if name not in files]
    return LogoRegistry(
        provisional=tuple(sorted(n for n, s in statuses.items() if s == "provisional")),
        errors=tuple(f"{where}: {problem}" for problem in problems),
    )


def logo_registry() -> LogoRegistry:
    """The logo registry of every ``STATICFILES_DIRS`` entry, merged."""
    provisional: list[str] = []
    errors: list[str] = []
    for entry in settings.STATICFILES_DIRS:
        registry = read_logo_registry(Path(entry[1] if isinstance(entry, tuple) else entry))
        provisional += registry.provisional
        errors += registry.errors
    return LogoRegistry(provisional=tuple(sorted(provisional)), errors=tuple(errors))


def collect_static() -> None:
    """Run ``collectstatic`` into ``STATIC_ROOT`` with a fresh storage (no stale manifest)."""
    staticfiles_storage._wrapped = empty  # type: ignore[attr-defined]  # reset the lazy object
    try:
        # The admin is not published; ignoring its folder keeps its assets out of the site.
        call_command("collectstatic", interactive=False, verbosity=0, ignore_patterns=["admin"])
    except (ValueError, CommandError) as exc:
        raise BuildError(f"collectstatic failed: {exc}") from exc


def prune_unused_static(output_dir: Path, pages: Mapping[str, Path]) -> list[str]:
    """Delete every file in a ``CONDITIONAL_STATIC`` folder that no built HTML page names;
    return their paths under ``static/``. A page names a file by its hashed path."""
    html = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for path in pages.values()
        if path.suffix == ".html"
    )
    removed = []
    for folder in CONDITIONAL_STATIC:
        root = output_dir / "static" / folder
        if not root.is_dir():
            continue
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            name = path.relative_to(output_dir / "static").as_posix()
            if f"/{name}" not in html:
                path.unlink()
                removed.append(name)
        if not any(root.rglob("*")):
            root.rmdir()
    return removed


def _get_page(client: Client, url_path: str, expected_status: int) -> bytes:
    from .pdf import PdfError  # pdf imports nothing native at import time

    try:
        response = client.get(url_path)
    except PdfError as exc:
        raise BuildError(f"Rendering {url_path} failed: {exc}") from exc
    except ValueError as exc:  # {% static %} cannot find a manifest entry (CSS not built?)
        raise BuildError(
            f"Rendering {url_path} failed: {exc} (run `npm run build:css` first?)"
        ) from exc
    if response.status_code != expected_status:
        raise BuildError(f"{url_path} answered {response.status_code}, expected {expected_status}.")
    return bytes(response.content)


def render_pages(output_dir: Path, routes: Sequence[Route]) -> dict[str, Path]:
    """Render every route and the 404 page; return the written files by public URL."""
    client = Client()
    written: dict[str, Path] = {}
    for route in routes:
        target = page_file(output_dir, route.path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(_get_page(client, route.path, 200))
        written[route.path] = target
    not_found = output_dir / "404.html"
    not_found.write_bytes(_get_page(client, NOT_FOUND_PATH, 404))
    written["/404.html"] = not_found
    return written


class _ReferenceParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[Reference] = []
        self._groups = 0
        self._picture_group: int | None = None
        self._picture_start = 0

    def _new_group(self) -> int:
        self._groups += 1
        return self._groups

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        if tag == "picture":
            self._picture_group = self._new_group()
            self._picture_start = len(self.references)
            return
        if tag in {"img", "source"}:
            group = self._picture_group if self._picture_group is not None else self._new_group()
            lazy = tag == "img" and values.get("loading", "").lower() == "lazy"
            urls = [values["src"]] if "src" in values else []
            urls += _srcset_urls(values.get("srcset", ""))
            self.references += [Reference(tag, u.strip(), lazy=lazy, group=group) for u in urls]
            return
        if tag in {"a", "area", "link"}:
            url = values.get("href")
        elif tag in {"script", "audio", "video", "iframe"}:
            url = values.get("src")
        else:
            return
        if url is not None:
            self.references.append(Reference(tag=tag, url=url.strip(), rel=values.get("rel", "")))

    def handle_endtag(self, tag: str) -> None:
        if tag != "picture" or self._picture_group is None:
            return
        # The <img> decides the loading policy of the <source> candidates before it.
        picture = self.references[self._picture_start :]
        if any(ref.lazy for ref in picture):
            for index in range(self._picture_start, len(self.references)):
                self.references[index] = replace(self.references[index], lazy=True)
        self._picture_group = None


def _srcset_urls(srcset: str) -> list[str]:
    """The URL of every candidate in a ``srcset`` value, per the HTML standard's parser.

    A URL runs until whitespace, so it may contain commas; trailing commas end a candidate
    without descriptors. Otherwise the descriptors run until a comma outside parentheses.
    """
    urls: list[str] = []
    pos, end = 0, len(srcset)
    while True:
        while pos < end and (srcset[pos] in _HTML_SPACE or srcset[pos] == ","):
            pos += 1
        if pos >= end:
            return urls
        start = pos
        while pos < end and srcset[pos] not in _HTML_SPACE:
            pos += 1
        url = srcset[start:pos]
        if url.endswith(","):
            url = url.rstrip(",")
        else:
            depth = 0
            while pos < end:
                char = srcset[pos]
                pos += 1
                if char == "(":
                    depth += 1
                elif char == ")" and depth:
                    depth -= 1
                elif char == "," and not depth:
                    break
        if url:
            urls.append(url)


def extract_references(html: str) -> list[Reference]:
    """Every link and resource URL in the HTML."""
    parser = _ReferenceParser()
    parser.feed(html)
    parser.close()
    return parser.references


def _is_same_site(url: str) -> bool:
    """True for site paths and for full URLs on the publication origin (SITE_ORIGIN).

    Other origins and non-file schemes (mailto:, tel:, data:, javascript:) are not checked.
    """
    parts = urlsplit(url)
    if not (url.startswith("//") or parts.scheme in _DEFAULT_PORTS):
        return parts.scheme == ""
    site = urlsplit(settings.SITE_ORIGIN)
    try:
        port = parts.port
    except ValueError:  # not a valid port, so not the publication origin
        return False
    # The host must match and the port must be the scheme's default, written or not
    # (``https://host:443/`` is ``https://host/``); any other port is another origin.
    scheme = parts.scheme or site.scheme
    return parts.hostname == site.hostname and port in {None, _DEFAULT_PORTS[scheme]}


def _resolve(output_dir: Path, base_url: str, url: str) -> Path | None:
    """The file a URL points to inside the output, or None when it is missing."""
    path = unquote(urlsplit(urljoin(base_url, url)).path)  # drops query and fragment
    root = output_dir.resolve()
    candidate = (root / path.lstrip("/")).resolve()
    if not candidate.is_relative_to(root):
        return None
    if candidate.is_dir():
        candidate /= "index.html"
    return candidate if candidate.is_file() else None


def _gzip_size(data: bytes) -> int:
    return len(gzip.compress(data, compresslevel=9, mtime=0))


def _analyze_page(
    output_dir: Path, url: str, html_file: Path, *, lazy_image_limit: int
) -> _PageAnalysis:
    analysis = _PageAnalysis()
    html_bytes = html_file.read_bytes()
    loaded: dict[Path, None] = {}
    alternatives: dict[int, list[Path]] = {}
    for ref in extract_references(html_bytes.decode("utf-8")):
        if not _is_same_site(ref.url):
            continue
        target = _resolve(output_dir, url, ref.url)
        if target is None:
            analysis.errors.append(
                f"{url}: <{ref.tag}> {ref.url!r} points to a file missing from the build."
            )
            continue
        if ref.tag in {"a", "area"} or set(ref.rel.lower().split()) & NON_LOADING_RELS:
            continue
        if ref.lazy:
            size = target.stat().st_size
            if size > lazy_image_limit:
                analysis.errors.append(
                    f"{url}: lazy image {ref.url!r} is {size} bytes, over {lazy_image_limit}."
                )
            continue
        if ref.group is None:
            loaded[target] = None
        else:
            alternatives.setdefault(ref.group, []).append(target)
    # The browser picks one candidate per image; count the heaviest one, the honest worst case,
    # measured as the budget measures it (gzip), not by size on disk.
    sizes: dict[Path, int] = {}

    def weight_of(path: Path) -> int:
        if path not in sizes:
            sizes[path] = _gzip_size(path.read_bytes())
        return sizes[path]

    for candidates in alternatives.values():
        loaded[max(candidates, key=weight_of)] = None
    _follow_css(output_dir, url, loaded, analysis)
    analysis.weight = weight_of(html_file) + sum(weight_of(f) for f in loaded)
    return analysis


def _follow_css(
    output_dir: Path, page_url: str, loaded: dict[Path, None], analysis: _PageAnalysis
) -> None:
    """Add the files that loaded stylesheets reference with ``url()`` (fonts, images)."""
    root = output_dir.resolve()
    queue = [path for path in loaded if path.suffix == ".css"]
    while queue:
        css_file = queue.pop()
        css_url = "/" + css_file.relative_to(root).as_posix()
        for match in _CSS_URL.finditer(css_file.read_text(encoding="utf-8")):
            ref = match.group(2).strip()
            if not ref or ref.startswith("#") or not _is_same_site(ref):
                continue
            target = _resolve(output_dir, css_url, ref)
            if target is None:
                analysis.errors.append(
                    f"{page_url}: {css_url} references {ref!r}, missing from the build."
                )
            elif target not in loaded:
                loaded[target] = None
                if target.suffix == ".css":
                    queue.append(target)


def find_test_host(output_dir: Path) -> list[Path]:
    """Generated files that contain the test client's host name."""
    needle = TEST_HOST.encode()
    return sorted(
        path for path in output_dir.rglob("*") if path.is_file() and needle in path.read_bytes()
    )


def check_site(
    output_dir: Path,
    pages: Mapping[str, Path],
    *,
    page_budget: int = PAGE_BUDGET_BYTES,
    lazy_image_limit: int = LAZY_IMAGE_LIMIT_BYTES,
) -> tuple[list[PageReport], list[str]]:
    """Check links, resources, weight and the test host; return the page reports and errors."""
    reports: list[PageReport] = []
    errors: list[str] = []
    for url, html_file in pages.items():
        analysis = _analyze_page(output_dir, url, html_file, lazy_image_limit=lazy_image_limit)
        errors.extend(analysis.errors)
        if analysis.weight > page_budget:
            errors.append(
                f"{url}: {analysis.weight} bytes compressed, over the budget of {page_budget}."
            )
        reports.append(PageReport(url=url, weight=analysis.weight))
    errors.extend(
        f"{path.relative_to(output_dir).as_posix()} contains {TEST_HOST!r}."
        for path in find_test_host(output_dir)
    )
    return reports, errors


def _font_problem(font: Any) -> tuple[str, str | None]:
    """A font's own name, and why it is not an embedded subset (None when it is one).

    A reader replaces a font that is only named, so the name alone proves nothing: the font
    program (``/FontFile``, ``/FontFile2`` or ``/FontFile3``) must be in its descriptor, which a
    composite (Type0) font keeps in its descendant font.
    """
    base = str(font.get("/BaseFont", "")).lstrip("/")
    match = _SUBSET_NAME.match(base)
    own_name = match.group(1) if match else base
    if not match:
        return own_name, "not a subset"
    holder = font
    if font.get("/Subtype") == "/Type0":
        descendants = font.get("/DescendantFonts")
        holder = descendants.get_object()[0].get_object() if descendants else {}
    descriptor = holder.get("/FontDescriptor")
    descriptor = descriptor.get_object() if descriptor is not None else {}
    if not any(key in descriptor for key in ("/FontFile", "/FontFile2", "/FontFile3")):
        return own_name, "not embedded"
    return own_name, None


def check_pdf(
    pdf_file: Path,
    *,
    budget: int = PDF_BUDGET_BYTES,
    max_pages: int = PDF_MAX_PAGES,
    font_prefix: str | None = PDF_FONT_PREFIX,
) -> tuple[DocumentReport | None, list[str]]:
    """Open the written PDF as a reader would and check it (item 7b2).

    A4 pages, at most ``max_pages``; under ``budget`` bytes; a title and a language; text a
    reader can select; every font embedded as a subset, and only fonts whose name starts with
    ``font_prefix`` (the site's own); and links that are absolute ``https:`` or ``mailto:``
    addresses, none on the test host. The URLs and the text are read decoded, since a PDF
    compresses its content.
    """
    from pypdf import PdfReader  # a development dependency, like WeasyPrint
    from pypdf.errors import PdfReadError

    name = pdf_file.name
    data = pdf_file.read_bytes()
    if not data.startswith(b"%PDF-"):
        return None, [f"{name} is not a PDF."]
    try:
        reader = PdfReader(pdf_file)
        pages = list(reader.pages)
        text = "\n".join(page.extract_text() for page in pages)
    except (PdfReadError, ValueError) as exc:
        return None, [f"{name} cannot be read: {exc}"]
    errors: list[str] = []
    if len(data) > budget:
        errors.append(f"{name}: {len(data)} bytes, over the budget of {budget}.")
    if not 1 <= len(pages) <= max_pages:
        errors.append(f"{name}: {len(pages)} pages; a résumé has 1 to {max_pages}.")
    if not text.strip():
        errors.append(f"{name} has no text a reader can select.")
    metadata: Mapping[str, Any] = reader.metadata or {}
    if not metadata.get("/Title"):
        errors.append(f"{name} has no title.")
    if not reader.root_object.get("/Lang"):
        errors.append(f"{name} has no language (/Lang).")
    fonts: set[str] = set()
    not_embedded: set[str] = set()
    uris: list[str] = []
    for number, page in enumerate(pages, start=1):
        width, height = float(page.mediabox.width), float(page.mediabox.height)
        if abs(width - A4_POINTS[0]) > _A4_TOLERANCE or abs(height - A4_POINTS[1]) > _A4_TOLERANCE:
            errors.append(f"{name}: page {number} is {width:.0f}x{height:.0f} pt, not A4.")
        resources: Any = page.get("/Resources")
        font_dict: Any = resources.get_object().get("/Font") if resources is not None else None
        for font in font_dict.get_object().values() if font_dict is not None else ():
            own_name, problem = _font_problem(font.get_object())
            fonts.add(own_name)
            if problem:
                not_embedded.add(f"{own_name} ({problem})")
        for annot in page.get("/Annots", None) or []:
            action = annot.get_object().get("/A")
            uri = action.get_object().get("/URI") if action else None
            if uri is not None:
                uris.append(str(uri))
    if not_embedded:
        errors.append(f"{name} has fonts a reader would replace: {sorted(not_embedded)}.")
    if font_prefix is not None:
        foreign = sorted(font for font in fonts if not font.startswith(font_prefix))
        if not fonts or foreign:
            errors.append(f"{name} embeds fonts that are not the site's: {foreign or 'none'}.")
    for uri in uris:
        parts = urlsplit(uri)
        # A link goes somewhere: a host for https:, someone to write to for mailto:.
        full = (parts.scheme == "https" and bool(parts.hostname)) or (
            parts.scheme == "mailto" and "@" in parts.path
        )
        if not full:
            errors.append(f"{name}: link {uri!r} is not a full https: or mailto: address.")
        if TEST_HOST in uri.lower():
            errors.append(f"{name}: link {uri!r} names the test host.")
    trace = [str(v) for v in metadata.values()]
    if any(TEST_HOST in value for value in [text, *trace]):
        errors.append(f"{name} contains {TEST_HOST!r} in its text or metadata.")
    return DocumentReport(url="", size=len(data), page_count=len(pages)), errors


def build_site(
    output_dir: Path,
    *,
    allowed_dir: Path | None = None,
    page_budget: int = PAGE_BUDGET_BYTES,
    lazy_image_limit: int = LAZY_IMAGE_LIMIT_BYTES,
    allow_provisional: bool = False,
    pdf_font_prefix: str | None = PDF_FONT_PREFIX,
) -> BuildReport:
    """Build the site into ``output_dir`` or raise ``BuildError`` listing every problem.

    ``allowed_dir`` is the only directory the build may clean (see ``prepare_output_dir``).
    ``allow_provisional`` lets the quality gate (check.py, CI) build a tree with provisional
    files; the build that is published never passes it. ``pdf_font_prefix`` is for the tests,
    whose synthetic stylesheet has no site fonts.
    """
    _require_static_settings(output_dir)
    registry = logo_registry()
    if registry.errors:
        # Never skipped by ``allow_provisional``: an unreadable registry could hide anything.
        raise BuildError("The logo registry cannot be read:\n- " + "\n- ".join(registry.errors))
    provisional = registry.provisional
    if provisional and not allow_provisional:
        raise BuildError(
            f"Provisional files are not cleared for publication ({LOGO_README.as_posix()}): "
            + ", ".join(provisional)
        )
    routes = classify_routes()
    left_out = tuple(route.path for route in routes if not route_ready(route.name))
    routes = [route for route in routes if route.path not in left_out]
    prepare_output_dir(output_dir, allowed_dir)
    collect_static()
    pages = render_pages(output_dir, routes)
    prune_unused_static(output_dir, pages)
    (output_dir / ".nojekyll").write_bytes(b"")
    # The manifest only serves ``{% static %}`` during the build; the site does not need it.
    (output_dir / "static" / "staticfiles.json").unlink(missing_ok=True)
    pdf_paths = {route.path for route in routes if route.name in PDF_ROUTE_NAMES}
    html_pages = {url: path for url, path in pages.items() if url not in pdf_paths}
    reports, errors = check_site(
        output_dir, html_pages, page_budget=page_budget, lazy_image_limit=lazy_image_limit
    )
    documents: list[DocumentReport] = []
    for url in sorted(pdf_paths):
        document, pdf_errors = check_pdf(pages[url], font_prefix=pdf_font_prefix)
        errors.extend(pdf_errors)
        if document is not None:
            documents.append(replace(document, url=url))
    if errors:
        raise BuildError("Static build failed:\n- " + "\n- ".join(errors))
    file_count = sum(1 for path in output_dir.rglob("*") if path.is_file())
    return BuildReport(
        pages=tuple(reports),
        file_count=file_count,
        provisional=provisional,
        documents=tuple(documents),
        left_out=left_out,
    )
