"""Settings for ``manage.py build_static`` (ADR-0008).

The command renders the whole site with production-like behaviour and writes it to ``build/``:
approved facts only, hashed static files, no real database. Run it as::

    DJANGO_SETTINGS_MODULE=config.settings.static uv run python manage.py build_static

The command refuses any other settings module (checked by name), so a build can never publish
draft facts by accident. Nothing here reads the environment: the facts file is the canonical
``content/facts.yaml`` and the output is ``BASE_DIR / "build"``. Builds with synthetic facts
exist only in the tests, which call ``build_site`` directly.
"""

import secrets
from datetime import UTC, datetime

from .base import *  # noqa: F403
from .base import BASE_DIR, MIDDLEWARE, STATIC_BUILD_DIR

STATIC_BUILD = True
RESUME_PDF = True
# The footer's "Last deploy" date: the day of this build, in UTC, never typed.
DEPLOY_DATE = datetime.now(UTC).date()

DEBUG = False
# The generated site uses no signing, so the key lives for one build only.
SECRET_KEY = secrets.token_urlsafe(64)
# The build renders pages with Django's test client, whose host is "testserver".
ALLOWED_HOSTS = ["testserver"]

# Approved facts only, whatever the environment says (ADR-0002).
FACTS_SHOW_DRAFTS = False
FACTS_FILE = BASE_DIR / "content" / "facts.yaml"

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}

STATIC_URL = "/static/"
# Collected straight into the published tree; the regular STATIC_ROOT is never touched.
STATIC_ROOT = STATIC_BUILD_DIR / "static"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
}

MIDDLEWARE = [m for m in MIDDLEWARE if not m.startswith("whitenoise.")]
