"""Site-wide template context."""

from typing import Any

from django.conf import settings
from django.http import HttpRequest

from .facts import load_factbook


def site(request: HttpRequest) -> dict[str, Any]:
    """Expose the profile (from facts.yaml) and the draft flag to every template."""
    book = load_factbook()
    show_drafts = settings.FACTS_SHOW_DRAFTS
    profile = book.profile if (show_drafts or not book.profile.is_draft) else None
    return {"profile": profile, "show_drafts": show_drafts}
