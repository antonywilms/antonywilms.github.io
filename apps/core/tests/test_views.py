import dataclasses
import datetime as dt
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from unittest import mock

import pytest
from django.db import OperationalError
from django.test import Client
from django.urls import reverse

from apps.core.tests.content import DRAFT_PROFILE_FACTS, FACTS, use_content

pytestmark = pytest.mark.django_db
RSQUO, NBSP = chr(0x2019), chr(0x00A0)


def home(client: Client) -> str:
    response = client.get(reverse("home"))
    assert response.status_code == 200
    return response.content.decode()


def text_of(html: str) -> str:
    """The page's visible words, tags removed and whitespace collapsed."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def test_home_renders(client: Client) -> None:
    assert '<html lang="en">' in home(client)


def test_home_accepts_only_safe_methods(client: Client) -> None:
    assert client.head(reverse("home")).status_code == 200
    assert client.post(reverse("home")).status_code == 405


def test_healthz_answers_head_requests_from_uptime_monitors(client: Client) -> None:
    assert client.head(reverse("healthz")).status_code == 200


# --- the real Home (content/facts.yaml and content/copy/) ---------------------------------


def test_home_renders_every_section_in_order(client: Client) -> None:
    page = home(client)
    ids = ["main", "hero-name", "panel-heading", "work", "how-i-work", "background"]
    positions = [page.index(f'id="{name}"') for name in [*ids, "work-with-me"]]
    assert positions == sorted(positions)
    for words in (
        "Watch a simulated game below.",
        "Simulated replay · synthetic players",
        "Read the case study",
        "CS50 final projects",
        "How this site is built",
        "Tell me about the project, the stack, and the hours you need.",
    ):
        assert words in text_of(page)


def test_home_availability_line_has_no_clock_window(client: Client) -> None:
    raw = home(client)
    page = text_of(raw)
    assert "Remote contract work" in page
    assert f"up to 25{NBSP}h a week" in raw  # the number and its unit never split
    assert 'Curitiba, Brazil (<span class="nobr">UTC-3</span>)' in raw
    # The clock hours live on Contact (plan decision D11); no US conversion anywhere.
    for absent in ("18:00", "07:00", " ET ", " PT ", "part-time", "Part-time"):
        assert absent not in page


def test_the_weekly_hours_come_from_the_fact(client: Client, settings: Any, tmp_path: Path) -> None:
    # The synthetic facts say "up to 15 hours a week"; no copy file types the number.
    use_content(settings, tmp_path)
    raw = home(client)
    assert f"up to 15{NBSP}h a week" in raw
    assert '<p class="hero-location">Testville (<span class="nobr">UTC-3</span>)</p>' in raw


def test_undecided_links_are_not_anchors(client: Client) -> None:
    page = home(client)
    assert 'href="#"' not in page
    for words in ("Email me", "Book a call", "GitHub", "About", "Read how it works"):
        # Plain text, not a disabled link: a screen reader hears the words and "not available
        # yet", never a list of dead links (accessibility review, round 1).
        unset = re.compile(
            r'<span class="[^"]*is-unset">'
            + re.escape(words)
            + r'<span class="sr-only"> \(not available yet\)</span></span>'
        )
        assert unset.search(page), words
        assert f">{words}</a>" not in page
    assert '<a href="https://www.linkedin.com/in/antony-wilms/" class="link link-tap">' in page
    assert '<a href="/#work" class="link link-tap">Work</a>' in page
    assert '<a href="/#work-with-me" class="link link-tap">Contact</a>' in page


def test_the_skip_link_target_takes_focus(client: Client) -> None:
    assert '<main id="main" class="page" tabindex="-1">' in home(client)
    # Review round 2, F-8: the target keeps the global focus ring.
    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")
    assert ".page:focus" not in css


def test_the_panel_waits_for_its_heading(client: Client, settings: Any) -> None:
    """Review round 1, F-4: no panel labelled by a heading that is not on the page."""
    from apps.core import services
    from apps.core.facts import load_factbook
    from apps.core.page_copy import load_copy

    real = load_factbook()
    book = dataclasses.replace(
        real,
        facts=tuple(
            dataclasses.replace(f, status="draft") if f.id == "quizlive-what" else f
            for f in real.facts
        ),
    )
    context = services.home_context(book, load_copy(book=book), show_drafts=False)
    assert "panel_heading" not in context["c"]
    assert context["replay"] is None


def test_a_draft_facts_evidence_is_not_a_destination(settings: Any) -> None:
    """Review round 1, F-1: the preview never links a fact's unapproved evidence."""
    import yaml

    from apps.core import services
    from apps.core.facts import parse_factbook

    book = parse_factbook(
        yaml.safe_load(
            FACTS.replace(
                "status: approved\n  - id: draft-fact", "status: draft\n  - id: draft-fact"
            )
        )
    )
    with mock.patch.dict(services.DESTINATIONS, {"linkedin": "fact:approved-fact"}):
        assert services.resolve_destination("linkedin", book, show_drafts=True).href is None
        assert services.resolve_destination("linkedin", book, show_drafts=False).href is None


def test_certificate_names_link_to_their_evidence(client: Client) -> None:
    page = home(client)
    assert re.search(
        r'<a href="https://cs50\.harvard\.edu/certificates/[^"]+" class="link">CS50x</a>', page
    )
    # "QuizLive rebuilt" waits for the case study page: plain text, not a link.
    assert "QuizLive rebuilt (2026)" in text_of(page)
    assert ">QuizLive rebuilt</a>" not in page


class _Replay(HTMLParser):
    """Collects the replay's rows, log entries, options and controls from the HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, dict[str, str]]] = []
        self.rows: list[str] = []
        self.log: list[str] = []
        self.key_entries: list[str] = []
        self.buttons = 0
        self.correct: list[str] = []
        self.mine: list[str] = []
        self._option: dict[str, str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {k: v or "" for k, v in attrs}
        self.stack.append((tag, values))
        if tag == "button":
            self.buttons += 1
        if tag == "li" and "ql-option" in values.get("class", ""):
            self._option = values

    def handle_endtag(self, tag: str) -> None:
        if self.stack:
            self.stack.pop()

    def handle_data(self, data: str) -> None:
        if not self.stack or not data.strip():
            return
        tag, values = self.stack[-1]
        if values.get("data-ql") == "name":
            self.rows.append(data.strip())
        if values.get("data-ql") == "option-text" and self._option is not None:
            classes = self._option.get("class", "")
            if "is-correct" in classes:
                self.correct.append(data.strip())
            if "is-mine" in classes:
                self.mine.append(data.strip())
        parent = self.stack[-2][1] if len(self.stack) > 1 else {}
        if (
            tag == "span"
            and "log-entry" in parent.get("class", "")
            and "log-seq" not in values.get("class", "")
        ):
            self.log.append(data.strip())
            if "log-entry-key" in parent.get("class", ""):
                self.key_entries.append(data.strip())


def test_replay_renders_its_final_state_without_script(client: Client) -> None:
    page = home(client)
    replay = _Replay()
    replay.feed(page)
    assert replay.rows == ["Priya", "Tomas", "Ines", "Kofi", "Lena"]
    assert len(replay.log) == 29
    assert replay.log[0] == "Question 1 sent to 5 players — 4 options, no correct answer"
    assert replay.log[-1] == "Leaderboard sent"
    assert replay.key_entries == ["Reveal sent — correct answer: PostgreSQL"]
    # Host and phone both reveal PostgreSQL; Kofi's own choice is marked on the phone.
    assert replay.correct == ["PostgreSQL", "PostgreSQL"]
    assert replay.mine == ["GitHub"]
    words = text_of(page)
    for expected in (
        "Leaderboard after question 3",
        "Time is up · 5 of 5 answered",
        "2,600",
        f"Player · Kofi{RSQUO}s phone",
        f"It never sends the correct answer to a player{RSQUO}s browser before the reveal.",
        "Final leaderboard: Priya first, Tomas second, Ines third.",
    ):
        assert expected in words, expected
    # Controls arrive with the replay script (V.7 part 1b); none is inert before that.
    assert replay.buttons == 0
    assert "<script" not in page
    # The scrolling log is a labelled region a keyboard can reach.
    assert 'class="ql-log-scroll" tabindex="0" role="region" aria-labelledby="log-heading"' in page


def test_production_mode_hides_projects_awaiting_approval(client: Client, settings: Any) -> None:
    # nutriapp stays draft until the business partner agrees (content/facts.yaml).
    settings.FACTS_SHOW_DRAFTS = False
    assert "nutriapp" not in home(client)


def test_preview_mode_shows_drafts_with_a_badge(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    page = home(client)
    assert "Local preview" in page
    assert re.search(r'nutriapp</h3>|>nutriapp <span class="draft-badge">', page)
    assert '<span class="draft-badge">draft</span>' in page


# --- visibility, with synthetic facts and copy ----------------------------------------------


def test_production_mode_hides_draft_facts(client: Client, settings: Any, tmp_path: Path) -> None:
    use_content(settings, tmp_path)
    settings.FACTS_SHOW_DRAFTS = False
    page = home(client)
    assert "Local preview" not in page
    assert "Approved</a> claim text." in page
    assert "Draft claim text." not in page
    assert "Mixed approved and draft text." not in page
    assert "draft-badge" not in page


def test_preview_marks_a_sentence_with_any_draft_fact(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    use_content(settings, tmp_path)
    settings.FACTS_SHOW_DRAFTS = True
    page = home(client)
    assert 'Draft claim text. <span class="draft-badge">draft</span>' in page
    assert 'Mixed approved and draft text. <span class="draft-badge">draft</span>' in page
    assert 'claim text. <span class="draft-badge">' not in page.split("Approved</a>")[1][:30]


@pytest.mark.parametrize("show_drafts", [False, True])
def test_hidden_facts_never_render(
    client: Client, settings: Any, tmp_path: Path, show_drafts: bool
) -> None:
    use_content(settings, tmp_path)
    settings.FACTS_SHOW_DRAFTS = show_drafts
    page = home(client)
    assert "Approved</a> claim text." in page
    assert "Hidden claim text." not in page


def test_a_draft_profile_is_not_shown_in_production(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    use_content(settings, tmp_path, facts=DRAFT_PROFILE_FACTS)
    settings.FACTS_SHOW_DRAFTS = False
    page = home(client)
    assert "Test Person" not in page
    assert "Testville" not in page
    assert '<h1 class="hero-name" id="hero-name">Portfolio</h1>' in page


def test_the_footer_shows_the_build_date_only_in_a_build(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    use_content(settings, tmp_path, facts=FACTS)
    settings.DEPLOY_DATE = None
    assert "Last deploy" not in home(client)
    settings.DEPLOY_DATE = dt.date(2027, 1, 2)
    page = home(client)
    assert '<dt class="title-block-label">Last deploy</dt>' in page
    assert '<time datetime="2027-01-02">2027-01-02</time>' in page
    assert "© 2027 Test Person" in page


def test_source_code_link_waits_for_a_public_repository(client: Client, settings: Any) -> None:
    assert "Source code" not in home(client)
    settings.SITE_LINKS = {**settings.SITE_LINKS, "repo": "https://example.com/repo"}
    assert '<a href="https://example.com/repo" class="link link-tap">Source code</a>' in home(
        client
    )


def test_a_decided_email_becomes_a_mailto_link(client: Client, settings: Any) -> None:
    settings.SITE_LINKS = {**settings.SITE_LINKS, "email": "someone@example.com"}
    page = home(client)
    assert '<a href="mailto:someone@example.com" class="btn btn-primary">Email me</a>' in page


# --- headers and health -------------------------------------------------------------------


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


def test_home_has_no_inline_style(client: Client) -> None:
    assert "style=" not in home(client)


def test_healthz_reports_ok(client: Client) -> None:
    response = client.get(reverse("healthz"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_healthz_reports_database_failure(client: Client) -> None:
    with mock.patch("apps.core.views.connection.cursor", side_effect=OperationalError):
        response = client.get(reverse("healthz"))
    assert response.status_code == 503
    assert response.json() == {"status": "error"}
