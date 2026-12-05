"""Synthetic facts and copy for tests (ADR-0009): a matched pair, so a test never validates the
real copy against invented facts. Nothing here is about Antony."""

from __future__ import annotations

import re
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
# The case study page (apps.work) is published for the project slugged quizlive.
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


# A synthetic nutriapp case study: the three facts its page needs, a project, and a
# page whose sentences cite them. Invented words only; nothing here is about the real product.
NUTRI_FACTS = """
  - id: nutriapp-what
    section: projects
    claim: Synthetic what text.
    evidence: {type: self, ref: "test"}
    public: true
    status: approved
  - id: nutriapp-problem
    section: projects
    claim: Synthetic problem text.
    evidence: {type: self, ref: "test"}
    public: true
    status: approved
  - id: nutriapp-role
    section: projects
    claim: Synthetic role text.
    evidence: {type: self, ref: "test"}
    public: true
    status: approved
  - id: nutri-decision-fact
    section: projects
    claim: Synthetic decision text.
    evidence: {type: self, ref: "test"}
    public: true
    status: approved
"""
NUTRI_PROJECT = """  - slug: nutriapp
    name: Test Nutri
    status: in-development
    stack: [Python, Django]
    facts: [nutriapp-what, nutriapp-problem, nutriapp-role, nutri-decision-fact]
"""
NUTRI_READY_FACTS = FACTS.replace(
    "# The case study page (apps.work)",
    NUTRI_FACTS.strip("\n") + "\n# The case study page (apps.work)",
    1,
).replace("projects:\n", "projects:\n" + NUTRI_PROJECT, 1)
NUTRI_COPY = """
work_nutriapp:
  title:
    text: Test Nutri case study · Test Person
    facts: [profile.name]
  crumb_label: Breadcrumb
  crumb_work: Work
  name: {verbatim: projects.nutriapp.name}
  status_label: "Status:"
  status: {verbatim: projects.nutriapp.status}
  problem_h2: The problem
  problem_1: {verbatim: nutriapp-problem}
  role_h2: My role
  role_1: {verbatim: nutriapp-role}
  decisions_h2: Decisions
  identity_h3:
    text: Synthetic decision heading
    facts: [nutri-decision-fact]
  identity_1: {verbatim: nutri-decision-fact}
  links_label: Links
  back_work: Back to Work
"""

# A page copy for the real facts: invented headings, real fact ids, nothing new about nutriapp.
REAL_PAGE_COPY = """
work_nutriapp:
  title:
    text: Test page · Antony Wilms
    facts: [profile.name]
  crumb_label: Test breadcrumb
  crumb_work: Work
  name: {verbatim: projects.nutriapp.name}
  status_label: "Status:"
  status: {verbatim: projects.nutriapp.status}
  problem_h2: Test problem heading
  problem_1: {verbatim: nutriapp-problem}
  role_h2: Test role heading
  role_1: {verbatim: nutriapp-role}
  replay_h2: Test replay heading
  limits_h2: Test limits heading
  limits_replay: Test replay limit.
  links_label: Test links
  back_work: Back to Work
"""


def about_nutriapp(key: str, value: Any) -> bool:
    """A Home entry about nutriapp: the panel's (``nu_*``) and any other that cites only
    nutriapp facts (the hero's tests tile, after the recruiter review). The generator invents
    them and ``real_nutriapp_texts`` lists their real words, by this one rule."""
    return key.startswith("nu_") or (
        isinstance(value, dict)
        and bool(value.get("facts"))
        and all(str(fact).startswith("nutriapp-") for fact in value["facts"])
    )


def invented_nutriapp(directory: Path) -> tuple[Path, Path]:
    """The real facts and copy with every word about nutriapp replaced by invented ones, and the
    case study ready: its facts approved, a test page, the replay's script and
    labels invented with their structure, numbers and placeholders kept. What a build of this
    shows about nutriapp is fiction, so its pages may go to a CI artifact. ``real_nutriapp_texts``
    lists what must never appear in it."""
    import re
    import shutil

    import yaml

    root = Path(__file__).resolve().parents[3]
    directory.mkdir(parents=True, exist_ok=True)
    raw = yaml.safe_load((root / "content" / "facts.yaml").read_text(encoding="utf-8"))
    raw["facts"] = [f for f in raw["facts"] if f["id"] != "nutriapp-problem"]
    for fact in raw["facts"]:
        if fact["id"].startswith("nutriapp-"):
            fact.update(
                claim=f"Invented claim for {fact['id']}.",
                evidence={"type": "self", "ref": "tests only"},
                status="approved",
                public=True,
            )
    raw["facts"].append(
        {
            "id": "nutriapp-problem",
            "section": "projects",
            "claim": "Invented claim for nutriapp-problem.",
            "evidence": {"type": "self", "ref": "tests only"},
            "public": True,
            "status": "approved",
        }
    )
    for project in raw["projects"]:
        if project["slug"] == "nutriapp":
            project.update(name="Test Nutri", stack=["Python", "Django"])
    facts = directory / "facts.yaml"
    facts.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")

    copy_dir = directory / "copy"
    shutil.copytree(root / "content" / "copy", copy_dir)
    home_file = copy_dir / "home.yaml"
    home = yaml.safe_load(home_file.read_text(encoding="utf-8"))
    for key, value in home["home"].items():
        if not about_nutriapp(key, value):
            continue
        # The key's own words, but never the product's name, and no link (its label is a word
        # of the real sentence).
        words = f"Invented {key.replace('_', ' ').replace('nutriapp', 'test nutri')}"
        if isinstance(value, dict) and "text" in value:
            value["text"] = words
            value.pop("links", None)
        elif isinstance(value, str):
            home["home"][key] = words
    replay = home["nutri_replay"]
    people = {replay["patient"]: "Test Patient"}
    for n, slot in enumerate(replay["agenda"], start=1):
        people.setdefault(slot["name"], f"Test Person {n}")
        slot["name"] = people[slot["name"]]
    replay["patient"] = people[replay["patient"]]
    replay["lines"] = [
        [speaker, f"Invented line {n}."] for n, (speaker, _) in enumerate(replay["lines"], start=1)
    ]
    for n, field in enumerate(replay["fields"], start=1):
        field.update(label=f"Invented field {n}", value=f"Invented value {n}")
    for n, food in enumerate(replay["foods"], start=1):
        food.update(meal=f"Meal {n}", food=f"Invented food {n}")
    home_file.write_text(
        yaml.safe_dump(home, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )

    site_file = copy_dir / "site.yaml"
    site = yaml.safe_load(site_file.read_text(encoding="utf-8"))
    labels = site["interface"]["nutri"]
    for key, value in labels.items():
        holders = re.findall(r"\{[a-z_]+\}", value)
        labels[key] = " ".join([f"Invented {key.replace('_', ' ')}", *holders])
    site_file.write_text(
        yaml.safe_dump(site, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    (copy_dir / "work-nutriapp.yaml").write_text(REAL_PAGE_COPY, encoding="utf-8")
    return facts, copy_dir


def real_nutriapp_texts() -> list[str]:
    """Every real sentence and label about nutriapp long enough to be telling (ten characters
    or more), and every name in its replay: none may appear in a build of
    ``invented_nutriapp``."""
    import yaml

    root = Path(__file__).resolve().parents[3]
    texts: list[str] = []
    facts = yaml.safe_load((root / "content" / "facts.yaml").read_text(encoding="utf-8"))
    texts += [
        " ".join(f["claim"].split()) for f in facts["facts"] if f["id"].startswith("nutriapp-")
    ]
    home = yaml.safe_load((root / "content" / "copy" / "home.yaml").read_text(encoding="utf-8"))
    for key, value in home["home"].items():
        if about_nutriapp(key, value):
            text = value["text"] if isinstance(value, dict) else value
            texts.append(" ".join(str(text).split()))
    replay = home["nutri_replay"]
    texts += [replay["patient"], *(text for _, text in replay["lines"])]
    texts += [f["label"] for f in replay["fields"]] + [f["value"] for f in replay["fields"]]
    texts += [f["food"] for f in replay["foods"]] + [s["name"] for s in replay["agenda"]]
    site = yaml.safe_load((root / "content" / "copy" / "site.yaml").read_text(encoding="utf-8"))
    for value in site["interface"]["nutri"].values():
        texts += [part.strip() for part in re.split(r"\{[a-z_]+\}", value)]
    names = {replay["patient"], *(slot["name"] for slot in replay["agenda"])}
    # Names count whatever their length: "Emma R." is telling at seven characters.
    return sorted({t for t in texts if len(t) >= 10} | names)


def write_content(
    directory: Path,
    *,
    facts: str = FACTS,
    site: str = SITE_COPY,
    home: str = HOME_COPY,
    work: str = WORK_COPY,
    nutri: str | None = None,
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
    if nutri is not None:
        (copy_dir / "work-nutriapp.yaml").write_text(nutri, encoding="utf-8")
    return facts_file, copy_dir


def use_content(settings: Any, directory: Path, **kwargs: Any) -> None:
    """Point the settings at synthetic facts and copy."""
    settings.FACTS_FILE, settings.COPY_DIR = write_content(directory, **kwargs)
