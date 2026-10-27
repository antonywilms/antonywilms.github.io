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
