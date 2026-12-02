from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy

from . import services


@require_safe
def quizlive(request: HttpRequest) -> HttpResponse:
    """The QuizLive case study (docs/copy/work-quizlive.md). Without a visible QuizLive project
    there is no page: a 404 here, and a failed build rather than an empty page (item 7c)."""
    book = load_factbook()
    context = services.quizlive_context(
        book, load_copy(book=book), show_drafts=settings.FACTS_SHOW_DRAFTS
    )
    if context is None:
        raise Http404("QuizLive may not be shown")
    return render(request, "work/quizlive.html", context)


@require_safe
def nutriapp(request: HttpRequest) -> HttpResponse:
    """The nutriapp case study (docs/copy/work-nutriapp.md, item 7d). While it may not exist
    (services.case_study_ready) there is no page: a 404 here, and the build leaves it out."""
    book = load_factbook()
    context = services.nutriapp_context(
        book, load_copy(book=book), show_drafts=settings.FACTS_SHOW_DRAFTS
    )
    if context is None:
        raise Http404("nutriapp may not be shown")
    return render(request, "work/nutriapp.html", context)
