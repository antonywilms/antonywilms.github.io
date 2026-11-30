# QA of the published Home — V.7 item 7a (2026-11-30)

What `manage.py build_static --allow-provisional` writes to `build/`, served locally. The site is not
public yet, so nothing here was measured on GitHub Pages. Repeat these measurements there after the
first publication.

## Method

- **Browser:** Chrome 158.0.8127.88, headless, driven by Playwright. The scripts live outside the
  repository, so no dependency was added.
- **Accessibility:** axe-core 4.14.1, with the rule sets `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`,
  `wcag22aa` and `best-practice`.
- **Lighthouse:** 13.6.0, mobile form factor, default simulated throttling (4× CPU slowdown,
  slow 4G).
  - Benchmark index of this machine: about 1,635, which is a fast desktop. The 4× slowdown is
    therefore the one Lighthouse intends.
  - Python's `http.server` does not compress responses, and GitHub Pages does. The Lighthouse runs
    used a small local server that gzips text, as Pages does.
- **Screenshots:** this folder, full page, WebP. The Home is `home-<width>.webp` and the 404 page is
  `404-<width>.webp`.

## Results

| Check | Home | 404 | Criterion |
| --- | --- | --- | --- |
| Horizontal scroll at 360, 390, 768, 1040, 1440 px | none | none | AC-1 |
| Touch targets under 44 px | none* | none (fixed, see below) | AC-1 |
| Content that depends on hover | none found (hover only restyles) | — | AC-1 |
| axe violations at 360, 390, 1440 px | 0 | 0 | AC-2 |
| CSP violations and console errors at every width, on load | 0 | 0 | AC-5 |
| The same while the replay and the drawing run (below) | 0 | — | AC-5 |
| Lighthouse accessibility, best practices, SEO | 100, 100, 100 | 100, 100, 100 | AC-3 |
| Lighthouse performance, median of 5 | 93 (range 90–100) | 100 | AC-3: **not met on the Home** |
| LCP, median | 0.79 s | 1.06 s | AC-3 (< 2.0 s) |
| CLS | 0 | 0 | AC-3 (< 0.05) |
| TBT, median, simulated | 323 ms (range 31–414) | 0 | AC-3 proxy for INP |
| Hero layout shift at 320 px with the font 400 ms late, 6 cold loads | 0 in all 6 (was 0.048–0.071) | — | AC-4 |
| `build_static` without `--allow-provisional` | fails only on the five provisional logos | | AC-6 |

\* The script flags the motion toggle's `input` at 158×42 px. The control is its `label`, which is
44 px tall and covers the input, so the target is 44 px.

## Hero series (AC-4)

Six loads at 320 px, each in a new browser context (cold cache), with the web fonts held back 400 ms.
The "before" is the same build with the roman face set back to `swap`.

| Roman face | CLS of the six loads | What moved |
| --- | --- | --- |
| `swap` (before) | 0.0712, 0.0484, 0.0687, 0.0669, 0.0484, 0.0617 | `hero-lead`, its text, `hero-availability` |
| `optional` (now) | 0, 0, 0, 0, 0, 0 | nothing |

## Interaction under the CSP (AC-5)

The built Home at 390 px, with its CSP `<meta>` active. A `securitypolicyviolation` listener and the
console both stayed empty throughout.

- **The drawing:** the sheet's phases changed colour over time. After "Pause animation" all 26 loops
  on the page reported `paused` and the phases held.
- **The replay:** once in view it started on its own (from "Question 3 of 3 · 0 s" to "Question 1 of
  3 · 18 s"). Pause held the clock (17 s, then 17 s two seconds later). Step forward reached the first
  leaderboard: the order changed and the rows that moved slid into place (9 `translateY` writes).

## Fixed in this item


- **The replay reserve:** each replay measured every state with script, forcing a layout per state.
  This was 0.8 s of simulated TBT, and the Home scored 80.
  - Now each changing block holds an invisible copy of every version it shows, in one grid cell
    (`.layers`). CSS sizes it before any script runs.
  - `replay.js` no longer measures the states to reserve room (it lost about 50 lines). The
    leaderboard still reads two row offsets, only to animate a change of rank.
  - The quiz's layout shift went from 0.002–0.004 to 0.0005.
- **The hero heading at 320 px:** it had 5 lines with the metric-matched fallback and 6 with the
  web font. A late swap moved the page by 44 px (CLS 0.066).
  - The preloaded roman face is now `font-display: optional`.
  - With a normal connection the font is still used on the first visit: it arrived at 80 ms, before
    the first paint at 456 ms.
- **The 404 page's link:** it was 22 px tall and is now a 48 px button.
- **The phone tile's edge (review round 1):** marking the player's answer changed the tile's border
  from 1 to 2 px (3 px in forced colours), outside the reserved room.
  - The edge now keeps one width in every state, and only its colour marks the answer.
  - Stepping through the replay's 30 states at 320, 360 and 1440 px, with and without forced
    colours, the phone tiles, the host tiles, the result and the leaderboard kept one position and
    size.
  - With the old rules injected, they took 4 different layouts (7 in forced colours).

## Open finding: the Home's first layout

The remaining simulated TBT does not come from the script or from the invisible copies.

- **Without `replay.js`:** emptied, the Home scored the same (median 90, TBT 427 ms).
- **Without the 53 invisible copies:** stripped from the built HTML, with the same initial state and
  the same resources, the Home scored median 94 (TBT 277 ms) against 93 (TBT 323 ms) with them,
  inside the run-to-run spread. The copies add about 15 ms to the first layout (153–169 ms without
  them, 173–184 ms with them).

- **What a trace shows:** the first layout of the page takes 170–220 ms on this desktop without any
  slowdown. About 87 ms of that is text shaping (338 text runs) and the rest is block layout.
- **Variants measured:** none of these changed it:
  - no `:has()`;
  - no container queries;
  - no `local()` fallback fonts;
  - no `text-wrap: pretty`;
  - no animations (this one only cut style recalculation, from about 95 to about 25 ms).
- **Why the score swings:** Lighthouse simulates the slow phone from the trace. When that layout
  lands before the first contentful paint it does not count toward TBT (21 ms, score 100). When it
  lands after, it does (300–460 ms, score 89–93).
- **Real throttling:** with real CPU and network throttling (`--throttling-method=devtools`) the TBT
  is 40–100 ms, but the LCP reads 2.9–3.4 s.

Next step, as its own item:

1. Profile the first layout on a real mid-range Android phone and on GitHub Pages.
2. Then decide whether to cut it, for example by rendering the sections below the first screen
   later (`content-visibility`), or to accept it.
