"""Site-wide template context."""

from typing import Any

from django.conf import settings
from django.http import HttpRequest

from . import services
from .facts import load_factbook
from .page_copy import load_copy
from .static_build import meta_csp_policy


def site(request: HttpRequest) -> dict[str, Any]:
    """Expose the profile, shared copy, destinations, draft flag, CSP and site origin.

    Every value about Antony passes the facts' visibility rule (approved and public; drafts
    only in the local preview). Under the static build there is no response header to carry
    the Content Security Policy, so the base template writes it as a ``<meta>`` tag (ADR-0008).
    """
    book = load_factbook()
    copy = load_copy(book=book)
    show_drafts = settings.FACTS_SHOW_DRAFTS
    profile = book.profile if (show_drafts or not book.profile.is_draft) else None
    static_build = settings.STATIC_BUILD
    render = services.renderer(book, copy, show_drafts=show_drafts)
    shared = render.group(copy, "shared")
    links = services.destinations(book, show_drafts=show_drafts)
    return {
        "profile": profile,
        "shared": shared,
        "ui": copy.interface.get("page", {}),
        "replay_ui": copy.interface.get("replay", {}),
        "links": links,
        "header_nav": services.header_nav(
            links, shared, services.home_sections(render.group(copy, "home"))
        ),
        "deploy_date": settings.DEPLOY_DATE,
        "show_drafts": show_drafts,
        "static_build": static_build,
        "site_origin": settings.SITE_ORIGIN,
        "csp_meta": meta_csp_policy(settings.SECURE_CSP) if static_build else "",
    }
