"""Static site generation (ADR-0008): the logic behind ``manage.py build_static``.

The site is rendered ahead of time with Django's test client and written to a directory
that GitHub Pages serves as is. The build is also the quality gate of the published site:
it fails on a route that does not answer 200, an internal link or resource missing from the
output, a page over the weight budget, a URL pattern nobody classified, and any trace of the
test host name in a generated file.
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
PUBLISHED_ROUTE_NAMES: tuple[str, ...] = ("home",)
# Routes that exist for the running server only and never reach the published site.
EXCLUDED_ROUTE_NAMES: frozenset[str] = frozenset({"healthz"})
# The admin is excluded by namespace, so a different ADMIN_URL prefix still passes.
EXCLUDED_NAMESPACES: frozenset[str] = frozenset({"admin"})

# Page weight: gzip level 9 bytes of the HTML plus every same-origin file it loads.
PAGE_BUDGET_BYTES = 200 * 1024
# A lazy image is not part of the page weight but is limited on its own, on disk.
LAZY_IMAGE_LIMIT_BYTES = 150 * 1024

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
class BuildReport:
    pages: tuple[PageReport, ...]
    file_count: int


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


def page_file(output_dir: Path, url_path: str) -> Path:
    """``/`` is ``index.html``; ``/work/`` is ``work/index.html``."""
    subpath = url_path.strip("/")
    return output_dir / subpath / "index.html" if subpath else output_dir / "index.html"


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


def collect_static() -> None:
    """Run ``collectstatic`` into ``STATIC_ROOT`` with a fresh storage (no stale manifest)."""
    staticfiles_storage._wrapped = empty  # type: ignore[attr-defined]  # reset the lazy object
    try:
        # The admin is not published; ignoring its folder keeps its assets out of the site.
        call_command("collectstatic", interactive=False, verbosity=0, ignore_patterns=["admin"])
    except (ValueError, CommandError) as exc:
        raise BuildError(f"collectstatic failed: {exc}") from exc


def _get_page(client: Client, url_path: str, expected_status: int) -> bytes:
    try:
        response = client.get(url_path)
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


def build_site(
    output_dir: Path,
    *,
    allowed_dir: Path | None = None,
    page_budget: int = PAGE_BUDGET_BYTES,
    lazy_image_limit: int = LAZY_IMAGE_LIMIT_BYTES,
) -> BuildReport:
    """Build the site into ``output_dir`` or raise ``BuildError`` listing every problem.

    ``allowed_dir`` is the only directory the build may clean (see ``prepare_output_dir``).
    """
    _require_static_settings(output_dir)
    routes = classify_routes()
    prepare_output_dir(output_dir, allowed_dir)
    collect_static()
    pages = render_pages(output_dir, routes)
    (output_dir / ".nojekyll").write_bytes(b"")
    # The manifest only serves ``{% static %}`` during the build; the site does not need it.
    (output_dir / "static" / "staticfiles.json").unlink(missing_ok=True)
    reports, errors = check_site(
        output_dir, pages, page_budget=page_budget, lazy_image_limit=lazy_image_limit
    )
    if errors:
        raise BuildError("Static build failed:\n- " + "\n- ".join(errors))
    file_count = sum(1 for path in output_dir.rglob("*") if path.is_file())
    return BuildReport(pages=tuple(reports), file_count=file_count)
