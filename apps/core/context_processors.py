"""Site-wide template context."""

from typing import Any

from django.conf import settings
from django.http import HttpRequest

from .facts import load_factbook
from .static_build import meta_csp_policy


def site(request: HttpRequest) -> dict[str, Any]:
    """Expose the profile (from facts.yaml), the draft flag and the static-build CSP.

    Under the static build there is no response header to carry the Content Security Policy,
    so the base template writes it as a ``<meta>`` tag (ADR-0008).
    """
    book = load_factbook()
    show_drafts = settings.FACTS_SHOW_DRAFTS
    profile = book.profile if (show_drafts or not book.profile.is_draft) else None
    static_build = settings.STATIC_BUILD
    return {
        "profile": profile,
        "show_drafts": show_drafts,
        "static_build": static_build,
        "csp_meta": meta_csp_policy(settings.SECURE_CSP) if static_build else "",
    }
