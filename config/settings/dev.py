"""Local development settings."""

from .base import *  # noqa: F403
from .base import MIDDLEWARE, env

DEBUG = True
RESUME_PDF = True
SECRET_KEY = env("DJANGO_SECRET_KEY", default="dev-only-insecure-key-never-used-in-production")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

# Drafts are visible locally (with a "draft" badge) so content can be reviewed.
FACTS_SHOW_DRAFTS = True

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# Static files are served by runserver/the test client; WhiteNoise is for production.
MIDDLEWARE = [m for m in MIDDLEWARE if not m.startswith("whitenoise.")]
