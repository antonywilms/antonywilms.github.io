"""The QuizLive case study (V.7 item 7c; docs/copy/work-quizlive.md)."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

import pytest
from django.test import Client
from django.urls import reverse

from apps.core import services
from apps.core.facts import load_factbook
from apps.core.page_copy import load_copy
from apps.core.tests.content import FACTS, use_content

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "docs" / "copy" / "work-quizlive.md"
URL = "/work/quizlive/"


def page(client: Client) -> str:
    response = client.get(URL)
    assert response.status_code == 200
    return response.content.decode()


def block(html: str, start: str, end: str) -> str:
    """The part of ``html`` from ``start`` to the next ``end`` after it."""
    at = html.index(start)
    return html[at : html.index(end, at) + len(end)]


@pytest.fixture
def production(settings: Any) -> Any:
    settings.FACTS_SHOW_DRAFTS = False
    return settings


# --- the route --------------------------------------------------------------------------------


def test_the_route_is_named_as_the_destination_expects() -> None:
    assert reverse("work_quizlive") == URL
    assert services.DESTINATIONS["case_quizlive"] == "page:work_quizlive"


def test_the_page_accepts_only_safe_methods(client: Client) -> None:
    assert client.post(URL).status_code == 405


def test_no_page_without_a_visible_project(client: Client, production: Any, tmp_path: Path) -> None:
    """A draft QuizLive project means no page: a 404, so the build fails rather than publishing
    an empty case study (item 7c, P3)."""
    use_content(production, tmp_path / "approved")
    assert client.get(URL).status_code == 200  # the same content, its fact approved
    use_content(
        production,
        tmp_path,
        facts=FACTS.replace(
            'claim: Quiz project claim text.\n    evidence: {type: self, ref: "test"}\n'
            "    public: true\n    status: approved",
            'claim: Quiz project claim text.\n    evidence: {type: self, ref: "test"}\n'
            "    public: true\n    status: draft",
        ),
    )
    assert client.get(URL).status_code == 404
    # And Home's link to it is a link only while the route resolves, which it does: the page,
    # not the link, is what disappears; the build check is in test_static_build.


# --- the real copy ------------------------------------------------------------------------------


def test_every_sentence_is_quoted_from_the_script() -> None:
    """Every sentence is quoted word for word from the fact-checked page script (ADR-0009)."""
    script = " ".join(SCRIPT.read_text(encoding="utf-8").split())
    copy = load_copy(book=load_factbook())
    entries = copy.group("work_quizlive")
    assert entries, "the work_quizlive group is missing"
    for key, entry in entries.items():
        if entry.verbatim is None:
            assert entry.text in script, f"work_quizlive.{key}: {entry.text!r} is not in the script"


def with_fact_as_draft(settings: Any, tmp_path: Path, fact_id: str) -> None:
    """The real facts, with one approved fact turned back into a draft; the real copy."""
    facts = (ROOT / "content" / "facts.yaml").read_text(encoding="utf-8")
    at = facts.index(f"  - id: {fact_id}\n")
    end = facts.index("    status: approved", at)
    assert "  - id: " not in facts[at + 1 : end], fact_id  # the status is this fact's own
    path = tmp_path / "facts.yaml"
    path.write_text(facts[:end] + "    status: draft" + facts[end + 20 :], encoding="utf-8")
    settings.FACTS_FILE = path


def test_a_decisions_heading_goes_with_the_fact_it_sums_up(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """Review 7c: "WebSockets instead of polling" says what the rebuild did, so it cites the
    rebuild; without that fact the decision is not drawn, though its first line's fact stays."""
    with_fact_as_draft(production, tmp_path, "quizlive-rebuild")
    html = page(client)
    assert "WebSockets instead of polling" not in html
    assert "asked the server for news" not in html
    assert "The server owns the game" in html


def test_the_preview_marks_a_draft_heading(client: Client, settings: Any, tmp_path: Path) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    with_fact_as_draft(settings, tmp_path, "quizlive-rebuild")
    html = page(client)
    assert "draft-badge" in block(html, "WebSockets instead of polling", "</h3>")


def test_the_replay_keeps_its_limits_without_the_projects_limits(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """Review 7c: "It is not a live demo." belongs to the replay, not to limits_1's fact."""
    with_fact_as_draft(production, tmp_path, "quizlive-how-built")
    html = page(client)
    assert "QuizLive is not deployed yet" not in html
    limits = block(html, 'id="case-limits"', "</section>")
    assert "It is not a live demo." in limits
    assert "<p></p>" not in limits


def test_every_section_renders_in_order(client: Client, production: Any) -> None:
    html = page(client)
    order = [
        "case-problem",
        "case-role",
        "case-replay",
        "case-architecture",
        "case-decisions",
        "case-limits",
        "case-built",
        "case-next",
    ]
    positions = [html.index(f'id="{name}"') for name in order]
    assert positions == sorted(positions)
    assert "<title>QuizLive case study · Antony Wilms</title>" in html
    assert '<h1 class="case-name" id="case-name">QuizLive</h1>' in html
    assert "<b>Status:</b> In development." in html


def test_the_page_follows_the_page_rules(client: Client, production: Any) -> None:
    html = page(client)
    assert 'style="' not in html
    # The only script element without a src is the replay's JSON block, which never runs.
    inline = re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>", html)
    assert inline == [' id="ql-replay-data" type="application/json"']
    assert 'href="#"' not in html


def test_the_replay_is_homes(client: Client, production: Any) -> None:
    """The same stage, the same words, the same final state without JavaScript (AC-2, D6)."""
    html = page(client)
    home = client.get("/").content.decode()
    stage = '<div class="stage stage-quiz" data-replay="quiz">'
    # The stage runs to its JSON block, the end of the partial, on both pages.
    case_stage = block(html, stage, "</script>")
    home_stage = block(home, stage, "</script>")
    assert case_stage == home_stage
    assert "QuizLive · host screen + player phone" in case_stage
    assert '<b class="quiz-brand">QuizLive</b>' in case_stage
    # The legend beside it is Home's too.
    assert "Join by PIN</b> with no account." in html
    assert '<script src="/static/js/replay.js' in html


def test_the_figure_has_a_name_a_description_and_its_parts_in_words(
    client: Client, production: Any
) -> None:
    html = page(client)
    figure = block(html, '<figure class="arch">', "</figure>")
    assert re.search(
        r'<svg class="arch-svg"[^>]* role="img" aria-labelledby="arch-name" '
        r'aria-describedby="arch-desc"',
        figure,
    )
    assert '<title id="arch-name">QuizLive architecture diagram</title>' in figure
    assert '<desc id="arch-desc">Diagram with five numbered parts.' in figure
    assert figure.count("<li>") == 5
    for lead in (
        "Host browser",
        "Player browsers",
        "WebSockets",
        "Django Channels server",
        "PostgreSQL",
    ):
        assert f"<b>{lead}</b>" in figure, lead
    assert "<figcaption" in figure
    assert "Figure 1. How a QuizLive game moves between the browsers and the server." in figure


def test_back_to_work_goes_to_homes_work_section(client: Client, production: Any) -> None:
    html = page(client)
    assert '<a href="/#work" class="link link-tap">Back to Work</a>' in html
    assert '<a href="/#work" class="link link-tap">Work</a>' in html  # the breadcrumb


def test_back_to_work_goes_home_when_home_draws_no_work_section(
    client: Client, production: Any, tmp_path: Path
) -> None:
    use_content(production, tmp_path)
    html = page(client)
    assert '<a href="/" class="link link-tap">Back to Work</a>' in html
    assert 'href="/#work"' not in html.split("<main", 1)[1]


def links_named(html: str, words: str) -> list[str]:
    """The href of every link whose words are ``words``."""
    return re.findall(rf'<a href="([^"]*)"[^>]*>{re.escape(words)}</a>', html)


@pytest.mark.parametrize(
    ("repo", "quizlive_repo"), [(None, None), ("r", None), (None, "q"), ("r", "q")]
)
def test_repository_links_follow_their_own_repository(
    client: Client, production: Any, repo: str | None, quizlive_repo: str | None
) -> None:
    """This site's repository gives "How this site is built" (its README); QuizLive's gives "View
    the code". Each renders only when its own repository is public, and only to it (P5)."""
    urls = {"r": "https://github.com/example/site", "q": "https://github.com/example/quiz"}
    production.SITE_LINKS = {
        **production.SITE_LINKS,
        "repo": urls.get(repo or ""),
        "quizlive_repo": urls.get(quizlive_repo or ""),
    }
    html = page(client)
    readme = [f"{urls['r']}#readme"] if repo else []
    code = [urls["q"]] if quizlive_repo else []
    assert links_named(html, "How this site is built") == readme
    assert links_named(html, "View the code") == code


def test_the_description_carries_the_projects_own_status(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """Review 7c: the status in the meta description is the project's, as in the status line."""
    meta = r'<meta name="description" content="[^"]*WebSockets\. {}\.">'
    html = page(client)
    assert re.search(meta.format("In development"), html)
    facts = (ROOT / "content" / "facts.yaml").read_text(encoding="utf-8")
    old = "    name: QuizLive\n    status: in-development\n"
    assert facts.count(old) == 1
    path = tmp_path / "facts.yaml"
    path.write_text(facts.replace(old, "    name: QuizLive\n    status: private-beta\n"), "utf-8")
    production.FACTS_FILE = path
    html = page(client)
    assert re.search(meta.format("Private beta"), html)
    assert "In development" not in html
    assert "<b>Status:</b> Private beta." in html


def test_how_it_was_built_stands_on_its_stack_and_link(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """Review 7c: with both of its sentences withdrawn, the section still shows the stack and the
    README link, and neither sentence."""
    with_fact_as_draft(production, tmp_path, "quizlive-rebuild")
    facts = Path(production.FACTS_FILE).read_text(encoding="utf-8")
    at = facts.index("  - id: quizlive-how-built\n")
    end = facts.index("    status: approved", at)
    Path(production.FACTS_FILE).write_text(
        facts[:end] + "    status: draft" + facts[end + 20 :], encoding="utf-8"
    )
    production.SITE_LINKS = {**production.SITE_LINKS, "repo": "https://github.com/example/site"}
    html = page(client)
    built = block(html, 'id="case-built"', "</section>")
    assert '<li class="chip">Django Channels</li>' in built
    assert links_named(built, "How this site is built") == [
        "https://github.com/example/site#readme"
    ]
    assert "<p></p>" not in built
    assert "Rebuilt" not in built
    assert "99 automated tests" not in built


def test_the_bug_the_tests_found_goes_with_its_fact(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """The timer bug is its own fact: withdrawn, its sentence goes and the section stays."""
    bug = "Writing the WebSocket tests found a bug"
    assert bug in block(page(client), 'id="case-built"', "</section>")
    with_fact_as_draft(production, tmp_path, "quizlive-tests-timer-bug")
    built = block(page(client), 'id="case-built"', "</section>")
    assert bug not in built
    assert "99 automated tests" in built


def test_the_bug_alone_still_draws_how_it_was_built(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """Review: with the rebuild and how-built facts withdrawn and no stack label or README
    link, the bug the tests found is the section's only content, and the section is drawn."""
    copy_dir = tmp_path / "copy"
    shutil.copytree(ROOT / "content" / "copy", copy_dir)
    work = copy_dir / "work-quizlive.yaml"
    text = work.read_text(encoding="utf-8")
    label = '  stack_label: "Stack:"\n'
    assert text.count(label) == 1
    work.write_text(text.replace(label, ""), encoding="utf-8")
    production.COPY_DIR = copy_dir
    with_fact_as_draft(production, tmp_path, "quizlive-rebuild")
    facts = Path(production.FACTS_FILE).read_text(encoding="utf-8")
    at = facts.index("  - id: quizlive-how-built\n")
    end = facts.index("    status: approved", at)
    Path(production.FACTS_FILE).write_text(
        facts[:end] + "    status: draft" + facts[end + 20 :], encoding="utf-8"
    )
    built = block(page(client), 'id="case-built"', "</section>")
    assert "Writing the WebSocket tests found a bug" in built
    assert "99 automated tests" not in built
    assert 'class="chip"' not in built


# --- synthetic copy: what a draft does --------------------------------------------------------


def test_a_draft_sentence_is_left_out_in_production(
    client: Client, production: Any, tmp_path: Path
) -> None:
    use_content(production, tmp_path)
    html = page(client)
    assert "Quiz project claim text." in html
    assert "Draft claim text." not in html
    # No replay, so the page never says what the replay is.
    assert "data-replay" not in html
    assert "replay.js" not in html


def test_the_local_preview_shows_a_draft_with_its_badge(
    client: Client, settings: Any, tmp_path: Path
) -> None:
    settings.FACTS_SHOW_DRAFTS = True
    use_content(settings, tmp_path)
    html = page(client)
    assert "Draft claim text." in html
    assert "draft-badge" in html


def test_a_section_without_its_sentences_is_not_drawn(
    client: Client, production: Any, tmp_path: Path
) -> None:
    """The synthetic copy has no role, architecture or decisions: no empty heading for them."""
    use_content(production, tmp_path)
    html = page(client)
    assert 'id="case-problem"' in html
    for name in ("role", "replay", "architecture", "decisions", "limits", "built", "next"):
        assert f'id="case-{name}"' not in html, name
