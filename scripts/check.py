"""Run every quality gate CI runs, in the same order. Works on Windows, macOS and Linux.

Usage:
    uv run python scripts/check.py           # everything
    uv run python scripts/check.py --fast    # skip the CSS build, the dependency audits,
                                             # the browser tests and Lighthouse CI
"""

from __future__ import annotations

import argparse
import os
import shutil

# Runs a fixed list of developer commands; no user input reaches them.
import subprocess  # nosec B404
import sys
from collections.abc import Callable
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


def playwright_chromium() -> str | None:
    """The Chromium that Playwright installed, or None when it is not installed."""
    try:
        # Imported here: only the full check needs it.
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    with sync_playwright() as playwright:
        path = Path(playwright.chromium.executable_path)
    return str(path) if path.exists() else None


LHCI = ROOT / "node_modules" / ".bin" / ("lhci.cmd" if os.name == "nt" else "lhci")


def steps(
    fast: bool,
    *,
    find_chromium: Callable[[], str | None] = playwright_chromium,
    lhci: Path = LHCI,
) -> list[tuple[str, list[str], dict[str, str]]]:
    npm = shutil.which("npm") or "npm"
    py = [sys.executable]
    result: list[tuple[str, list[str], dict[str, str]]] = []
    if not fast:
        result.append(("Build CSS", [npm, "run", "build:css"], {}))
    # The V.5/V.6 prototypes are frozen (ADR-0010): their generator is no longer checked.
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
    ]
    # The browser tests and Lighthouse CI (ADR-0012) need the build above, Chromium and the npm
    # tools; they run in the full check when those are here, as in CI's browser job.
    # The browser is looked for only in the full check: --fast never starts Playwright's driver.
    if fast:
        print("Skipping the browser tests and Lighthouse CI (--fast).")
    elif find_chromium() is None or not lhci.exists():
        print(
            "Skipping the browser tests and Lighthouse CI: run `uv run playwright install "
            "chromium` and `npm ci` to include them."
        )
    else:
        result += [
            ("Browser tests (Playwright, axe)", [*py, "-m", "pytest", "-m", "e2e", "--no-cov"], {}),
            # Serves build/ like GitHub Pages, refuses to measure without gzip, then runs LHCI.
            ("Lighthouse CI", [*py, "scripts/lighthouse_ci.py"], {}),
            (
                "Lighthouse CI (approved build)",
                [
                    *py,
                    "scripts/lighthouse_ci.py",
                    "--root",
                    "e2e-artifacts/approved-site/build",
                    "--path",
                    "/",
                    "--path",
                    "/work/nutriapp/",
                    "--out",
                    "e2e-artifacts/lighthouse-approved",
                ],
                {},
            ),
        ]
    result += [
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
