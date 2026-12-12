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


@pytest.mark.usefixtures("nutriapp_hidden")
def test_home_renders_every_section_in_order(client: Client) -> None:
    page = home(client)
    ids = ["main", "hero-heading", "work", "experience", "skills", "contact"]
    positions = [page.index(f'id="{name}"') for name in ids]
    assert positions == sorted(positions)
    for words in (
        "See the work",
        "Selected work",
        "A real-time app, built end to end.",
        "Read the case study",
        "What I build with.",
        "Tell me what you are building.",
    ):
        assert words in text_of(page)
    # ADR-0010's page map: the old proof panel, Work rows and How I work are gone.
    for gone in ('id="panel-heading"', 'id="how-i-work"', "Simulated replay", "How I work"):
        assert gone not in page, gone


def test_home_availability_line_has_no_clock_window(client: Client) -> None:
    raw = home(client)
    page = text_of(raw)
    assert "Available for contract work" in page
    assert "up to 25 h/week" in raw.replace(NBSP, " ")  # weekly hours and offset only
    assert '<span class="nobr">UTC-3</span>' in raw
    assert "Curitiba, Brazil" in page
    # The clock hours live on Contact only; no US conversion anywhere.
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


@pytest.mark.usefixtures("no_contact_links")
def test_undecided_links_are_not_anchors(client: Client) -> None:
    page = home(client)
    assert 'href="#"' not in page
    for words in ("Email me",):
        # Plain text, not a disabled link: a screen reader hears the words and "not available
        # yet", never a list of dead links (accessibility review).
        unset = re.compile(
            r'<span class="[^"]*is-unset">'
            + re.escape(words)
            + r'<span class="sr-only"> \(not available yet\)</span></span>'
        )
        assert unset.search(page), words
        assert f">{words}</a>" not in page
    assert '<a href="/#work" class="site-nav-link">Work</a>' in page
    # The QuizLive case study exists: its link is a real one.
    assert '<a href="/work/quizlive/" class="link link-tap">Read the case study</a>' in page
    assert '<a href="/#work" class="btn btn-outline-on-navy">See the work</a>' in page
    # The résumé PDF exists: a real link that works without JavaScript.
    assert '<a href="/resume.pdf" class="btn btn-outline-on-navy">Résumé PDF</a>' in page


def test_the_skip_link_target_takes_focus(client: Client) -> None:
    assert '<main id="main" class="page" tabindex="-1">' in home(client)
    # The target keeps the global focus ring.
    css = (Path(__file__).resolve().parents[3] / "assets" / "css" / "layout.css").read_text("utf-8")
    assert ".page:focus" not in css


def test_the_panel_waits_for_its_heading(client: Client, settings: Any) -> None:
    """No panel labelled by a heading that is not on the page."""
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
    assert "ql_title" not in context["c"]
    assert context["quiz"] is None
    assert "work" not in context["sections"]


def test_a_draft_facts_evidence_is_not_a_destination(settings: Any) -> None:
    """The preview never links a fact's unapproved evidence."""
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
    # The certificates sit in the Experience software card. "QuizLive" there links
    # to its case study.
    card = page[page.index('class="card exp-card exp-card-wide"') :]
    certificate = r'<a href="https://cs50\.harvard\.edu/certificates/[^"]+" class="link">'
    for name in ("CS50x", "CS50P", "CS50W"):
        assert re.search(certificate + name + "</a>", card), name
    assert '<a href="/work/quizlive/" class="link">QuizLive</a>' in card


class _Replay(HTMLParser):
    """Collects the replay's rows, tiles and controls from the HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, dict[str, str]]] = []
        self.rows: list[str] = []
        self.buttons = 0
        self.correct: list[str] = []
        self.dim: list[str] = []
        self.mine: list[str] = []
        self._tile: dict[str, str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {k: v or "" for k, v in attrs}
        self.stack.append((tag, values))
        if tag == "button":
            self.buttons += 1
        if tag == "li" and "quiz-tile" in values.get("class", ""):
            self._tile = values

    def handle_endtag(self, tag: str) -> None:
        if self.stack:
            self.stack.pop()

    def handle_data(self, data: str) -> None:
        if not self.stack or not data.strip():
            return
        _, values = self.stack[-1]
        if values.get("data-ql") == "name":
            self.rows.append(data.strip())
        if values.get("data-ql") == "option-text" and self._tile is not None:
            classes = self._tile.get("class", "").split()
            if "is-correct" in classes:
                self.correct.append(data.strip())
            if "is-dim" in classes:
                self.dim.append(data.strip())
            if "is-mine" in classes:
                self.mine.append(data.strip())


def test_replay_renders_its_final_state_without_script(client: Client) -> None:
    page = home(client)
    replay = _Replay()
    replay.feed(page)
    assert replay.rows == ["Priya", "Tomas", "Ines", "Alex", "Lena"]
    # Host and phone both reveal PostgreSQL; Alex's own choice is marked on the phone.
    assert replay.correct == ["PostgreSQL", "PostgreSQL"]
    assert replay.dim.count("GitHub") == 2
    assert replay.mine == ["GitHub"]
    stage = page[page.index('data-replay="quiz"') :]
    words = text_of(stage[: stage.index('id="ql-replay-data"')])
    for expected in (
        "Replay",
        "Question 3 of 3",
        "Which of these is a database?",
        "5 of 5 answered",
        "Leaderboard after question 3",
        "2,600",
        "Wrong",
        "Rank 4 of 5",
        "Final leaderboard: Priya first, Tomas second, Ines third.",
    ):
        assert expected in words, expected
    # "Replay", never "Live demo" (ADR-0010); no log on the stage (plan decision 2).
    assert "Live demo" not in page
    assert "Leaderboard sent" not in words
    # The replay script creates its controls; without it, no inert button exists.
    assert replay.buttons == 0


def test_the_replay_names_its_screens_and_the_phone_row(client: Client) -> None:
    """A screen reader meets two named screens and hears the phone's repeated name, timer and
    question once (from the host); the phone's player is named in the leaderboard in words,
    not by colour alone; the summary comes before the screens it describes."""
    page = home(client)
    assert '<div class="quiz-host" role="group" aria-label="Host screen">' in page
    assert f'<div class="quiz-phone" role="group" aria-label="Alex{RSQUO}s phone">' in page
    assert '<div class="quiz-phone-top" aria-hidden="true">' in page
    assert '<p class="quiz-phone-question layers" aria-hidden="true">' in page
    pattern = (
        r'<span data-ql="name">(\w+)</span> <span class="quiz-me" data-ql="me"( hidden)?>'
        r"Phone</span>"
    )
    tags = re.findall(pattern, page)
    assert len(tags) == 5
    assert [name for name, hidden in tags if not hidden] == ["Alex"]
    stage = page[page.index('data-replay="quiz"') :]
    assert stage.index("Replay of a ") < stage.index('<div class="quiz">')


@pytest.mark.usefixtures("nutriapp_hidden")
def test_the_heading_follows_the_panels_in_preview_and_in_production(
    client: Client, settings: Any
) -> None:
    """In preview every nutriapp fact may show, so both panels and the two-product heading are
    drawn, nutriapp's first; in production its facts are drafts, so QuizLive stands alone under
    the one-product heading."""
    settings.FACTS_SHOW_DRAFTS = True
    preview = home(client)
    words = text_of(preview)
    assert "Two products, built end to end." in words
    assert "A real-time app, built end to end." not in words
    assert preview.index('id="project-nutriapp"') < preview.index('id="project-quizlive"')
    settings.FACTS_SHOW_DRAFTS = False
    production = home(client)
    assert "A real-time app, built end to end." in text_of(production)
    assert "Two products" not in production
    assert "nutriapp" not in production.split('id="work"')[1].split("</section>")[0]


def test_the_heading_names_two_products_only_beside_two_panels() -> None:
    from apps.core import services

    one, two = object(), object()  # stand-ins for the two rendered headings
    c: dict[str, Any] = {"work_h2": one, "work_h2_two": two}
    assert services.work_heading(c, ("quizlive",)) is one
    assert services.work_heading(c, ("quizlive", "nutriapp")) is two
    only_two: dict[str, Any] = {"work_h2_two": two}
    assert services.work_heading(only_two, ("quizlive",)) is None
    assert services.work_panels({}) == ()


def test_a_hidden_legend_item_loses_its_marker_and_the_rest_renumber() -> None:
    """The legend numbers what shows, and each stage marker shows its
    item's number or is not drawn, so a marker never points at an item that is gone."""
    from apps.core import services

    lead1, tail1, lead3, tail3, lead4 = (object() for _ in range(5))
    c: dict[str, Any] = {
        "ql_legend_1_lead": lead1,
        "ql_legend_1_tail": tail1,
        # Item 2 cites a hidden fact: neither half is in c.
        "ql_legend_3_lead": lead3,
        "ql_legend_3_tail": tail3,
        # Item 4 has lost its tail: the item does not show by half.
        "ql_legend_4_lead": lead4,
    }
    items = services.legend(c, "ql")
    assert [(i.key, i.number) for i in items] == [(1, 1), (3, 2)]
    assert items[1].lead is lead3
    assert items[1].tail is tail3
    assert services.legend_marks(items) == {"1": 1, "3": 2}


@pytest.mark.usefixtures("nutriapp_hidden")
def test_each_stage_marker_shows_the_number_of_its_legend_item(client: Client) -> None:
    page = home(client)
    legend = page[page.index('<ol class="project-legend"') :]
    legend = legend[: legend.index("</ol>")]
    numbers = re.findall(r'<span class="marker" aria-hidden="true">(\d)</span>', legend)
    assert numbers == ["1", "2", "3"]
    marks = dict(
        re.findall(r'<span class="marker marker-(\w+)" aria-hidden="true">(\d)</span>', page)
    )
    # Copy keys: 1 is joining by PIN (the phone), 2 the screens in sync (the host), 3 the
    # server's timer (the ring).
    assert marks == {"phone": "1", "host": "2", "ring": "3"}


@pytest.mark.usefixtures("nutriapp_hidden")
def test_production_mode_hides_projects_awaiting_approval(client: Client, settings: Any) -> None:
    # nutriapp stays draft until the business partner agrees (content/facts.yaml).
    settings.FACTS_SHOW_DRAFTS = False
    assert "nutriapp" not in home(client)


def test_preview_mode_shows_drafts_with_a_badge(client: Client, settings: Any) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    page = home(client)
    assert "Local preview" in page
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


def test_link_previews_get_the_social_card_at_an_absolute_url(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    use_content(settings, tmp_path, facts=FACTS)
    settings.SITE_ORIGIN = "https://example.test"
    page = home(client)
    image = re.search(r'<meta property="og:image" content="([^"]+)">', page)
    assert image is not None
    assert re.fullmatch(r"https://example\.test/static/img/social-card[.\w]*\.png", image[1])
    assert '<meta name="twitter:card" content="summary_large_image">' in page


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
    assert "Last deploy" not in home(client)  # a date alone is not a build
    settings.STATIC_BUILD = True
    page = home(client)
    assert "Last deploy" in page
    assert '<time datetime="2027-01-02">2027-01-02</time>' in page
    assert "© 2027 Test Person" in page


def test_source_code_link_waits_for_a_public_repository(client: Client, settings: Any) -> None:
    settings.SITE_LINKS = {**settings.SITE_LINKS, "repo": None}
    assert "Source on GitHub" not in home(client)
    settings.SITE_LINKS = {**settings.SITE_LINKS, "repo": "https://example.com/repo"}
    assert '<a href="https://example.com/repo" class="link link-tap">Source on GitHub</a>' in home(
        client
    )


def test_the_published_site_links_its_own_public_repository() -> None:
    """The repository went public on 2026-12-06 (the launch gate): the footer links it."""
    from django.conf import settings as django_settings

    repo = "https://github.com/antonywilms/antonywilms.github.io"
    assert django_settings.SITE_LINKS["repo"] == repo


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


# --- direction C header and hero ----------------------------------------------


def test_header_links_only_to_sections_on_the_page(client: Client) -> None:
    """An anchor appears only once its section is built; every one has its target."""
    from apps.core import services

    page = home(client)
    header = page[page.index('<header class="site-header') : page.index("</header>")]
    anchors = re.findall(r'href="/#([^"]+)" class="site-nav-link"', header)
    assert anchors == [name for name, _ in services.HEADER_NAV if name in services.HOME_SECTIONS]
    for name in services.HOME_SECTIONS:
        assert f'id="{name}"' in page
    assert "#experience" in header
    assert "#skills" in header
    for gone in ("About", "Contact"):  # ADR-0010 page map
        assert f">{gone}<" not in header
    # Revised 2026-11-30 (ADR-0010): one page link, after the anchors.
    assert re.findall(r'class="site-nav-link"[^>]*>([^<]+)<', header)[-1] == "Résumé"
    assert 'href="/resume/" class="site-nav-link">Résumé<' in header


def test_hero_renders_the_direction_c_copy(client: Client) -> None:
    raw = home(client)
    page = text_of(raw).replace(RSQUO, "'").replace(NBSP, " ")
    for words in (
        "Full-stack Python/Django developer · Curitiba, Brazil",
        "I've engineered products since 2011. Now I build them as software.",
        "Product development at Volvo Group and Electrolux Group, and now full-stack web apps",
        "5,386 passing tests in nutriapp · Dec 2026",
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
    hero = keys[: keys.index("work_label")]  # section 1 ends where Selected work starts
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
    # The only script on Home is the replays'; the hero's toggle never needed one.
    scripts = re.findall(r"<script[^>]*src=[^>]*>", page)
    assert scripts == ['<script src="/static/js/replay.js" defer>']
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
    """`&:has(...)` outranked the reduced-motion `animation-name: none`."""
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
    """On the paper, the block covered the code, then a dimension tick."""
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
    """At 9.5 s the card faded in over the code panel, both half visible."""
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


def test_contact_links_the_github_profile(client: Client) -> None:
    """Recruiter review, 2026-12-04: GitHub beside LinkedIn in Contact."""
    raw = home(client)
    contact = raw[raw.index('id="contact"') :]
    assert 'href="https://github.com/antonywilms"' in contact
    assert contact.index(">LinkedIn<") < contact.index(">GitHub<")


@pytest.mark.parametrize(
    "withdrawn",
    ["nutriapp-problem", "software-full-stack-spec-to-product"],
    ids=["case-study-not-ready", "work-heading-withdrawn"],
)
def test_the_tests_tile_shows_only_with_nutriapps_panel(
    client: Client, settings: Any, tmp_path: Path, withdrawn: str
) -> None:
    """The hero's tests tile names nutriapp, so it goes when the panel goes:
    the case study not ready, or the whole Work section withdrawn (its heading's fact a draft),
    while nutriapp-tests itself stays approved."""
    import yaml

    settings.FACTS_SHOW_DRAFTS = False
    assert "passing tests in nutriapp" in home(client)
    raw = yaml.safe_load(Path(settings.FACTS_FILE).read_text(encoding="utf-8"))
    for fact in raw["facts"]:
        if fact["id"] == withdrawn:
            fact["status"] = "draft"
    target = tmp_path / "facts.yaml"
    target.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    settings.FACTS_FILE = target
    page = home(client)
    assert "passing tests in nutriapp" not in page
    assert 'id="project-nutriapp"' not in page
