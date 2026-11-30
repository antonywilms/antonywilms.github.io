"""Root URL configuration."""

from django.conf import settings
from django.contrib import admin
from django.urls import path

from apps.core import views as core_views

urlpatterns = [
    path("", core_views.home, name="home"),
    path("resume/", core_views.resume, name="resume"),
    path("healthz", core_views.healthz, name="healthz"),
    path(settings.ADMIN_URL, admin.site.urls),
]
if settings.RESUME_PDF:
    urlpatterns.append(path("resume.pdf", core_views.resume_pdf, name="resume_pdf"))
