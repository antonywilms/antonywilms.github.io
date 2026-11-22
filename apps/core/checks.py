"""System checks: the site refuses to start with invalid facts or copy."""

from typing import Any

from django.core.checks import CheckMessage, Error, register

from .availability import AvailabilityError
from .facts import FactsError, load_factbook
from .page_copy import CopyError, load_copy
from .services import build_day, page_values


@register()
def facts_file_is_valid(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    try:
        load_factbook()
    except FileNotFoundError as exc:
        return [Error(f"Facts file not found: {exc.filename}", id="core.E001")]
    except FactsError as exc:
        return [Error(f"Invalid facts file: {exc}", id="core.E002")]
    return []


@register()
def copy_is_valid(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    """The copy must cite existing facts, and the facts it reads must keep their shape."""
    try:
        book = load_factbook()
    except FileNotFoundError, FactsError:
        return []  # reported by facts_file_is_valid
    try:
        load_copy(book=book)
    except FileNotFoundError as exc:
        return [Error(f"Copy file not found: {exc.filename}", id="core.E003")]
    except CopyError as exc:
        return [Error(f"Invalid copy: {exc}", id="core.E003")]
    try:
        page_values(book, build_day())
    except AvailabilityError as exc:
        return [Error(str(exc), id="core.E004")]
    return []
