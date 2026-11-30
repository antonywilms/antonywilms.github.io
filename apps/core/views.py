import logging

from django.conf import settings
from django.db import connection
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from . import services
from .facts import load_factbook
from .page_copy import load_copy

logger = logging.getLogger(__name__)


@require_safe
def home(request: HttpRequest) -> HttpResponse:
    book = load_factbook()
    context = services.home_context(
        book, load_copy(book=book), show_drafts=settings.FACTS_SHOW_DRAFTS
    )
    return render(request, "core/home.html", context)


@require_safe
def resume(request: HttpRequest) -> HttpResponse:
    book = load_factbook()
    context = services.resume_context(
        book, load_copy(book=book), show_drafts=settings.FACTS_SHOW_DRAFTS
    )
    return render(request, "core/resume.html", context)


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
