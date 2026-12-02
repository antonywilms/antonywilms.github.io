"""Root URL configuration."""

from django.conf import settings
from django.contrib import admin
from django.urls import path

from apps.core import views as core_views
from apps.work import views as work_views

urlpatterns = [
    path("", core_views.home, name="home"),
    path("resume/", core_views.resume, name="resume"),
    path("work/quizlive/", work_views.quizlive, name="work_quizlive"),
    path("work/nutriapp/", work_views.nutriapp, name="work_nutriapp"),
    path("healthz", core_views.healthz, name="healthz"),
    path(settings.ADMIN_URL, admin.site.urls),
]
if settings.RESUME_PDF:
    urlpatterns.append(path("resume.pdf", core_views.resume_pdf, name="resume_pdf"))
