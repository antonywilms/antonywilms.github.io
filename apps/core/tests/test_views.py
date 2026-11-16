from pathlib import Path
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


MIXED_FACTS = """
schema_version: 1
profile:
  name: Test Person
  headline: Test headline.
  location: Testville
  timezone: UTC
  availability: Evenings.
  status: approved
facts:
  - id: approved-fact
    section: career
    claim: Approved claim text.
    evidence: {type: self, ref: "test"}
    public: true
    status: approved
  - id: draft-fact
    section: career
    claim: Draft claim text.
    evidence: {type: self, ref: "test"}
    public: true
    status: draft
  - id: hidden-fact
    section: career
    claim: Hidden claim text.
    evidence: {type: self, ref: "test"}
    public: false
    status: approved
"""


def use_mixed_facts(settings: Any, tmp_path: Path) -> None:
    facts_file = tmp_path / "facts.yaml"
    facts_file.write_text(MIXED_FACTS, encoding="utf-8")
    settings.FACTS_FILE = facts_file


def test_production_mode_hides_draft_facts(client: Client, settings: Any, tmp_path: Path) -> None:
    use_mixed_facts(settings, tmp_path)
    settings.FACTS_SHOW_DRAFTS = False
    content = client.get(reverse("home")).content.decode()
    assert "Local preview" not in content
    assert "Approved claim text." in content
    assert "Draft claim text." not in content
    assert "draft-badge" not in content


def test_production_mode_hides_projects_awaiting_approval(client: Client, settings: Any) -> None:
    # nutriapp stays draft until the business partner agrees (content/facts.yaml).
    settings.FACTS_SHOW_DRAFTS = False
    content = client.get(reverse("home")).content.decode()
    assert "nutriapp" not in content


def test_preview_mode_shows_drafts_with_a_badge(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    content = client.get(reverse("home")).content.decode()
    assert "Local preview" in content
    assert "draft-badge" in content
    assert "nutriapp" in content


@pytest.mark.parametrize("show_drafts", [False, True])
def test_hidden_facts_never_render(
    client: Client, settings: Any, tmp_path: Path, show_drafts: bool
) -> None:
    use_mixed_facts(settings, tmp_path)
    settings.FACTS_SHOW_DRAFTS = show_drafts
    content = client.get(reverse("home")).content.decode()
    assert "Approved claim text." in content
    assert "Hidden claim text." not in content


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
