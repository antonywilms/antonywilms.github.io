# ADR-0011: The résumé PDF is made with WeasyPrint at build time

- **Status:** Accepted
- **Date:** 2026-11-30

## Context

The résumé exists as a page, `/resume/` (item 7b1), and recruiters also expect a file they can
attach to an application. The file must say exactly what the page says (ADR-0002): a PDF typed
by hand, or exported once from a browser, drifts from `content/facts.yaml` the day a fact
changes. The published site is static files on GitHub Pages (ADR-0008), so nothing can make the
file when someone asks for it.

## Decision

`build_static` publishes `/resume.pdf`, rendered by WeasyPrint from the same template, copy and
print stylesheet as `/resume/`.

- **One source.** The view `resume_pdf` renders `core/resume.html` with `is_pdf` (no download
  button, a last line with the build date) and hands the HTML to WeasyPrint. The page's
  `@media print` rules are the PDF's layout, so printing the page and opening the PDF give the
  same résumé.
- **Build-time only.** WeasyPrint and pypdf are development dependencies. The route exists only
  where `RESUME_PDF` is on: the static build, the local preview and the tests. Production
  settings leave it off, so a server without WeasyPrint never advertises a download it cannot
  make (`reverse()` fails, and the link is not drawn).
- **A closed reader.** WeasyPrint reads files through `apps.core.pdf`: a URL on `SITE_ORIGIN`
  (same scheme, host and port) under `STATIC_URL`, with a stylesheet, font or image suffix,
  resolved inside the collected `STATIC_ROOT` (in the preview, the static source folders). Any
  other URL, `file:` included, or a missing file, stops the render. The metric-matched fallback
  fonts (`src: local("Arial")`) are declared for the screen only, so print never asks for a
  system font file.
- **Checked as a reader opens it.** `check_pdf` opens the written file with pypdf: A4 pages, at
  most four, a size budget, a title and a language, selectable text, every font embedded as a
  subset (a font only named is replaced by the reader), only the site's fonts (a system font
  means a fallback crept in), and every link an absolute `https:` or `mailto:` address, none on
  the test host.
- **Pango everywhere the build runs.** CI installs it on a fixed Ubuntu image; locally the README
  gives the steps for each system. Without it the build stops with those steps; the PDF is never
  skipped, so the local gate and CI check the same thing.

## Alternatives considered

- **Print to PDF with headless Chrome (Playwright)** — the closest to what a reader sees, but a
  browser download in CI and a second rendering stack to keep; WeasyPrint is a Python
  dependency locked by uv (ADR-0004) and renders this stylesheet faithfully.
- **A PDF-only template or stylesheet** — a second copy of the résumé's layout that would drift
  from the page.
- **A PDF made by hand and committed** — drifts from the facts (ADR-0002).
- **Generating the PDF on request** — there is no server (ADR-0008).

## Consequences

- A native library joins the setup (README, "The résumé PDF"): Windows needs MSYS2.
- CI takes a few seconds longer (the apt step and one render per build test).
- The future publishing workflow must install Pango too, install the `dev` group (it runs
  `build_static`), and build without `--allow-provisional`. A future server in production (v2)
  installs with `uv sync --no-dev`: WeasyPrint and pypdf never reach it.
- New transitive dependencies (fontTools, Pillow, tinycss2, cssselect2, pydyf, cffi, brotli,
  zopfli, pyphen, tinyhtml5) are audited like any other (`dependency-auditor`, pip-audit).
