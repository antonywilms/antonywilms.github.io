"""A URLconf for the tests of ``build_static``: two patterns share the published name ``home``."""

from django.urls import path

from apps.core import views

urlpatterns = [
    path("", views.home, name="home"),
    path("welcome/", views.home, name="home"),
]
