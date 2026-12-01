"""The check of the tree the Pages workflow publishes (scripts/check_publish_tree.py)."""

from __future__ import annotations

import importlib.util
import os
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "check_publish_tree.py"


@pytest.fixture(scope="module")
def tree_check() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location("check_publish_tree", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_publish_tree"] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules["check_publish_tree"]


@pytest.fixture
def site(tmp_path: Path, tree_check: ModuleType) -> Path:
    """A synthetic build/ with every expected page."""
    build = tmp_path / "build"
    for name in tree_check.REQUIRED_FILES:
        path = build / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("page", encoding="utf-8")
    (build / "static" / "dist").mkdir(parents=True)
    (build / "static" / "dist" / "site.css").write_text("body{}", encoding="utf-8")
    return build


def test_a_built_site_passes(tree_check: ModuleType, site: Path) -> None:
    assert tree_check.problems(site) == []
    assert tree_check.main([str(site)]) == 0


@pytest.mark.parametrize("name", ["index.html", "resume.pdf", "work/quizlive/index.html"])
def test_a_missing_or_empty_page_fails(tree_check: ModuleType, site: Path, name: str) -> None:
    (site / name).unlink()
    assert tree_check.problems(site) == [f"{name} is missing or empty"]
    (site / name).write_text("", encoding="utf-8")
    assert tree_check.problems(site) == [f"{name} is missing or empty"]


def test_a_missing_static_folder_fails(tree_check: ModuleType, site: Path) -> None:
    (site / "static" / "dist" / "site.css").unlink()
    (site / "static" / "dist").rmdir()
    (site / "static").rmdir()
    assert tree_check.problems(site) == ["static/ is missing"]


def test_a_hard_link_to_a_file_outside_fails(
    tree_check: ModuleType, site: Path, tmp_path: Path
) -> None:
    """A hard link looks like a regular file, but tar would pack the outside file's bytes."""
    outside = tmp_path / "outside-secret.txt"
    outside.write_text("synthetic, not for publication", encoding="utf-8")
    os.link(outside, site / "static" / "copy.txt")
    assert tree_check.problems(site) == ["static/copy.txt is a hard link (2 names)"]
    assert tree_check.main([str(site)]) == 1


def test_a_symbolic_link_fails(tree_check: ModuleType, site: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside.txt"
    outside.write_text("synthetic", encoding="utf-8")
    try:
        (site / "static" / "link.txt").symlink_to(outside)
    except OSError:  # Windows without the symlink privilege
        pytest.skip("this system cannot create symbolic links")
    assert tree_check.problems(site) == ["static/link.txt is a symbolic link"]


def test_a_missing_folder_fails(tree_check: ModuleType, tmp_path: Path) -> None:
    assert tree_check.problems(tmp_path / "nothing") == [
        f"{tmp_path / 'nothing'} is not a directory"
    ]


def test_the_command_needs_one_folder(tree_check: ModuleType) -> None:
    assert tree_check.main([]) == 2
