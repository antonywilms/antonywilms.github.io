import logging

from django.conf import settings
from django.db import connection
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.cache import patch_cache_control
from django.views.decorators.http import require_safe

from . import pdf, services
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
def resume_pdf(request: HttpRequest) -> HttpResponse:
    """The résumé page rendered as a PDF (item 7b2); only the build and the preview route here."""
    book = load_factbook()
    context = services.resume_context(
        book, load_copy(book=book), show_drafts=settings.FACTS_SHOW_DRAFTS
    )
    context["is_pdf"] = True
    context["generated_on"] = settings.DEPLOY_DATE or timezone.localdate()
    html = render_to_string("core/resume.html", context, request=request)
    response = HttpResponse(
        pdf.render_pdf(html, base_url=settings.SITE_ORIGIN + request.path),
        content_type="application/pdf",
    )
    # The preview may show drafts: never kept by a cache.
    patch_cache_control(response, private=True, no_store=True)
    return response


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
