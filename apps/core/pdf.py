"""The résumé as a PDF (V.7 item 7b2): WeasyPrint renders the résumé page's HTML.

WeasyPrint reads nothing but the site's own static files. ``LocalStaticFetcher`` maps a URL on
the publication origin under ``STATIC_URL`` to a file inside an explicit root (the collected
``STATIC_ROOT`` in the build; the static source folders in the local preview) and refuses
anything else, ``file:`` included. A refusal or a missing file stops the render, so a PDF
without its stylesheet or fonts is never written. (The stylesheet's metric-matched fallbacks,
``src: local("Arial")``, would make WeasyPrint ask for a system font file; they are declared for
the screen only, so the print media of the PDF never asks.)

WeasyPrint needs Pango (a native library). It is imported only when a PDF is made, so the rest
of the site and its tests do not depend on it.
"""

from __future__ import annotations

import mimetypes
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote, urlsplit

from django.conf import settings
from django.contrib.staticfiles import finders

if TYPE_CHECKING:  # pragma: no cover
    from weasyprint.urls import URLFetcherResponse

# What a résumé page may load: its stylesheet, its fonts and its images.
FETCHABLE_SUFFIXES: frozenset[str] = frozenset({".css", ".woff2", ".woff", ".svg", ".png", ".webp"})
_TYPES = {".woff2": "font/woff2", ".woff": "font/woff", ".webp": "image/webp"}
_DEFAULT_PORTS = {"http": 80, "https": 443}

INSTALL_HELP = (
    "WeasyPrint cannot load Pango, the native library it needs to make the résumé PDF. "
    "Linux: apt-get install libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0. "
    "Windows: install MSYS2, run `pacman -S mingw-w64-ucrt-x86_64-pango` in its shell, and set "
    r"WEASYPRINT_DLL_DIRECTORIES=C:\msys64\ucrt64\bin. See README.md, 'The résumé PDF'."
)


class PdfError(Exception):
    """The résumé PDF cannot be made."""


def static_roots() -> tuple[Path, ...]:
    """The folders the PDF may read: the collected tree in the build, the sources otherwise."""
    if settings.STATIC_BUILD:
        return (Path(settings.STATIC_ROOT),)
    roots: list[Path] = []
    for finder in finders.get_finders():
        for storage in getattr(finder, "storages", {}).values():
            location = getattr(storage, "location", None)
            if location:
                roots.append(Path(location))
    return tuple(roots)


def _same_origin(url: str) -> bool:
    """Scheme, host and port all equal to SITE_ORIGIN's (a default port written or not)."""
    parts, site = urlsplit(url), urlsplit(settings.SITE_ORIGIN)
    try:
        port = parts.port
    except ValueError:
        return False
    # Only a missing port means the default: an explicit 0 is a port of its own.
    if port is None:
        port = _DEFAULT_PORTS.get(parts.scheme)
    site_port = site.port if site.port is not None else _DEFAULT_PORTS.get(site.scheme)
    return (parts.scheme, parts.hostname, port) == (site.scheme, site.hostname, site_port)


class LocalStaticFetcher:
    """Resolve a URL to a static file inside one of ``roots``, or refuse it.

    The WeasyPrint subclass is made in ``render_pdf``; this class holds the rules, so they are
    tested without the native library.
    """

    def __init__(self, roots: Sequence[Path]) -> None:
        self.roots = tuple(root.resolve() for root in roots)
        self.static_path = "/" + settings.STATIC_URL.strip("/") + "/"

    def resolve(self, url: str) -> Path:
        """The file ``url`` names, or ``PdfError`` saying why it may not be read."""
        if not _same_origin(url):
            raise PdfError(f"refused {url!r}: not on {settings.SITE_ORIGIN}")
        parts = urlsplit(url)
        path = unquote(parts.path)
        if not path.startswith(self.static_path):
            raise PdfError(f"refused {url!r}: not under {self.static_path}")
        relative = path[len(self.static_path) :]
        if "\\" in relative or any(part in {"", ".", ".."} for part in relative.split("/")):
            raise PdfError(f"refused {url!r}: not a plain path")
        if Path(relative).suffix.lower() not in FETCHABLE_SUFFIXES:
            raise PdfError(f"refused {url!r}: not a stylesheet, font or image")
        for root in self.roots:
            candidate = (root / relative).resolve()
            # resolve() follows links, so a link that leaves the root is refused here.
            if candidate.is_relative_to(root) and candidate.is_file():
                return candidate
        raise PdfError(f"refused {url!r}: no such file in the static folders")

    def response_parts(self, url: str) -> tuple[bytes, str]:
        """The bytes and media type of ``url``; raise ``PdfError`` when it is refused."""
        file = self.resolve(url)
        kind = _TYPES.get(file.suffix.lower()) or mimetypes.guess_type(file.name)[0]
        return file.read_bytes(), kind or "application/octet-stream"


def _weasyprint() -> Any:
    try:
        import weasyprint  # needs Pango: imported only to make a PDF
    except OSError as exc:  # the native library is missing
        raise PdfError(f"{INSTALL_HELP} ({exc})") from exc
    return weasyprint


def render_pdf(html: str, *, base_url: str, roots: Sequence[Path] | None = None) -> bytes:
    """``html`` as PDF bytes, reading only static files from ``roots`` (``static_roots()``)."""
    weasyprint = _weasyprint()
    from weasyprint.urls import (
        FatalURLFetchingError,
        URLFetcher,
        URLFetcherResponse,
    )

    rules = LocalStaticFetcher(static_roots() if roots is None else roots)

    class Fetcher(URLFetcher):  # type: ignore[misc]  # WeasyPrint ships no type hints
        def fetch(self, url: str, headers: Any = None) -> URLFetcherResponse:
            try:
                body, kind = rules.response_parts(url)
            except PdfError as exc:
                # A BaseException: WeasyPrint stops instead of drawing without the resource.
                raise FatalURLFetchingError(str(exc)) from exc
            return URLFetcherResponse(url, body, {"Content-Type": kind})

    try:
        document = weasyprint.HTML(string=html, base_url=base_url, url_fetcher=Fetcher())
        pdf: bytes = document.write_pdf()
    except FatalURLFetchingError as exc:
        raise PdfError(str(exc)) from exc
    return pdf
