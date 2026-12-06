"""Settings shared by every environment.

Environment-specific values live in ``dev.py``, ``test.py`` and ``prod.py``.
Anything secret or deployment-specific is read from the environment (see
``.env.example``); nothing secret is ever committed.
"""

from datetime import date
from pathlib import Path

import environ
from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env", overwrite=False)

SECRET_KEY = env("DJANGO_SECRET_KEY", default="")
DEBUG = False
ALLOWED_HOSTS: list[str] = env.list("ALLOWED_HOSTS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.core",
    "apps.work",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.csp",
                "apps.core.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {"default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# The admin lives on a non-guessable path set per environment.
ADMIN_URL = env("ADMIN_URL", default="admin/")

# Content Security Policy (Django's built-in middleware, ADR-0001).
# No third-party script, style or font origins: everything is self-hosted.
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "font-src": [CSP.SELF],
    "connect-src": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
    "base-uri": [CSP.SELF],
    "form-action": [CSP.SELF],
    "object-src": [CSP.NONE],
}

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

# Single source of truth for every claim the site makes (ADR-0002).
FACTS_FILE = BASE_DIR / "content" / "facts.yaml"
# Only approved facts are rendered unless this is on (dev only).
FACTS_SHOW_DRAFTS = False
# The sentences the pages say, each citing the facts it relies on (ADR-0009).
COPY_DIR = BASE_DIR / "content" / "copy"

# Destinations that are not facts. None means undecided: the page draws a dashed placeholder
# instead of a link (never "#"). GitHub and the source code are set once the
# repositories are public.
SITE_LINKS: dict[str, str | None] = {
    # The address Antony created for the portfolio (2026-12-02).
    "email": "antonywilms.dev@gmail.com",
    "booking": None,
    "github": "https://github.com/antonywilms",
    # This site's repository, public since 2026-12-06 (the launch gate).
    "repo": "https://github.com/antonywilms/antonywilms.github.io",
    # QuizLive's repository, set once it is public.
    "quizlive_repo": "https://github.com/antonywilms/quizlive",
}

# The day of the static build (``config.settings.static``); None under runserver, where the
# footer's "Last deploy" line is left out.
DEPLOY_DATE: date | None = None

# Static build (ADR-0008): only ``config.settings.static`` turns it on.
STATIC_BUILD = False
STATIC_BUILD_DIR = BASE_DIR / "build"
# Where the static site is published (ADR-0008); links to it are internal links.
SITE_ORIGIN = "https://antonywilms.github.io"
# The résumé PDF route (/resume.pdf) renders with WeasyPrint, a development
# dependency: it exists in the static build, the local preview and the tests, never in
# production, where it would advertise a download that a server without WeasyPrint cannot make.
RESUME_PDF = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", default="INFO")},
    # WeasyPrint and fontTools (the résumé PDF) log every step at INFO, and WeasyPrint warns
    # about each modern CSS feature it ignores; the PDF is checked on its own (check_pdf).
    "loggers": {"weasyprint": {"level": "ERROR"}, "fontTools": {"level": "WARNING"}},
}
