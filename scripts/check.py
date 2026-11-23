"""Run every quality gate CI runs, in the same order. Works on Windows, macOS and Linux.

Usage:
    uv run python scripts/check.py           # everything
    uv run python scripts/check.py --fast    # skip the CSS build and the dependency audits
"""

from __future__ import annotations

import argparse
import os
import shutil

# Runs a fixed list of developer commands; no user input reaches them.
import subprocess  # nosec B404
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Fictitious production values: enough for `check --deploy`, no real secret.
DEPLOY_ENV = {  # nosec B105
    "DJANGO_SETTINGS_MODULE": "config.settings.prod",
    "DJANGO_SECRET_KEY": "ci-only-long-random-looking-value-for-the-deploy-check-0123456789abcdef",
    "ALLOWED_HOSTS": "example.dev",
    "DATABASE_URL": "sqlite:///deploy-check.sqlite3",
    "ADMIN_URL": "ops-check/",
}


def steps(fast: bool) -> list[tuple[str, list[str], dict[str, str]]]:
    npm = shutil.which("npm") or "npm"
    py = [sys.executable]
    result: list[tuple[str, list[str], dict[str, str]]] = []
    if not fast:
        result.append(("Build CSS", [npm, "run", "build:css"], {}))
    # The committed V.5 prototypes must match their sources (copy, facts, templates, CSS).
    # --fast skips it only when the CSS has never been built here.
    if not fast or (ROOT / "static" / "dist" / "site.css").exists():
        result.append(
            (
                "Prototypes up to date (build.py --check)",
                [*py, "docs/prototypes/visual-identity/build.py", "--check"],
                {},
            )
        )
    # The static build needs the built CSS (the manifest storage rejects a missing file).
    if not fast or (ROOT / "static" / "dist" / "site.css").exists():
        result.append(
            (
                "Static build (build_static)",
                # The gate builds with the provisional logos; publishing never does (ADR-0010).
                [*py, "manage.py", "build_static", "--allow-provisional"],
                {"DJANGO_SETTINGS_MODULE": "config.settings.static"},
            )
        )
    else:
        print("Skipping the static build: static/dist/site.css is not built (npm run build:css).")
    result += [
        ("Lint (ruff)", [*py, "-m", "ruff", "check", "."], {}),
        ("Formatting (ruff format)", [*py, "-m", "ruff", "format", "--check", "."], {}),
        ("Types (mypy strict)", [*py, "-m", "mypy", "."], {}),
        ("Security (bandit)", [*py, "-m", "bandit", "-q", "-c", "pyproject.toml", "-r", "."], {}),
    ]
    if not fast:
        result += [
            ("Dependencies (pip-audit)", [*py, "-m", "pip_audit"], {}),
            ("Dependencies (npm audit, allowlist)", [*py, "scripts/npm_audit.py"], {}),
        ]
    result += [
        (
            "Migrations up to date",
            [*py, "manage.py", "makemigrations", "--check", "--dry-run"],
            {},
        ),
        ("Tests with coverage", [*py, "-m", "pytest"], {}),
        (
            "Production configuration (check --deploy)",
            [*py, "manage.py", "check", "--deploy", "--fail-level", "WARNING"],
            DEPLOY_ENV,
        ),
    ]
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--fast", action="store_true", help="skip CSS build and the dependency audits"
    )
    args = parser.parse_args()

    for title, command, extra_env in steps(args.fast):
        print(f"\n==> {title}", flush=True)
        env = {**os.environ, **extra_env}
        completed = subprocess.run(command, cwd=ROOT, env=env, check=False)  # noqa: S603  # nosec B603
        if completed.returncode != 0:
            print(f"\nFAILED: {title}", file=sys.stderr)
            return completed.returncode
    (ROOT / "deploy-check.sqlite3").unlink(missing_ok=True)
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
