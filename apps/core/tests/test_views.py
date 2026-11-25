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
    ids = ["main", "hero-heading", "panel-heading", "work", "how-i-work", "experience", "skills"]
    positions = [page.index(f'id="{name}"') for name in [*ids, "contact"]]
    assert positions == sorted(positions)
    for words in (
        "See the work",
        "Simulated replay · synthetic players",
        "Read the case study",
        "CS50 final projects",
        "How this site is built",
        "What I build with.",
        "Tell me what you are building.",
    ):
        assert words in text_of(page)


def test_home_availability_line_has_no_clock_window(client: Client) -> None:
    raw = home(client)
    page = text_of(raw)
    assert "Available for contract work" in page
    assert "up to 25 h/week" in raw.replace(NBSP, " ")  # weekly hours and offset only (D11)
    assert '<span class="nobr">UTC-3</span>' in raw
    assert "Curitiba, Brazil" in page
    # The clock hours live on Contact only (plan decision D11); no US conversion anywhere.
    before_contact = text_of(raw[: raw.index('id="contact"')])
    for absent in ("18:00", "07:00"):
        assert absent not in before_contact
    for absent in (" ET ", " PT ", "part-time", "Part-time"):
        assert absent not in page


def test_the_weekly_hours_come_from_the_fact(client: Client, settings: Any, tmp_path: Path) -> None:
    # The synthetic facts say "up to 15 hours a week"; no copy file types the number.
    use_content(settings, tmp_path)
    raw = home(client)
    assert f"up to 15{NBSP}h a week" in raw
    assert "Developer · Testville" in text_of(raw)


def test_undecided_links_are_not_anchors(client: Client) -> None:
    page = home(client)
    assert 'href="#"' not in page
    for words in ("Email me", "Résumé PDF", "Read how it works"):
        # Plain text, not a disabled link: a screen reader hears the words and "not available
        # yet", never a list of dead links (accessibility review, round 1).
        unset = re.compile(
            r'<span class="[^"]*is-unset">'
            + re.escape(words)
            + r'<span class="sr-only"> \(not available yet\)</span></span>'
        )
        assert unset.search(page), words
        assert f">{words}</a>" not in page
    assert '<a href="/#work" class="site-nav-link">Work</a>' in page
    assert '<a href="/#work" class="btn btn-outline-on-navy">See the work</a>' in page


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
    # The certificates sit in the Experience software card (V.7 item 4). "QuizLive" there waits
    # for the case study page: plain text, not a link.
    card = page[page.index('class="card exp-card exp-card-wide"') :]
    certificate = r'<a href="https://cs50\.harvard\.edu/certificates/[^"]+" class="link">'
    for name in ("CS50x", "CS50P", "CS50W"):
        assert re.search(certificate + name + "</a>", card), name
    assert ">QuizLive</a>" not in card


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
    assert '<h1 class="hero-heading" id="hero-heading">Portfolio</h1>' in page


def test_the_footer_shows_the_build_date_only_in_a_build(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    use_content(settings, tmp_path, facts=FACTS)
    settings.DEPLOY_DATE = None
    assert "Last deploy" not in home(client)
    settings.DEPLOY_DATE = dt.date(2027, 1, 2)
    settings.STATIC_BUILD = False
    assert "Last deploy" not in home(client)  # review round 2, AC-5: a date alone is not a build
    settings.STATIC_BUILD = True
    page = home(client)
    assert "Last deploy" in page
    assert '<time datetime="2027-01-02">2027-01-02</time>' in page
    assert "© 2027 Test Person" in page


def test_source_code_link_waits_for_a_public_repository(client: Client, settings: Any) -> None:
    assert "Source on GitHub" not in home(client)
    settings.SITE_LINKS = {**settings.SITE_LINKS, "repo": "https://example.com/repo"}
    assert '<a href="https://example.com/repo" class="link link-tap">Source on GitHub</a>' in home(
        client
    )


def test_a_decided_email_becomes_a_mailto_link(client: Client, settings: Any) -> None:
    settings.SITE_LINKS = {**settings.SITE_LINKS, "email": "someone@example.com"}
    page = home(client)
    assert '<a href="mailto:someone@example.com" class="btn btn-amber">Email me</a>' in page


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


# --- direction C header and hero (V.7 item 3) ----------------------------------------------


def test_header_links_only_to_sections_on_the_page(client: Client) -> None:
    """An anchor appears only once its section is built; every one has its target."""
    from apps.core import services

    page = home(client)
    header = page[page.index('<header class="site-header') : page.index("</header>")]
    anchors = re.findall(r'href="/#([^"]+)" class="site-nav-link"', header)
    assert anchors == [name for name, _ in services.HEADER_NAV if name in services.HOME_SECTIONS]
    for name in services.HOME_SECTIONS:
        assert f'id="{name}"' in page
    assert "#experience" in header  # item 4
    assert "#skills" in header  # item 5
    for gone in ("About", "Résumé", "Contact"):  # ADR-0010 page map
        assert f">{gone}<" not in header


def test_hero_renders_the_direction_c_copy(client: Client) -> None:
    raw = home(client)
    page = text_of(raw).replace(RSQUO, "'").replace(NBSP, " ")
    for words in (
        "Full-stack developer · Python · JavaScript · Curitiba, Brazil",
        "I've engineered products since 2011. Now I build them as software.",
        "Product development at Volvo Group and Electrolux Group, and now full-stack web apps",
        "Global &amp; Regional Domain Manager at Electrolux Group",
        "3 Harvard CS50 certificates",
        "Pause animation",
    ):
        assert words in page, words
    assert 'alt="Portrait of Antony Wilms"' in raw
    assert '<span class="hero-heading-accent">Now I build them as software.</span>' in raw
    assert "<title>Antony Wilms · Full-stack Python/Django developer</title>" in raw


def test_the_hero_cites_no_draft_fact() -> None:
    """The published hero must not lose a sentence: every fact it cites is approved."""
    from apps.core.facts import load_factbook
    from apps.core.page_copy import load_copy

    book = load_factbook()
    copy = load_copy(book=book)
    status = {f.id: f.status for f in book.facts}
    keys = list(copy.group("home"))
    hero = keys[: keys.index("state_label")]  # section 1 ends where the proof panel starts
    for key in hero:
        for ref in copy.group("home")[key].facts:
            assert status.get(ref, "approved") == "approved", f"{key} cites draft {ref}"


def test_pause_toggle_needs_no_script(client: Client) -> None:
    """The pause control is a native checkbox; CSS (:has) pauses the loops (ADR-0010)."""
    page = home(client)
    toggle = '<label class="motion-toggle"><input type="checkbox" class="motion-toggle-input">'
    # Drawn as a toggle button; its words, the accessible name, never change.
    assert "<span>Pause animation</span></label>" in page
    assert toggle in page
    assert "<script" not in page
    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")
    # The one rule that pauses: its selectors must reach all three loops (& is the .site body).
    rule = css[: css.index("    animation-play-state: paused;")]
    selectors = rule[rule.rindex("}") + 1 : rule.rindex("{")]
    for loop in (
        ":is(.band, .hero-dot)::before",
        ":is(.band, .hero-dot)::after",
        ".sheet *",
    ):
        assert f"&:has(.motion-toggle-input:checked) {loop}" in selectors, loop


def test_the_drawing_sheet_is_hidden_from_assistive_tech(client: Client) -> None:
    page = home(client)
    sheet = page[page.index('<div class="sheet"') :]
    assert sheet.startswith('<div class="sheet" aria-hidden="true">')
    assert 'class="sheet-avatar" src=' in sheet
    assert 'alt="" decoding="async">' in sheet


def test_no_loop_runs_without_its_pause_control(client: Client) -> None:
    """WCAG 2.2.2: the grid and the dot are animated only under :has(.motion-toggle)."""
    root = Path(__file__).resolve().parents[3] / "assets" / "css"
    css = (root / "input.css").read_text("utf-8") + (root / "layout.css").read_text("utf-8")
    for name in ("band-pan", "hero-ping"):
        uses = [line.strip() for line in css.splitlines() if f"animation: {name}" in line]
        assert len(uses) == 1, name
        before = css[: css.index(uses[0])]
        selector = re.sub(r"/\*.*?\*/", "", before[before.rindex("}") + 1 :], flags=re.S)
        assert selector.strip().rsplit("{", 2)[-2].strip().startswith("&:has(.motion-toggle)")
    page = client.get("/does-not-exist/").content.decode()
    assert "motion-toggle" not in page  # the 404 has no loop to pause


def test_reduced_motion_never_declares_the_grid_or_the_dot() -> None:
    """Review round 2: `&:has(...)` outranked the reduced-motion `animation-name: none`."""
    from apps.core.tests.test_tokens import css_block

    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")
    welcome = css_block(css, "@media (prefers-reduced-motion: no-preference)")
    for name in ("band-pan", "hero-ping"):
        assert f"animation: {name}" in welcome, name
    # The phase pills name their keyframes with (0,2,0) selectors; the override must match them.
    reduce = css_block(css, "  @media (prefers-reduced-motion: reduce)")
    assert ".sheet .sheet-phase" in reduce.split("animation-name: none")[0]


def test_the_sheet_waits_for_its_pause_control() -> None:
    from apps.core import services

    words = {key: "word" for key in services.SHEET_KEYS}
    shared = {"email_me": "Email me"}
    assert services.sheet_context(words, shared) is not None  # type: ignore[arg-type]
    del words["pause"]
    assert services.sheet_context(words, shared) is None  # type: ignore[arg-type]


def test_the_title_block_sits_under_the_paper(client: Client) -> None:
    """Review rounds 1 and 2: on the paper, the block covered the code, then a dimension tick."""
    from apps.core.tests.test_tokens import css_block

    page = client.get("/").content.decode()
    paper = page[
        page.index('<div class="sheet-paper">') : page.index('<dl class="sheet-title-block">')
    ]
    assert paper.count("<div") == paper.count("</div>")  # the paper is closed before the block
    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")
    block = css_block(css, "  .sheet-title-block {")
    assert "position: absolute" not in block
    assert "display: none" not in block  # shown on every screen
    assert "aspect-ratio: 4 / 3;" in css_block(css, "  .sheet-paper {")


def test_the_card_waits_for_the_code_to_leave() -> None:
    """Review: at 9.5 s the card faded in over the code panel, both half visible."""
    from apps.core.tests.test_tokens import css_block

    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")

    def stops(name: str) -> list[tuple[int, str]]:
        """(percent, opacity) at each stop of a keyframes block."""
        block = css_block(css, f"@keyframes {name} {{")
        found: list[tuple[int, str]] = []
        for keys, body in re.findall(r"([^{}]+)\{([^{}]*)\}", block.split("{", 1)[1]):
            opacity = re.search(r"opacity:\s*([\d.]+)", body)
            for key in keys.replace("\n", " ").split(","):
                key = key.strip()
                at = {"from": 0, "to": 100}[key] if key in ("from", "to") else int(key[:-1])
                if opacity:
                    found.append((at, opacity.group(1)))
        return found

    code_gone = max(at for at, opacity in stops("sheet-code") if opacity == "1")
    code_gone = min(at for at, opacity in stops("sheet-code") if opacity == "0" and at > code_gone)
    card_starts = max(at for at, opacity in stops("sheet-card") if opacity == "0" and at < 90)
    assert card_starts >= code_gone


def test_the_replay_keeps_its_compact_phone_spacing() -> None:
    """Review round 1: item 3 had dropped these rules with the old hero's."""
    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")
    block = css[css.index("  @media (width < 40rem) {\n    .ql-panel-home .ql-host,") :]
    assert "gap: calc(var(--spacing) * 2);" in block[:200]
    assert (
        ".ql-panel-home .device-screen {\n      padding-top: calc(var(--spacing) * 2);"
        in block[:400]
    )
