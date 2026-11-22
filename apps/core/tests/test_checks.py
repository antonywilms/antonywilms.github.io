from pathlib import Path
from typing import Any

from apps.core.checks import facts_file_is_valid


def test_valid_facts_file_passes() -> None:
    assert facts_file_is_valid(None) == []


def test_missing_facts_file_is_an_error(settings: Any, tmp_path: Path) -> None:
    settings.FACTS_FILE = tmp_path / "missing.yaml"
    [error] = facts_file_is_valid(None)
    assert error.id == "core.E001"


def test_invalid_facts_file_is_an_error(settings: Any, tmp_path: Path) -> None:
    broken = tmp_path / "facts.yaml"
    broken.write_text("schema_version: 99\n", encoding="utf-8")
    settings.FACTS_FILE = broken
    [error] = facts_file_is_valid(None)
    assert error.id == "core.E002"


def test_broken_yaml_is_a_clean_check_error(settings: Any, tmp_path: Path) -> None:
    broken = tmp_path / "facts.yaml"
    broken.write_text("profile: [unclosed\n", encoding="utf-8")
    settings.FACTS_FILE = broken
    [error] = facts_file_is_valid(None)
    assert error.id == "core.E002"
    assert "invalid YAML" in error.msg


# --- copy (ADR-0009) ----------------------------------------------------------------------


def test_valid_copy_passes() -> None:
    from apps.core.checks import copy_is_valid

    assert copy_is_valid(None) == []


def test_copy_citing_an_unknown_fact_is_an_error(settings: Any, tmp_path: Path) -> None:
    from apps.core.checks import copy_is_valid

    (tmp_path / "home.yaml").write_text(
        "home:\n  x: {text: Hi., facts: [no-such-fact]}\n", encoding="utf-8"
    )
    settings.COPY_DIR = tmp_path
    [error] = copy_is_valid(None)
    assert error.id == "core.E003"
    assert "no-such-fact" in error.msg


def test_an_availability_fact_that_changed_shape_is_an_error(settings: Any, tmp_path: Path) -> None:
    from apps.core.checks import copy_is_valid
    from apps.core.tests.content import FACTS, use_content

    use_content(settings, tmp_path, facts=FACTS.replace("up to 15 hours a week", "most evenings"))
    [error] = copy_is_valid(None)
    assert error.id == "core.E004"
    assert "changed shape" in error.msg


def test_the_copy_check_leaves_a_broken_facts_file_to_the_facts_check(
    settings: Any, tmp_path: Path
) -> None:
    from apps.core.checks import copy_is_valid

    settings.FACTS_FILE = tmp_path / "missing.yaml"
    assert copy_is_valid(None) == []


def test_a_missing_copy_file_is_an_error(settings: Any, tmp_path: Path) -> None:
    from apps.core.checks import copy_is_valid

    settings.COPY_DIR = tmp_path
    [error] = copy_is_valid(None)
    assert error.id == "core.E003"
