"""Synthetic facts and copy for tests (ADR-0009): a matched pair, so a test never validates the
real copy against invented facts. Nothing here is about Antony."""

from __future__ import annotations

from pathlib import Path
from typing import Any

FACTS = """
schema_version: 1
profile:
  name: Test Person
  headline: Test headline.
  location: Testville
  timezone: America/Sao_Paulo
  availability: >-
    Available for remote contract work Monday to Friday, 18:00~00:00, and
    Saturdays, 07:00~12:00, Brasília time (UTC-3), up to 15 hours a week.
  status: approved
facts:
  - id: approved-fact
    section: career
    claim: Approved claim text.
    evidence: {type: link, ref: "https://evidence.example/approved"}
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
  - id: quiz-fact
    section: projects
    claim: Quiz project claim text.
    evidence: {type: self, ref: "test"}
    public: true
    status: approved
# The case study page (apps.work, item 7c) is published for the project slugged quizlive.
projects:
  - slug: quizlive
    name: Test Quiz
    status: in-development
    stack: [Python, Django]
    facts: [quiz-fact]
"""
FACTS = FACTS.replace("~", chr(0x2013))  # an en dash, as in content/facts.yaml
DRAFT_PROFILE_FACTS = FACTS.replace("status: approved\nfacts:", "status: draft\nfacts:", 1)

SITE_COPY = """
shared:
  skip: Skip to content
  wordmark: {verbatim: profile.name}
  monogram: AW
  nav_work: Work
  nav_experience: Experience
  nav_skills: Skills
  email_me: Email me
  how_built: How this site is built
  resume_pdf: Résumé PDF
  footer_copyright:
    text: "© {current_year} Test Person"
    facts: [profile.name]
  footer_deploy: Last deploy
  footer_built: Built with Django, published as a static site
  source_on_github: Source on GitHub
interface:
  page:
    nav: Main
    stack: Stack
    placeholder: "(not available yet)"
    draft: draft
"""

HOME_COPY = """
home:
  title:
    text: Test Person · test page
    facts: [profile.name]
  h1_engineered:
    text: Test Person builds things.
    facts: [profile.name]
  availability:
    text: "up to {weekly_hours} h a week"
    facts: [profile.availability]
  eyebrow:
    text: "Developer · {location}"
    facts: [profile.location]
  # A Skills card holds the test sentences: it renders any entry, and the section survives drafts.
  skills_h2: Skills
  skills_backend_name: Back end
  skills_backend_chip_1:
    text: Approved claim text.
    facts: [approved-fact]
    links:
      Approved: fact:approved-fact
  skills_backend_chip_2:
    text: Draft claim text.
    facts: [draft-fact]
  skills_backend_chip_3:
    text: Hidden claim text.
    facts: [hidden-fact]
  skills_backend_chip_4:
    text: Mixed approved and draft text.
    facts: [approved-fact, draft-fact]
"""


# The case study's copy: its title and name, one approved and one draft sentence.
WORK_COPY = """
work_quizlive:
  title:
    text: Test Quiz case study · Test Person
    facts: [profile.name]
  crumb_work: Work
  name: {verbatim: projects.quizlive.name}
  problem_h2: The problem
  problem_1:
    text: Quiz project claim text.
    facts: [quiz-fact]
  problem_2:
    text: Draft claim text.
    facts: [draft-fact]
  back_work: Back to Work
"""


def write_content(
    directory: Path,
    *,
    facts: str = FACTS,
    site: str = SITE_COPY,
    home: str = HOME_COPY,
    work: str = WORK_COPY,
) -> tuple[Path, Path]:
    """Write a facts file and a copy folder; return their paths."""
    directory.mkdir(parents=True, exist_ok=True)
    facts_file = directory / "facts.yaml"
    facts_file.write_text(facts, encoding="utf-8")
    copy_dir = directory / "copy"
    copy_dir.mkdir(exist_ok=True)
    (copy_dir / "site.yaml").write_text(site, encoding="utf-8")
    (copy_dir / "home.yaml").write_text(home, encoding="utf-8")
    (copy_dir / "work-quizlive.yaml").write_text(work, encoding="utf-8")
    return facts_file, copy_dir


def use_content(settings: Any, directory: Path, **kwargs: str) -> None:
    """Point the settings at synthetic facts and copy."""
    settings.FACTS_FILE, settings.COPY_DIR = write_content(directory, **kwargs)
