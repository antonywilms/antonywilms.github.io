# QA of the published résumé — V.7 item 7b1 (2026-11-30)

The page `/resume/` as `manage.py build_static --allow-provisional` writes it to `build/`, served
locally with gzip, as GitHub Pages serves it. The method, the tools and their versions are those of
item 7a (`docs/qa/v7-item7a/README.md`). Chrome 158, axe-core 4.14.1 and Lighthouse 13.6.0 were used,
mobile form factor with simulated throttling.

## Results

| Check | Result | Criterion |
| --- | --- | --- |
| Horizontal scroll at 360, 390, 768, 1040, 1440 px | none (scroll width = viewport at each) | AC-5 |
| Touch targets under 44 px, at the same widths | none | AC-5 |
| axe violations at 360, 390, 1440 px | 0 | AC-5 |
| CSP violations and console errors at every width | 0 | AC-5 |
| Lighthouse performance, three runs | 100, 99, 99 | AC-5 (>= 95) |
| Lighthouse accessibility, best practices, SEO | 100, 100, 100 in each run | AC-5 |
| LCP | 0.75 s in each run | AC-5 |
| CLS | 0 in each run | AC-5 (< 0.05) |
| TBT, simulated | 31, 137, 94 ms | AC-5 |
| Page weight: gzip of the HTML and every same-origin file it loads (`build_static`) | 97.3 KB | AC-5 (200 KB) |
| Transfer, as Lighthouse counts it | 69 KB | — |
| Script on the page | none | AC-5 |

Screenshots: `resume-360.webp` and `resume-1440.webp` in this folder.

## Print (AC-6)

The page printed to A4 from Chrome (`@media print`). The site header, footer and banner are hidden.
The background is white. Each link's address is printed after its words.

- **Breaks:** they fall only between entries (projects, roles) and lines, never inside one; a
  section heading never ends a page.
- **Pages:** the published résumé takes four pages.
- **The trade-off of whole entries:** QuizLive's entry does not fit what is left of page 1, so it
  starts page 2, and the bottom of page 1 stays empty.

A first version laid the sections out as grids. In print, a grid section did not break across
pages: whole sections jumped to the next page and left half a page blank. In print the page is now
plain block flow.
