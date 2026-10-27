from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Cross-cutting pieces: the facts source of truth, health check and site-wide context."""

    name = "apps.core"
    label = "core"
    verbose_name = "Core"

    def ready(self) -> None:
        from . import checks  # noqa: F401  (registers the system checks)
