"""``manage.py build_static``: render the whole site into ``build/`` (ADR-0008)."""

from pathlib import Path
from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.core.static_build import PUBLISH_SETTINGS_MODULE, BuildError, build_site


class Command(BaseCommand):
    help = (
        "Render every published page and the hashed static files into build/. Run with "
        f"DJANGO_SETTINGS_MODULE={PUBLISH_SETTINGS_MODULE}."
    )

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--allow-provisional",
            action="store_true",
            help=(
                "Build even with files marked provisional (static/img/logos/README.md). For the "
                "quality gate only: a tree built this way must not be published."
            ),
        )

    def handle(self, *args: Any, **options: Any) -> None:
        # One way in: the publishing settings, which read nothing from the environment. Builds
        # with synthetic facts or another output directory exist only in tests of build_site.
        module = settings.SETTINGS_MODULE
        if module != PUBLISH_SETTINGS_MODULE:
            raise CommandError(
                f"build_static only runs with the static settings, not {module!r}: "
                f"DJANGO_SETTINGS_MODULE={PUBLISH_SETTINGS_MODULE} "
                "uv run python manage.py build_static"
            )
        try:
            report = build_site(
                Path(settings.STATIC_BUILD_DIR),
                allowed_dir=settings.BASE_DIR / "build",
                allow_provisional=options["allow_provisional"],
            )
        except BuildError as exc:
            raise CommandError(str(exc)) from exc
        for page in report.pages:
            self.stdout.write(f"{page.url}: {page.weight / 1024:.1f} KB compressed")
        for document in report.documents:
            self.stdout.write(
                f"{document.url}: {document.size / 1024:.1f} KB, {document.page_count} pages"
            )
        self.stdout.write(
            self.style.SUCCESS(f"Built {len(report.pages)} pages, {report.file_count} files.")
        )
        if report.left_out:
            self.stdout.write(
                "Left out until its case study may be shown: " + ", ".join(report.left_out)
            )
        if report.provisional:
            self.stdout.write(
                self.style.WARNING(
                    "NOT PUBLISHABLE: built with provisional files: "
                    + ", ".join(report.provisional)
                )
            )
