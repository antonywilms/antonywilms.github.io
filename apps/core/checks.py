"""System checks: the site refuses to start with an invalid facts file."""

from typing import Any

from django.core.checks import CheckMessage, Error, register

from .facts import FactsError, load_factbook


@register()
def facts_file_is_valid(app_configs: Any, **kwargs: Any) -> list[CheckMessage]:
    try:
        load_factbook()
    except FileNotFoundError as exc:
        return [Error(f"Facts file not found: {exc.filename}", id="core.E001")]
    except FactsError as exc:
        return [Error(f"Invalid facts file: {exc}", id="core.E002")]
    return []
