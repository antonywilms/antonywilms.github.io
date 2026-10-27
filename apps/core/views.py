import logging

from django.conf import settings
from django.db import connection
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from .facts import load_factbook

logger = logging.getLogger(__name__)


@require_safe
def home(request: HttpRequest) -> HttpResponse:
    book = load_factbook()
    show_drafts = settings.FACTS_SHOW_DRAFTS
    context = {
        "projects": book.visible_projects(show_drafts=show_drafts),
        "career": book.section("career", show_drafts=show_drafts),
        "education": book.section("education", show_drafts=show_drafts),
    }
    return render(request, "core/home.html", context)


@require_safe
def healthz(request: HttpRequest) -> JsonResponse:
    """Liveness + database check for the uptime monitor and the deploy pipeline."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        logger.exception("Health check failed: database unreachable")
        return JsonResponse({"status": "error"}, status=503)
    return JsonResponse({"status": "ok"})
