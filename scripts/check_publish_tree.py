"""Check the tree the Pages workflow will publish, before it is packed (ADR-0008).

`actions/upload-pages-artifact` packs `build/` with tar, following hard links, so the tree must
hold exactly what `build_static` wrote: the expected pages, and only regular files with one
link each. A symbolic link or a hard link could put the bytes of a file from outside `build/`
into the published site. Any problem, or any error while looking, fails the check.

Usage (in .github/actions/build-site):
    uv run python scripts/check_publish_tree.py build
"""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

REQUIRED_FILES = (
    "index.html",
    "resume/index.html",
    "work/quizlive/index.html",
    "404.html",
    "resume.pdf",
)
REQUIRED_DIRS = ("static",)


def problems(root: Path) -> list[str]:
    found: list[str] = []
    if not root.is_dir() or root.is_symlink():
        return [f"{root} is not a directory"]
    for name in REQUIRED_FILES:
        path = root / name
        if not path.is_file() or path.stat().st_size == 0:
            found.append(f"{name} is missing or empty")
    for name in REQUIRED_DIRS:
        if not (root / name).is_dir():
            found.append(f"{name}/ is missing")

    def fail(error: OSError) -> None:
        found.append(f"cannot read {error.filename}: {error.strerror}")

    for folder, dirs, files in os.walk(root, onerror=fail, followlinks=False):
        for name in [*dirs, *files]:
            path = Path(folder) / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                found.append(f"{relative} is a symbolic link")
            elif stat.S_ISREG(info.st_mode) and info.st_nlink > 1:
                found.append(f"{relative} is a hard link ({info.st_nlink} names)")
            elif not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                found.append(f"{relative} is not a regular file or folder")
    return found


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: check_publish_tree.py <build folder>")
        return 2
    found = problems(Path(argv[0]))
    for problem in found:
        print(f"build/: {problem}")
    if not found:
        print("build/: the expected pages, regular files only")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
