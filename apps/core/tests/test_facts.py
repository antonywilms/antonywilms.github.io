"""The veracity rules of facts.yaml (ADR-0002)."""

import copy
from typing import Any

import pytest
import yaml
from django.conf import settings

from apps.core.facts import FactsError, load_factbook, parse_factbook


def valid_document() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "profile": {
            "name": "Test Person",
            "headline": "Builds things.",
            "location": "Somewhere",
            "timezone": "UTC",
            "availability": "Evenings.",
            "status": "approved",
        },
        "facts": [
            {
                "id": "approved-fact",
                "section": "projects",
                "claim": "Built an app.",
                "evidence": {"type": "repo", "ref": "github.com/example/app"},
                "public": True,
                "status": "approved",
            },
            {
                "id": "draft-fact",
                "section": "projects",
                "claim": "Built another app.",
                "evidence": {"type": "self", "ref": "statement"},
                "public": True,
                "status": "draft",
            },
            {
                "id": "private-fact",
                "section": "projects",
                "claim": "Hidden work.",
                "evidence": {"type": "self", "ref": "statement"},
                "public": False,
                "status": "approved",
            },
        ],
        "projects": [
            {
                "slug": "app",
                "name": "App",
                "status": "live",
                "stack": ["Django"],
                "facts": ["approved-fact", "draft-fact"],
            },
            {
                "slug": "draft-only",
                "name": "Draft only",
                "status": "in-development",
                "facts": ["draft-fact"],
            },
        ],
    }


def test_the_real_facts_file_is_valid() -> None:
    book = load_factbook(settings.FACTS_FILE)
    assert book.profile.name
    assert book.facts


def test_the_real_facts_file_has_no_hidden_entries() -> None:
    # The repository is public, so the file itself is public: private context
    # (an employer's internal work, for example) is kept outside the repository.
    book = load_factbook(settings.FACTS_FILE)
    assert [f.id for f in book.facts if not f.public] == []


def test_drafts_are_hidden_unless_explicitly_shown() -> None:
    book = parse_factbook(valid_document())
    hidden = {f.id for f in book.visible_facts(show_drafts=False)}
    shown = {f.id for f in book.visible_facts(show_drafts=True)}
    assert hidden == {"approved-fact"}
    assert shown == {"approved-fact", "draft-fact"}


def test_private_facts_are_never_visible() -> None:
    book = parse_factbook(valid_document())
    for show_drafts in (False, True):
        assert "private-fact" not in {f.id for f in book.visible_facts(show_drafts=show_drafts)}


def test_projects_keep_only_visible_facts_and_drop_empty_ones() -> None:
    book = parse_factbook(valid_document())
    projects = book.visible_projects(show_drafts=False)
    assert [p.slug for p in projects] == ["app"]
    assert [f.id for f in projects[0].facts] == ["approved-fact"]
    assert projects[0].status_label == "Live"


def test_whitespace_in_folded_claims_is_normalised() -> None:
    doc = valid_document()
    doc["facts"][0]["claim"] = "Built   an\n app."
    assert parse_factbook(doc).facts[0].claim == "Built an app."


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda d: d["facts"][0].pop("evidence"), "missing required field 'evidence'"),
        (lambda d: d["facts"][0]["evidence"].update(type="vibes"), "evidence type"),
        (lambda d: d["facts"][0].update(evidence="trust me"), "evidence must be a mapping"),
        (lambda d: d["facts"][0].update(status="published"), "status must be one of"),
        (lambda d: d["facts"][0].update(public="yes"), "'public' must be true or false"),
        (lambda d: d["facts"].append(copy.deepcopy(d["facts"][0])), "duplicate id"),
        (lambda d: d["projects"][0]["facts"].append("ghost"), "unknown facts"),
        (lambda d: d["projects"][0].update(status="shipped"), "status must be one of"),
        (lambda d: d["projects"].append(copy.deepcopy(d["projects"][0])), "duplicate slug"),
        (lambda d: d.update(schema_version=2), "schema_version"),
        (lambda d: d["facts"][0].update(section="carrer"), "section must be one of"),
        (lambda d: d["facts"][0].update(section="internal"), "section must be one of"),
        (lambda d: d.update(facts={"id": "x"}), "facts: expected a list"),
        (lambda d: d["facts"].append("just text"), "fact: expected a mapping"),
        (lambda d: d.update(profile="Antony"), "profile: expected a mapping"),
        (lambda d: d["projects"][0].update(facts="approved-fact"), "expected a list"),
        (lambda d: d["projects"][0].update(stack="Django"), "stack: expected a list"),
        (lambda d: d["projects"].append(["not", "a", "mapping"]), "project: expected a mapping"),
        (lambda d: d["profile"].pop("headline"), "missing required field 'headline'"),
    ],
)
def test_invalid_documents_are_rejected(mutate: Any, message: str) -> None:
    doc = valid_document()
    mutate(doc)
    with pytest.raises(FactsError, match=message):
        parse_factbook(doc)


@pytest.mark.parametrize(
    ("mutate", "where"),
    [
        (lambda d: d.update(notes="Unrendered text."), "file"),
        (lambda d: d["profile"].update(notes="Unrendered text."), "profile"),
        (lambda d: d["facts"][0].update(notes="Unrendered text."), "fact 'approved-fact'"),
        (
            lambda d: d["facts"][0]["evidence"].update(notes="Unrendered text."),
            "fact 'approved-fact' evidence",
        ),
        (lambda d: d["projects"][0].update(notes="Unrendered text."), "project 'app'"),
    ],
)
def test_unknown_keys_are_rejected_at_every_level(mutate: Any, where: str) -> None:
    doc = valid_document()
    mutate(doc)
    with pytest.raises(FactsError) as raised:
        parse_factbook(doc)
    message = str(raised.value)
    assert message.startswith(f"{where}: unknown fields ['notes']")
    assert "Unrendered text." not in message


NESTED = {"url": "example.com", "notes": "Unrendered text."}


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda d: d["facts"][0]["evidence"].update(ref=NESTED), "'ref' must be text, got dict"),
        (lambda d: d["facts"][0]["evidence"].update(type=NESTED), "'type' must be text"),
        (lambda d: d["facts"][0].update(claim=[NESTED]), "'claim' must be text, got list"),
        (lambda d: d["facts"][0].update(id=NESTED), "fact: 'id' must be text"),
        (lambda d: d["facts"][0].update(section=NESTED), "'section' must be text"),
        (lambda d: d["facts"][0].update(status=NESTED), "status must be one of .* got dict"),
        (lambda d: d["profile"].update(status=["approved"]), "status must be one of .* got list"),
        (lambda d: d.update(schema_version=True), "schema_version"),
        (lambda d: d["profile"].update(location=NESTED), "profile: 'location' must be text"),
        (lambda d: d["profile"].update(name=2026), "profile: 'name' must be text, got int"),
        (lambda d: d["projects"][0].update(slug=NESTED), "project: 'slug' must be text"),
        (lambda d: d["projects"][0].update(name=NESTED), "'name' must be text"),
        (lambda d: d["projects"][0].update(status=NESTED), "'status' must be text"),
        (lambda d: d["projects"][0].update(stack=[NESTED]), "stack: every item must be text"),
        (lambda d: d["projects"][0].update(facts=[NESTED]), "facts: every item must be text"),
    ],
)
def test_values_that_are_not_plain_text_are_rejected(mutate: Any, message: str) -> None:
    """A mapping or list inside a text field could hide content that no page renders."""
    doc = valid_document()
    mutate(doc)
    with pytest.raises(FactsError, match=message):
        parse_factbook(doc)


def test_a_misspelt_key_is_reported_instead_of_ignored() -> None:
    doc = valid_document()
    doc["projects"][0]["stak"] = doc["projects"][0].pop("stack")
    with pytest.raises(FactsError, match=r"project 'app': unknown fields \['stak'\]"):
        parse_factbook(doc)


def test_every_unknown_key_is_listed_in_sorted_order() -> None:
    doc = valid_document()
    doc["profile"].update(zeta="x", alpha="y")
    with pytest.raises(FactsError, match=r"profile: unknown fields \['alpha', 'zeta'\]"):
        parse_factbook(doc)


def test_a_non_string_key_is_rejected_with_a_facts_error() -> None:
    doc = valid_document()
    doc["profile"].update({1: "x", "notes": "y"})  # YAML allows keys such as `1:`
    with pytest.raises(FactsError, match=r"profile: unknown fields \['1', 'notes'\]"):
        parse_factbook(doc)


@pytest.mark.parametrize(
    "claim",
    ["Cut response time by 40%.", "Made reports 3x faster.", "Saved the team $12k a year."],
)
def test_claims_that_state_results_need_verifiable_evidence(claim: str) -> None:
    doc = valid_document()
    doc["facts"][1]["claim"] = claim  # evidence type: self
    with pytest.raises(FactsError, match="states a result"):
        parse_factbook(doc)

    doc["facts"][1]["evidence"] = {"type": "measurement", "ref": "dashboard export 2026-10"}
    assert parse_factbook(doc).facts[1].claim == claim


def test_invalid_yaml_is_a_facts_error(tmp_path: Any) -> None:
    path = tmp_path / "facts.yaml"
    path.write_text("facts: [unclosed\n", encoding="utf-8")
    with pytest.raises(FactsError, match="invalid YAML"):
        load_factbook(path)


def test_non_mapping_documents_are_rejected() -> None:
    with pytest.raises(FactsError, match="must be a mapping"):
        parse_factbook(["not", "a", "mapping"])


def test_loader_rereads_the_file_when_it_changes(tmp_path: Any) -> None:
    path = tmp_path / "facts.yaml"
    doc = valid_document()
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    assert load_factbook(path).profile.name == "Test Person"

    doc["profile"]["name"] = "Renamed Person"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    import os

    stat = path.stat()
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000))
    assert load_factbook(path).profile.name == "Renamed Person"


def test_the_profile_headline_is_the_approved_full_stack_fact() -> None:
    """Fact-check of V.7 item 3: the two texts are kept equal by hand, so a test holds them."""
    book = load_factbook(settings.BASE_DIR / "content" / "facts.yaml")
    fact = next(f for f in book.facts if f.id == "profile-headline-full-stack")
    assert fact.status == "approved"
    assert book.profile.headline == fact.claim
