from typing import Any
from unittest import mock

import pytest
from django.db import OperationalError
from django.test import Client
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_home_renders(client: Client) -> None:
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert b'<html lang="en">' in response.content


def test_home_accepts_only_safe_methods(client: Client) -> None:
    assert client.head(reverse("home")).status_code == 200
    assert client.post(reverse("home")).status_code == 405


def test_healthz_answers_head_requests_from_uptime_monitors(client: Client) -> None:
    assert client.head(reverse("healthz")).status_code == 200


def test_production_mode_hides_draft_facts(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = False
    content = client.get(reverse("home")).content.decode()
    assert "Local preview" not in content
    # Every fact in facts.yaml starts as a draft, so none may leak.
    assert "Electrolux" not in content
    assert "nutriapp" not in content


def test_preview_mode_shows_drafts_with_a_badge(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    content = client.get(reverse("home")).content.decode()
    assert "Local preview" in content
    assert "draft-badge" in content
    assert "nutriapp" in content


def test_internal_work_never_renders(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    content = client.get(reverse("home")).content.decode()
    assert "first hidden entry" not in content
    assert "second hidden entry" not in content


def test_security_headers_are_sent(client: Client) -> None:
    response = client.get(reverse("home"))
    csp = response.headers["Content-Security-Policy"]
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp
    # No inline script is allowed: scripts come from our own origin (or a nonce).
    assert "script-src 'self'" in csp
    assert "unsafe-inline" not in csp
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_healthz_reports_ok(client: Client) -> None:
    response = client.get(reverse("healthz"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_healthz_reports_database_failure(client: Client) -> None:
    with mock.patch("apps.core.views.connection.cursor", side_effect=OperationalError):
        response = client.get(reverse("healthz"))
    assert response.status_code == 503
    assert response.json() == {"status": "error"}
