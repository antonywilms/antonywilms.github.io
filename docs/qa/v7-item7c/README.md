# QA of the QuizLive case study — V.7 item 7c (2026-12-01)

The page `/work/quizlive/` as `manage.py build_static --allow-provisional` writes it to `build/`,
served locally with gzip, as GitHub Pages serves it. The method and tools are those of item 7a
(`docs/qa/v7-item7a/README.md`): Chrome 158, axe-core 4.14.1 and Lighthouse 13.6.0, mobile form
factor with simulated throttling.

## Results

| Check | Result | Criterion |
| --- | --- | --- |
| Horizontal scroll at 320, 360, 390, 768, 1040, 1440 px | none | AC-5 |
| Touch targets under 44 px, at 360 to 1440 px | none (the skip link, hidden until focused, as on every page) | AC-5 |
| axe violations at 320, 390, 1440 px, with and without reduced motion | 0 (Home re-checked: 0) | AC-5 |
| Console errors at every width | 0 | AC-5 |
| Keyboard: Tab order | skip link, brand, the four navigation links, the breadcrumb, Play/Pause, Step forward, Back to Work | QA |
| Keyboard: skip link | Enter moves focus to `#main`; the next Tab reaches the breadcrumb | QA |
| Focus visible | a 2 px outline on every control (blue on light surfaces, amber on navy); the sticky replay bar never covers a focused control | QA |
| Reflow at 200% and 400% zoom (320 × 450 and 320 × 256 px) | no horizontal scroll, nothing clipped | QA |
| Forced colours at 390 px | the figure, the replay's tiles and marks and the phone's outline keep system colours | QA |
| Lighthouse performance, three runs | 95, 100, 98 | AC-5 (>= 95) |
| Lighthouse accessibility, best practices, SEO | 100, 100, 100 in each run | AC-5 |
| LCP | 0.76, 0.84, 0.76 s | AC-5 |
| CLS | 0 in each run | AC-5 |
| Page weight: gzip of the HTML and every same-origin file it loads (`build_static`) | 107.3 KB | AC-5 (200 KB) |
| The résumé PDF, with its new "Case study" link | 27.2 KB, 3 pages | 7b2 checks |

axe leaves the contrast of text on the replay's stage "incomplete" (it cannot compute a colour over
the stage's layers), as on Home since item 6a; those pairs are in `docs/design-system.md`.

## The replay

Stepped through its 29 states at 320, 360, 390 and 1440 px, on Home and on the case study: the
stage and the phone keep one height in every state, nine different phone screens are shown, and
nothing scrolls sideways. After the review, stepped again on the rebuilt site (32 steps, through
the restart) at 360 and 1440 px on both pages: the phone is 240 × 527 px and its four answer rows
58 px each in every state, and each page's stage keeps one height. The stage the case study renders is the same
HTML as Home's, byte for byte (`apps/work/tests/test_quizlive.py`).

## The phone (D7)

The player's phone now reads as a modern smartphone: about 1 : 2.2 (it was 1 : 2.9), a thin even
bezel inside a metal edge, screen corners concentric with the body's, side buttons, a camera pill
and signal and battery in a status bar, and a home indicator. All of it is CSS and empty,
`aria-hidden` elements: a screen reader meets the same words as before. In forced colours the
body keeps a `CanvasText` outline. The phone's four answer rows share one height (58 px): each
row reserves the words of every state it shows, and on the phone a tile's marks share one line
under its words, so no row grows past two lines. They are a picture of a screen, not controls, so
they need not be 44 px touch targets.

## The review (2026-12-01)

The keyboard, focus, zoom and forced-colours rows above come from the end-of-item accessibility
review (Chrome through Playwright; no NVDA or VoiceOver run). The review also evened out the
phone's answer rows (they were 38 to 78 px) and widened the architecture figure from 72 rem
(1152 px), where it now takes the page's width beside its list: the drawing is 576 px wide at
1440 px instead of 353 px.

## Screenshots

`case-390.webp`, `case-1440.webp` (the whole page), `replay-phone-390.webp`,
`replay-phone-1440.webp` (the phone, in the replay's final state), all taken from the build after
the review's fixes (2026-12-01).
