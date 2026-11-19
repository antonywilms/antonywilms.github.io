# Design system (V.4)

The shared foundation of the visual identity. The three V.5 prototype directions are built on top
of it and may vary only what section 12 allows. Tokens live in
[`assets/css/input.css`](../assets/css/input.css); the specimen is
[`design-system/specimen.html`](design-system/specimen.html) (run `npm run build:css` first, then
open the file in a Chromium-based browser).

V.6 chose the combined direction of prototype round 2;
[ADR-0006](adr/0006-visual-identity.md) records it with these tokens, the fonts and their
licences. Section 12 and the V.5 notes below stay as the record of how the directions were set
up.

## 1. Position

The site should read as precise engineering work with a real origin, not as a template. Character
comes from one text face with a mono annotation voice, exact proportions, thin rules and one red
accent, never from shadows, gradients, glass or animation. The drawing motif appears only where it
annotates real software (a numbered figure, labels on the demo, the server log, a title block of
build data), because that is where an engineer's habit of labelling parts carries information.

## 2. Files

| File | What it is |
| --- | --- |
| `assets/css/input.css` | `@font-face`, all tokens (`@theme static`), dark theme, user-preference guards, base rules, component classes |
| `static/fonts/aw-*.woff2` | Four subset font files (section 5) |
| `static/fonts/LICENSE-IBM-Plex-Sans.txt`, `LICENSE-IBM-Plex-Mono.txt` | SIL Open Font License 1.1, verbatim from the packages (line endings normalised to LF) |
| `static/favicon.svg` | Monogram on a tile, follows the colour scheme |
| `static/img/monogram.svg` | Monogram without a tile, accent crossbar, view box cropped to cap and base lines |
| `static/favicon.ico`, `static/img/favicon-32.png`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` | Raster fallbacks of the favicon (V.6, section 8) |
| `static/img/social-card.png` | The 1200 × 630 social card (V.6, section 8) |
| `docs/design-system/raster-assets.mjs` | Generates the six raster files above from the facts, the tokens, the roman font and the two SVGs |
| `templates/base.html` | Preloads `aw-sans-roman.woff2` and links the favicon |
| `docs/design-system/specimen.html` + `specimen.css` | Static specimen; every contrast pair is a measurable element |

The theme follows the system (D4); there is no toggle (D5). If a value is not a token, no utility
exists for it: `@theme` clears Tailwind's default colours, font weights, font sizes, leading,
tracking, max-widths (`--container-*`), radii, shadows, blurs, eases and animations, and removes
the serif stack (`--font-serif: initial`). It also points Tailwind's own defaults at the tokens:
`--default-font-family` and `--default-mono-font-family` at the two families, and
`--default-transition-duration` / `--default-transition-timing-function` at `--duration-fast` and
`--ease-out`, so any `transition-*` utility starts from the motion tokens. The theme block is
`static`, so every token is emitted in `site.css` even when no utility uses it, and the specimen and
V.5 prototypes can read it through `var()`.

Tailwind is imported with `source(none)` and scans only `templates/` and `apps/`. Without that it
scanned the whole repository and built classes such as `.mt-[13px]` from words in agent prompts and
research notes. A check run after every change in V.4 lists each class used in `templates/` and
finds it in `site.css`, and finds no arbitrary-value (`[…]`) selector in the build.

The F0 scaffold templates (`base.html`, `core/home.html`, `partials/`) use only these tokens and
component classes. Their structure is unchanged; the project card on the home page is still built
from spacing and border utilities and becomes a component in V.7.

## 3. Colour

Values are OKLCH (as written in `input.css`) with the sRGB hex the browser paints. All values are
inside the sRGB gamut, so no browser gamut-maps them differently.

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `canvas` | `oklch(0.972 0.006 85)` `#f8f5f1` | `oklch(0.205 0.03 255)` `#0e1825` | Page background: paper / blueprint ink |
| `surface` | `oklch(0.988 0.004 85)` `#fcfbf8` | `oklch(0.24 0.032 255)` `#15202e` | Demo panel, figure frame (a sheet on the table) |
| `inset` | `oklch(0.945 0.008 85)` `#efece7` | `oklch(0.18 0.026 255)` `#0a121d` | A pane inside a panel (player screen), secondary-button hover |
| `ink` | `oklch(0.25 0.018 255)` `#1c222a` | `oklch(0.93 0.012 85)` `#ebe7df` | Text, links, callout balloons |
| `muted` | `oklch(0.47 0.016 255)` `#555b64` | `oklch(0.75 0.022 250)` `#a4afbc` | Secondary text, captions, labels, log sequence numbers |
| `line` | `oklch(0.87 0.008 85)` `#d7d4ce` | `oklch(0.33 0.03 255)` `#2b3645` | Hairlines between rows and sections. Decorative only: never the only edge of a control |
| `line-strong` | `oklch(0.6 0.012 255)` `#7b8187` | `oklch(0.56 0.03 255)` `#697686` | Edges that identify a component (secondary button, panel frame, state label, title block) |
| `accent` | `oklch(0.53 0.19 33)` `#c12b09` | `oklch(0.72 0.15 38)` `#f27f5c` | The redline: primary action fill, focus ring, live dot, key log entry, link hover, draft badge |
| `accent-strong` | `oklch(0.46 0.155 33)` `#9c2911` | `oklch(0.79 0.12 42)` `#fca07c` | Primary button hover |
| `accent-on` | `oklch(0.988 0.004 85)` `#fcfbf8` | `oklch(0.205 0.03 255)` `#0e1825` | Text on the accent |
| `focus` | `var(--color-accent)` | (follows the accent) | `:focus-visible` outline |
| `correct` | `oklch(0.48 0.11 150)` `#246e3a` | `oklch(0.78 0.12 150)` `#7ccd8e` | Demo: correct answer (with ✓ and the word) |
| `correct-fill` | `oklch(0.86 0.08 150)` `#ace0b6` | `oklch(0.38 0.08 150)` `#1d4e2b` | Demo (V.6 round 2): fill of the revealed right option. A tint, never the only mark: the option keeps its `correct` edge, the ✓ and the word |
| `correct-on` | `oklch(0.3 0.07 150)` `#0d371a` | `oklch(0.95 0.03 150)` `#e1f5e4` | Text on `correct-fill` (the option name and "✓ Correct") |
| `choice` | `var(--color-ink)` | (follows `ink`) | Demo (V.6 round 2): 2 px edge of the player's own option, so "chosen" and "correct" stay apart on the same option |
| `incorrect` | `oklch(0.47 0.1 15)` `#8a4148` | `oklch(0.76 0.07 10)` `#d99fa7` | Demo: wrong answer (with ×, the word and a line-through) |
| `pending` | `oklch(0.5 0.1 70)` `#875814` | `oklch(0.8 0.1 80)` `#e0b771` | Demo: waiting, timer running (with … and the word) |
| `live` | = accent | = accent | State label for a real, connected demo (F4 only) |
| `replay` | = ink | = ink | State label for the scripted replay |
| `selection` | `oklch(0.88 0.06 45)` `#faccb7` | `oklch(0.38 0.07 40)` `#613425` | `::selection` background |
| `backdrop` | `oklch(0.25 0.018 255 / 0.6)` | `oklch(0.12 0.02 255 / 0.7)` | Reserved for a future dialog scrim; opaque `canvas` under `prefers-reduced-transparency` |

The dark theme is not an inversion. The paper becomes the ink colour (warm, hue 85) and the ink
becomes the ground (cool blue, hue 255, raised chroma). The accent moves lighter and slightly
towards orange, with less chroma, so it does not vibrate on blue. The state colours keep their
hues and swap lightness.

### 3.1 The accent: two candidates, one choice

| Candidate | Light | Dark | Text on canvas (L / D) | Text on the fill (L / D) |
| --- | --- | --- | --- | --- |
| **Redline vermilion** (chosen) | `oklch(0.53 0.19 33)` `#c12b09` | `oklch(0.72 0.15 38)` `#f27f5c` | 5.34 / 6.77 | 5.61 / 6.77 |
| Blueprint blue | `oklch(0.5 0.115 245)` `#1868a0` | `oklch(0.76 0.11 230)` `#5dbee9` | 5.48 / 8.51 | 5.75 / 8.51 |

**Why the redline:** on a mechanical drawing, engineering changes are marked in red (the
redline), and coordinating engineering changes across plants is part of Antony's current role
[`career-electrolux-scope`], so the one accent marks only what to act on and what changed. Blue passed contrast too, but it sits in the
blue-violet default of generated sites and dev-tool pages, and "blueprint" is the costume version
of the drawing story (trap 11). Inspection green was not used as the accent because it is needed
for "correct" in the demo.

Accent budget: the primary button, the focus ring, the live dot, the key entry of the server log,
link underlines on hover, the draft badge (local preview only) and the monogram's crossbar. Not
for headings, icons, backgrounds or decoration.

When a "Live" label (F4) and the primary button share a first screen, the single primary action
keeps the only accent fill. The live label is then drawn as it always is: a 1 px accent border and
an 8 px accent dot around ink text, never a filled accent label, so the eye still lands on one
filled shape.

`line-strong` is the edge that WCAG 1.4.11 (non-text contrast) relies on: the secondary-button
edge, the state-label border, the panel edge, the title-block border and the link underline (with
the underline, links do not depend on colour). Its two lowest pairs, 3.34:1 on `inset` (light) and
3.55:1 on `surface` (dark), are tripwires: they are in the specimen's `data-pair` set, so any
change to `line-strong`, `inset` or `surface` that drops them under 3:1 fails the check.

### 3.2 States without colour

| State | Colour | Also carried by |
| --- | --- | --- |
| Correct | `correct` (and, from V.6 round 2, the `correct-fill` tint on the revealed option) | ✓ glyph (hidden from screen readers) + the word "Correct"; on an option also its `correct` edge |
| The player's choice (round 2) | `choice` (= ink) | A 2 px edge instead of 1 px and the words "Your answer", before and after the reveal ("✓ Correct · Your answer" when the choice is right) |
| Wrong | `incorrect` | × (U+00D7) + the word "Wrong" + line-through on the option |
| Waiting / timer running | `pending` | … + the words ("Waiting · 3 of 5 answered") + the timer value |
| Simulated replay | `replay` (ink) | Dashed border, hollow dot, the words "Simulated replay · synthetic players" |
| Live (F4 only) | `live` (accent) | Solid border, filled dot, the word "Live" |

**Dashed has one meaning: not real yet.** It marks what is simulated (the replay's state label)
or not approved (the local-preview draft badge), borrowing the drawing convention for things not
physically there (phantom and hidden lines). No other component uses a dashed line. Both dots are drawn with borders, not backgrounds, so they survive forced-colours
mode. IBM Plex has no U+2717 (✗), which appears in `docs/copy/home.md` only as notation in the
replay script table; the demo renders × instead.

## 4. Type

### 4.1 Families

| Role | Family (as named in CSS) | Source font | Files | Weights |
| --- | --- | --- | --- | --- |
| Text: every word you read, headings, buttons, numbers | **AW Sans** | IBM Plex Sans Variable 3.000 (`wght` 400–600, `wdth` pinned at 100) | `aw-sans-roman.woff2`, `aw-sans-italic.woff2` | 400, 500, 600 (+ italic) |
| Annotation: labels, callout numbers, the log, the title block, key labels | **AW Mono** | IBM Plex Mono 2.005 | `aw-mono-regular.woff2`, `aw-mono-medium.woff2` | 400, 500 |

Two families, four files, weights 400/500/600 only. The third voice is the italic (titles and
terms, never a paragraph). Mono is never body text. `font-synthesis: none` is set so the browser
never fakes a bold or an italic.

**Why the subsets are renamed.** IBM Plex is licensed under the SIL OFL 1.1 with the Reserved Font
Name "Plex" (line 1 of `static/fonts/LICENSE-IBM-Plex-Sans.txt`: "Copyright © 2017 IBM Corp. with
Reserved Font Name "Plex""). The OFL defines a "Modified Version" as "any derivative made by
adding to, deleting, or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a new environment" (lines
39–42 of the same file), which covers a subset converted to WOFF2. Condition 3 (lines 63–66) says
no Modified Version may use the Reserved Font Name without written permission, and that this
applies to "the primary font name as presented to the users". The subsets therefore carry the names "AW Sans" and "AW Mono" (name IDs 1, 3,
4, 6, 16, 17 and the instance names); the copyright (ID 0), trademark (ID 7) and licence (IDs 13,
14) records are kept unchanged, and the licence text sits next to the files.

### 4.2 Evaluation

| Candidate | Licence | Evidence | Verdict |
| --- | --- | --- | --- |
| **IBM Plex Sans + IBM Plex Mono** | OFL 1.1 (`static/fonts/LICENSE-*.txt`) | One superfamily designed together, so the mono annotations sit on the same skeleton and x-height (516/1000) as the text. Digits are **tabular by default** in both (every figure advances 600 units, measured), with a slashed zero available through `zero`. Covers every character in `content/facts.yaml` and `docs/copy/*.md` except ✗. Squared, engineered curves read as drawing-office lettering without imitating it. Subset: roman 26,984 B, italic 29,236 B, mono 12,284 B and 12,568 B | **Chosen** |
| Inter | OFL 1.1 ([LICENSE.txt](https://github.com/rsms/inter/blob/master/LICENSE.txt)) | QuizLive itself uses Inter; the portfolio must not look like its sibling, and Inter alone is the default voice of generated sites (11.6) | Rejected |
| Geist + Geist Mono | OFL 1.1 ([OFL.txt](https://github.com/vercel/geist-font/blob/main/OFL.txt)) | A product typeface closely tied to one dev-tool platform's brand; signals the shared dev-tool skeleton the research warns about (trap 5) | Rejected |
| JetBrains Mono | OFL 1.1 ([OFL.txt](https://github.com/JetBrains/JetBrainsMono/blob/master/OFL.txt)) | Excellent for code, but a second design family next to the text face; the annotations would not share the text face's proportions | Rejected for the mono role |
| Source Serif | OFL 1.1 ([LICENSE.md](https://github.com/adobe-fonts/source-serif/blob/release/LICENSE.md)) | Good long-form text face for direction C, but a serif text face plus a mono is still two families, and the rule leaves no room for a third; a serif weakens the engineering reading | Not used; C varies emphasis within Plex instead |

Not measured: Inter, Geist, JetBrains Mono and Source Serif were assessed on their published
character and licence, not downloaded and subset; their sizes are not compared here. Their licence
files were checked to exist at the linked addresses on 2026-11-16.

### 4.3 Sources, versions, hashes

Downloaded on 2026-11-16 from the foundry's official npm packages (repository
`github.com/IBM/plex`). The tarballs were fetched directly and extracted; nothing was installed.
Both packages' `package.json` declare `"scripts": {"postinstall": "ibmtelemetry
--config=telemetry.yml"}` with a dependency on `@ibm/telemetry-js`; because nothing was installed,
that script never ran. Each tarball matched the registry's
`dist.integrity` (SHA-512).

| Package | Tarball | SHA-256 of the tarball |
| --- | --- | --- |
| `@ibm/plex-sans-variable` 0.2.0 | `https://registry.npmjs.org/@ibm/plex-sans-variable/-/plex-sans-variable-0.2.0.tgz` | `6deffdab81404ee07dbe8d3044a8540aa0c3f02ca94996936f5dc55e11de4c20` |
| `@ibm/plex-mono` 2.5.0 | `https://registry.npmjs.org/@ibm/plex-mono/-/plex-mono-2.5.0.tgz` | `55b5ffcfcd5e9db36ef2070b2b07a573434ca02c6f3be2b921c0b88fff29acad` |

| Original file (inside the package) | Font version | SHA-256 |
| --- | --- | --- |
| `fonts/complete/ttf/IBM Plex Sans Var-Roman.ttf` | 3.000 | `3ed3ea3b1b3854afdf3306e9ab60773ec03cd7466bf0017131c166d943408713` |
| `fonts/complete/ttf/IBM Plex Sans Var-Italic.ttf` | 3.000 | `ad691c8be9352a5c024e3d158856b3a073841280347c25bfba2ce75cc349b7ad` |
| `fonts/complete/woff2/IBMPlexMono-Regular.woff2` | 2.005 | `ba204497f16b6d334cee9d1e963a831b73e3a56e1d6300a8489d18df7214b350` |
| `fonts/complete/woff2/IBMPlexMono-Medium.woff2` | 2.005 | `33faf307fa6031fb4062276d7320a6d632de890cbb347576fd80cfa01077bc25` |
| `LICENSE.txt` (identical in both packages) | — | `7e6b2818edbd8f6a01ae80641cc8f16a51080d08fb4e532be3a0b6f74adb07da` |

| Subset file | Bytes | Glyphs | SHA-256 |
| --- | --- | --- | --- |
| `static/fonts/aw-sans-roman.woff2` | 26,984 | 232 | `a6392111c6e84b88d6b40607feefaa8bf584a37f230970dcef784aa921c3116a` |
| `static/fonts/aw-sans-italic.woff2` | 29,236 | 232 | `9688aab2713fe113aef130c255a44d9687aaf868ad56a47b73e6aca6e6d704f2` |
| `static/fonts/aw-mono-regular.woff2` | 12,284 | 231 | `953197eedabf09121f602f4a56fffa1bb4aaa0de78ef8a69c062136fc4985489` |
| `static/fonts/aw-mono-medium.woff2` | 12,568 | 231 | `4a5a0211c97b8d5ca23ab9a5d8d4171bd29583d07ec82b7b9710fa4a656ef95c` |
| **Total** | **81,072** (79.2 KiB) | | Budget: ≤ 100 KB |

### 4.4 How the subsets were made

Run once with fonttools 4.68 through `uvx` (no project dependency):

```bash
# Variable fonts: keep wght 400-600, pin the width axis.
uvx --from "fonttools[woff]" fonttools varLib.instancer "IBM Plex Sans Var-Roman.ttf" wght=400:600 wdth=100 -o roman.ttf
uvx --from "fonttools[woff]" fonttools varLib.instancer "IBM Plex Sans Var-Italic.ttf" wght=400:600 wdth=100 -o italic.ttf
# Then, for roman.ttf, italic.ttf, IBMPlexMono-Regular.woff2 and IBMPlexMono-Medium.woff2:
uvx --from "fonttools[woff]" pyftsubset <in> --flavor=woff2 \
  --unicodes="U+0020-007E,U+00A0-00FF,U+2009,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2022,U+2026,U+202F,U+2032,U+2033,U+2190-2193,U+2212,U+2264,U+2265,U+2713" \
  --layout-features=kern,liga,calt,ccmp,locl,mark,mkmk,zero,tnum,lnum,case \
  --name-IDs=0,1,2,3,4,5,6,7,13,14,16,17 --name-languages='*' --output-file=<out>
# Finally, rename name records to "AW Sans" / "AW Mono" (section 4.1); IDs 0, 7, 13, 14 untouched.
```

Coverage was checked by a script that reads every character of `content/facts.yaml` and
`docs/copy/*.md`: beyond Basic Latin and Latin-1 the copy uses – — → ✓ ✗; all are covered except ✗
(not in Plex). Typographic quotes, bullet, ellipsis, primes, minus, thin and narrow no-break spaces,
arrows and ≤ ≥ are included for the copy that V.5 will write. Hinting is kept (about 4 KB a file)
because many readers are on Windows, where hinting still sharpens 12–14 px mono labels. Features
kept in the result: `kern` and `liga` (sans), `zero` (both). Plex has no `tnum` table because its
figures are already tabular.

### 4.5 Metric-matched fallbacks

Until a web font arrives the page uses a local font scaled to the same metrics, so the swap moves
nothing (CLS target < 0.05). Values come from the fonts' `hhea` tables and the average advance
width of the site's own copy (each character weighted by how often it appears in
`content/facts.yaml` and `docs/copy/*.md`), measured on static instances of the variable font at
`wght` 400 and 600:

| Fallback face | Weights | Local font | `size-adjust` | `ascent-override` | `descent-override` | `line-gap-override` |
| --- | --- | --- | --- | --- | --- | --- |
| `AW Sans Fallback` | 400 | Arial (Windows, macOS, iOS) | 101.92% | 100.56% | 26.98% | 0% |
| `AW Sans Fallback` | 500 (V.5) | Arial | 104.13% | 98.44% | 26.41% | 0% |
| `AW Sans Fallback` | 600 | Arial Bold | 98.04% | 104.55% | 28.05% | 0% |
| `AW Mono Fallback` | all | Courier New (Windows, macOS, iOS) | 99.98% | 102.52% | 27.5% | 0% |

The 500 face was added in V.5 (carried-forward item in 13.1): Arial has no medium, so regular
Arial is scaled to the wider advance of a static Plex instance at `wght` 500, measured with the
same copy-weighted method (direction B sets its headings at 500, and every direction sets the
quiz question at 500).

The bold face matters: `font-synthesis` is off, so without it every 600 heading fell back to
Arial *regular*. The first V.4 value (102.12%) was read from the variable font's default master and
is replaced by 101.92%, measured on a static 400 instance (the value the `performance-reviewer` agent found).

Measured in Chrome on the home page (local preview, 48 text blocks), comparing the page with the
web fonts against the same page with every `.woff2` request blocked so the fallback faces render:

| Width | Page height, web font | Page height, fallback | Blocks that change height |
| --- | --- | --- | --- |
| 390 px | 4,943 px | 4,943 px | 0 |
| 768 px | 3,159 px | 3,159 px | 0 |
| 1024 px | 3,137 px | 3,137 px | 0 |
| 1440 px | 3,137 px | 3,137 px | 0 |

As controls, unadjusted Arial changes the page height by −56 px at 390 px, −50 px at 768 px and
−28 px from 1024 px (one or two blocks re-wrap), the size of shift the visual review saw. The
`<h1>` measures 273 px wide in Plex 600, 277 px in the bold fallback in `input.css` and 264 px with
regular Arial at 101.92%.

Plex: ascent 1025, descent 275, line gap 0 (per 1000), `USE_TYPO_METRICS` off, so Windows and macOS
use the same values. Limit: Android has no Arial; there the stack falls through to `system-ui`
(Roboto) without overrides. Only `aw-sans-roman.woff2` is preloaded.

### 4.6 Type scale

Rem values at a 16 px root. Body is 17/28: Plex Sans has a moderate x-height and reads best one
step above 16 px.

| Token | Size / line height | Weight | Tracking | Use |
| --- | --- | --- | --- | --- |
| `text-5xl` | 56 / 62 px | 600 | `tracking-display` −0.02em | Reserved for a display-led direction (C) |
| `text-4xl` | 44 / 52 px | 600 | −0.02em | `<h1>` from 640 px (`sm:text-4xl`) |
| `text-3xl` | 36 / 44 px | 600 | −0.02em | `<h1>` below 640 px; timer readout |
| `text-2xl` | 30 / 38 px | 600 | `tracking-heading` −0.01em | Section opener |
| `text-xl` | 24 / 32 px | 600 | −0.01em | `<h2>` |
| `text-lg` | 20 / 30 px | 400; 500 for the quiz question; 600 for `<h3>` | 0 | Headline, lead, the quiz question, `<h3>` |
| `text-base` | 17 / 28 px | 400; 500 for buttons and labels | 0 | Body |
| `text-sm` | 14 / 22 px | 400 | 0 | Captions, callout list; mono: the log; the header (wordmark and navigation) below 400 px |
| `text-xs` | 12 / 16 px | 400 or 500 (mono only) | `tracking-label` 0.04em when uppercase | Mono labels: state label, annotation, title-block labels, keys |

One rule for the `<h1>`: `text-3xl tracking-display sm:text-4xl`. Headings `h1`–`h4` get weight
600 from the base layer. The scale carries its own line heights; the only leading token is
`leading-tight` (1.25) for one-line controls such as buttons (`leading-none` is Tailwind's static
`1`, used by the wordmark).

Rules: text below 14 px is mono only; uppercase only for title-block labels and the draft badge;
`tabular-nums` (or `.readout`) on every number that changes; `slashed-zero` for codes (PIN, commit).

## 5. Grid, measure and spacing

- **Measure:** `--container-measure` 42 rem (672 px), about 70 characters at the body size.
  Utility `max-w-measure` (also the scaffold's `<main>` until V.7). Only the demo panel and
  diagrams go wider. These two are the only `max-w-*` tokens; Tailwind's `max-w-3xl` and the rest
  are cleared.
- **Page:** `--container-wide` 76 rem (1216 px), utility `max-w-wide`; side margins 16 px below
  640 px, 24 px from 640 px, **12 px below 360 px** (V.5). Breakpoints are Tailwind's (`sm` 640,
  `md` 768, `lg` 1024, `xl` 1280) plus two named tokens added in V.5 for narrow phones:
  `--breakpoint-xs` 25 rem (400 px) and `--breakpoint-2xs` 22.5 rem (360 px). Plain CSS cannot
  read a custom property in a media query, so the prototypes write `(width < 25rem)` and
  `(width < 22.5rem)`; Tailwind templates use the `max-xs:` and `max-2xs:` variants.
- **Header below 400 px:** one row in every direction. Below `xs` the wordmark and the
  navigation step down to `text-sm`, the links lose their gaps and keep 4 px of inner space
  (each still a 44 × 44 px target); below `2xs` the inner space is 2 px and the page margin
  12 px. Measured at 320 px: wordmark 88 px + 8 px + four links 196 px = 292 px of 296 px.
- **1440 px:** twelve columns, 24 px gutters inside 1216 px. Hero: text in five columns, the demo
  panel in seven, state label level with the headline.
- **390 px (and 360):** one column. Name, headline, availability line and "Email me", then the
  panel in its compact state with label, question and timer visible before scrolling. V.5 measures
  the exact heights.
- **Spacing:** Tailwind's 4 px rhythm unchanged, plus `--spacing-tap` 44 px (utilities `min-h-tap`,
  `min-w-tap`). Every interactive element that is not an inline link in running text reaches 44 ×
  44 px.
- **Radii:** `rounded-sm` 2 px (buttons, labels, options, the skip link), `rounded-card` 4 px
  (panel, figure frame). There is no third radius. `rounded-full` only for circular markers (callout balloons, state dots).
  No pills.
- **Rules and elevation:** `--rule` 1 px, `--rule-strong` 2 px, `--focus-offset` 2 px. Elevation is a change of surface
  plus a rule; there are no shadow tokens.

## 6. Motion

| Token | Value | Use |
| --- | --- | --- |
| `--duration-instant` | 100 ms | Hover colour changes on `btn` and `link` (set in the components) |
| `--duration-fast` | 150 ms | Default for `transition-*` utilities (`--default-transition-duration`) |
| `--duration-base` | 200 ms | A state change in the demo (an answer marked, a label switching) |
| `--duration-slow` | 250 ms | The ceiling: leaderboard rows re-sorting |
| `--ease-out` | `cubic-bezier(0.22, 1, 0.36, 1)` | Everything that responds to the reader |
| `--ease-in-out` | `cubic-bezier(0.65, 0, 0.35, 1)` | Only an element travelling from one place to another (a row moving rank) |

Rules:

1. Nothing moves on load except the demo, and the demo starts in a readable state.
2. Content is never hidden pending script or animation; no-JS shows the final state.
3. No animation on keyboard-initiated actions (focus moves, skip link, keyboard toggles): they
   respond at once.
4. One moving region per screen.
5. No spring. An overshoot adds motion without information, and a reader judging care should see
   a stable final state; ease-out gives the same responsiveness.
6. `prefers-reduced-motion: reduce` sets every duration token to 0 and ends every transition and
   animation globally; the demo then shows its final state (V.5 implements the demo side).
7. `prefers-reduced-transparency: reduce` makes `backdrop` opaque; nothing else is translucent.
8. `prefers-contrast: more` raises `muted` to `ink` and `line` to `line-strong`.
9. Transitions name their properties. `btn` and `link` transition colours only, never
   `outline-color`, so the focus ring appears at once.

## 7. Focus and forced colours

`:focus-visible` draws a 2 px solid `focus` outline offset by `--focus-offset` (2 px): an outline, not a
box-shadow, so forced-colours mode replaces it with the system colour instead of removing it. It
measures at least 4.93:1 against every surface it can sit on (section 11). The title block's
hairlines are backgrounds, so forced-colours mode switches them to `CanvasText` borders.

## 8. Wordmark and monogram

**Wordmark.** The name set in AW Sans, no drawn logo: weight 600, tracking −0.01em at header size
(`.wordmark`, 17 px, `leading-none`, inside a 44 px target; 14 px below 400 px, section 5), −0.02em at display sizes (`<h1>`,
`text-3xl`/`text-4xl`). Always `ink`; never uppercase, never mono, never in the accent, never with
the monogram beside it in the header.

**Monogram.** "AW" drawn by geometry: one zigzag where the A's right leg is the W's first stroke,
every stroke on the same slope (5 across, 16 up), the W's middle apex lower than the cap line, all
terminals cut flat at the cap and base lines by a clip path. Paths only, no text, so it does not
depend on any font.

- `static/favicon.svg`: on a 3-unit-radius tile; ink tile with paper strokes in light, paper tile
  with blueprint strokes in dark (`prefers-color-scheme` inside the SVG). Stroke 3 units on a 32
  grid (1.5 px at 16 px); legible at 16 px (checked in Chrome at 16, 32 and 128 px).
- `static/img/monogram.svg`: no tile, lighter stroke (2.4 units), the crossbar in the accent, view
  box cropped to the cap and base lines so it aligns with text. For sizes from 48 px.
- Do not rotate, outline, animate or recolour it outside the tokens. SVG files cannot read CSS
  custom properties, so the hex values in them mirror the tokens; change both together.

### 8.1 Raster fallbacks and the social card (V.6)

Deferred in V.4 until a direction was chosen; made on 2026-11-18, after ADR-0006. Safari and
some feed readers ignore SVG favicons, and social platforms need a bitmap.

| File | Size | Pixels | What it is |
| --- | --- | --- | --- |
| `static/img/social-card.png` | 46,926 B | 1200 × 630, RGB | The social card, light theme only |
| `static/favicon.ico` | 2,484 B | 16, 32 and 48, PNG entries (RGBA) | For clients that ask for `/favicon.ico` or ignore SVG |
| `static/img/favicon-32.png` | 659 B | 32 × 32, indexed, transparent corners | The 32 px favicon as a plain PNG, for places that take only PNG |
| `static/img/apple-touch-icon.png` | 1,818 B | 180 × 180, indexed, opaque | iOS home screen |
| `static/img/icon-192.png` | 5,438 B | 192 × 192, RGBA | Web app manifest icon |
| `static/img/icon-512.png` | 12,410 B | 512 × 512, RGBA | Web app manifest icon, splash screens |

**Composition.**

- **Icons:** `static/favicon.svg` in its light form (ink tile, paper strokes), rasterised as is.
  A bitmap cannot follow the colour scheme, and the ink tile reads on light and dark browser
  chrome alike. The apple-touch icon is an opaque `ink` square with the tile drawn at 80 %: iOS
  fills transparency with black and applies its own rounded mask, so the tile's corners must
  disappear into the ink and the mark needs room inside the mask.
- **Social card:** the page's own type scale at twice the size (600 × 315 CSS px rendered at
  device scale 2): the monogram (`static/img/monogram.svg`, 24 px tall, so 48 px in the file) at
  the top left, a `line` hairline, the name in AW Sans 600 at `text-4xl` with
  `tracking-display`, and the headline at `text-lg`, both `ink` on `canvas`, with 40 px and 48 px
  of padding (80 and 96 px in the file). The only text is `profile.name` and `profile.headline`;
  hyphenated words do not break at the hyphen, as in the prototypes. The one accent is the
  monogram's crossbar. No photo (D3 allows it on the Home hero and About only), no icon (D15), no
  motif: nothing on the card is a part of the software to annotate. Light only, because social
  platforms do not follow the reader's theme.

**How they are made.** [`design-system/raster-assets.mjs`](design-system/raster-assets.mjs)
renders each file in the system Chrome through playwright-core, which is not a project
dependency (the same arrangement as the prototypes' `measure.mjs`):

```bash
# once, in any folder outside the repository
npm install playwright-core
# from the repository root (uv must be on PATH: the script reads the facts through it)
PW_DIR=/path/to/that/folder node docs/design-system/raster-assets.mjs           # write the files
PW_DIR=/path/to/that/folder node docs/design-system/raster-assets.mjs --check   # exit 1 if a file differs
```

It reads `profile.name` and `profile.headline` through `apps.core.facts` (`uv run python`) and
stops if the profile is not approved; it reads the colour, type, tracking, weight and rule tokens
from the `@theme` block of `input.css`, embeds `aw-sans-roman.woff2` and the SVGs as data URLs, and
stops if a font or image does not load, if the card's text overflows, if a contrast pair is under
its threshold (section 11.2), or if a hex colour inside `favicon.svg` or `monogram.svg` no longer
equals the token it mirrors. It then re-encodes each screenshot losslessly (indexed when the image
has at most 256 colours) and writes PNGs with only `IHDR`, `PLTE`/`tRNS`, `IDAT` and `IEND`: no
text, time, colour-profile or other metadata chunk. The ICO holds three PNG entries. The encoding is deterministic, but
Chrome's rasterisation is not quite: in one of three `--check` runs on the same machine,
`icon-192.png` came out 2 bytes different. A difference from `--check` therefore means "run it
again" before acting, and another Chrome version or operating system may differ more, so the
script is not in `scripts/check.py` or CI. Re-run it when `profile.name`,
`profile.headline` (for example after decision D2), a token it reads or either SVG changes.

**What V.7 adds to `templates/base.html`** (F3 builds the real `base.html`; nothing is wired yet):

```django
<link rel="icon" href="{% static 'favicon.ico' %}" sizes="32x32">
<link rel="icon" href="{% static 'favicon.svg' %}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{% static 'img/apple-touch-icon.png' %}">
<meta property="og:type" content="website">
<meta property="og:title" content="{{ profile.name }}">
<meta property="og:description" content="{{ profile.headline }}">
<meta property="og:url" content="{{ absolute URL of the page }}">
<meta property="og:image" content="{{ absolute URL of img/social-card.png }}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{{ profile.name }}: {{ profile.headline }}">
<meta name="twitter:card" content="summary_large_image">
```

- `sizes="32x32"` on the ICO link keeps Chromium from preferring the ICO over the SVG; browsers
  that read SVG favicons use the SVG, the rest the ICO.
- Open Graph needs absolute URLs. V.7 builds them from a `SITE_URL` setting read from the
  environment and validated in production (the domain is still open, D10), not from the request:
  behind Caddy the request would need `SECURE_PROXY_SSL_HEADER` to give `https://`, and cached
  HTML would depend on the `Host` header. The same URL feeds `<link rel="canonical">` and
  `og:url`. When drafts are shown (development only), V.7 sends the HTML as `no-store`, so no draft text
  reaches a cached Open Graph preview. With the manifest storage the image URL carries the file hash, so a new card gets a new
  URL that platforms fetch again. The `og:image:alt` repeats the card's own text.
- `/favicon.ico` at the site root: some clients request it without reading the page. F3 serves
  `static/favicon.ico` there (a web server rule or a small URL), so it does not 404.
- `icon-192.png` and `icon-512.png` are for a web app manifest. A manifest carries the site's name,
  so if V.7 adds one it is rendered from `profile.name` by a view, not typed in a static file
  (ADR-0002); without a manifest the two files are simply not linked. The manifest is the only
  planned tag that adds a request on every page and Lighthouse no longer scores it, so V.7 adds
  it only if it earns that request; if it does, the icons are `purpose: "any"` (the tile has
  transparent corners, so not `maskable`) and it is served with a short cache lifetime.

## 9. Components (`@layer components` in `input.css`)

| Class | What it is |
| --- | --- |
| `skip-link` | Visually hidden until focused; then a 44 px bordered link at the top left |
| `wordmark` | The name as the home link |
| `btn` + `btn-primary` / `btn-secondary` | 44 × 44 px minimum; primary is the accent fill, secondary an ink label with a `line-strong` edge |
| `link`, `link link-tap` | Ink text with a `line-strong` underline that turns to a 2 px accent underline on hover; `link-tap` adds the 44 × 44 px target for standalone links (minimum width added in V.5: "Work" measured 40 px wide) |
| `state-label`, `state-label-live` | What the panel is, in words (section 3.2) |
| `panel`, `panel-header`, `panel-body` | The demo frame: `surface`, a `line-strong` edge, 4 px corners |
| `outcome` + `outcome-correct` / `-incorrect` / `-pending` / `-none` | Colour, glyph and word; `outcome-none` (V.5) is `muted`, for "No answer" and states that are over (contrast: the `muted/*` rows) |
| `readout` | Semibold tabular numbers (timer, points) |
| `annotation` | Mono label with a short leader naming a real part |
| `figure`, `figure-frame`, `callout-marker`, `callout-list`, `figure-caption`, `figure-number` | Numbered figure with balloons, parts list and caption |
| `log`, `log-entry`, `log-seq`, `log-entry-key` | "What the server sent" |
| `title-block`, `title-block-cell`, `title-block-label`, `title-block-value` | Footer title block |
| `kv`, `kv-item`, `kv-key`, `kv-value` | Key-value line (availability, question meta, timer, points); a `<dl>`, or a `<ul>` when the segments are not key and value pairs (the availability line), whose segments wrap whole |
| `chip`, `draft-badge` | Existing: plain stack list item (2 px corners, no pill) and the local-preview draft marker |

Rules for every component:

- Templates compose classes (`btn btn-primary`); Tailwind v4 cannot `@apply` a component class.
- **Every list styled without markers carries `role="list"`** (the log, the callout list, the
  leaderboard, navigation, chips). Tailwind's preflight removes list markers, and Safari's
  VoiceOver then stops announcing the element as a list.
- Links in the title block and navigation are `link link-tap`, so they reach 44 px.
- Keys and values: a mono label that names a part is an `annotation`; a mono label followed by a
  value ("Question" 1 of 3, "PIN" 000 000) is a `kv` line, whose value is set in the text face.
- `chip`, `state-label` and `draft-badge` are three small bordered labels with slightly different
  type. They are unified into one label partial when `templates/components/` is built in V.7.
- Template partials in `templates/components/` come with V.7, from the chosen direction; until
  then the home page's project card is built from utilities.

## 10. The motif: annotation of software content

The drawing motif is a small set of components. Each may be used only where it names or records a
real part of the software. Anything else is costume.

| Component | Use it for | Rules | Never |
| --- | --- | --- | --- |
| **Numbered figure** (balloons, parts list, caption) | Architecture and flow diagrams | Static SVG first with its own short `aria-label` (the `<figcaption>` names the figure, so the SVG must not point at it, or the caption is read twice); balloon numbers in the parts list stay readable by screen readers; SVG text at 12 px or more at 320–390 px (the specimen's view box is 260 units wide, labels 17 units, numbers 14); numbers follow reading order; every balloon has exactly one entry in the list below the figure; a balloon may point at two lines (leaders end in a dot on a line); at most about seven; caption starts with "Figure N." in mono | Balloons on decorative graphics or headings; numbers with no list entry |
| **Annotation label** | Naming a part of the demo: "Host screen", "Player screen · Priya", "Server log" | Mono `text-xs`, `muted`, a 16 px leader; names only, no values (a labelled value is a `kv` line) | Labels on headings or prose; invented part numbers, revision letters |
| **Server log** | "What the server sent" beside the replay | Plain words, one line per message, sequence number in `muted`; entries are full sentences set in mono on purpose, because they record machine output, not prose to read; exactly one key entry (the reveal) carries the accent rule | Invented timestamps, real message formats, terminal chrome |
| **Title block** | The footer | Cells filled only with data the server renders from facts or build artifacts (`© {current_year}`, last deploy date, links); mono labels; links are `link link-tap` (44 px) | "Drawn by", "Scale", "Sheet 1 of 1", tolerances, any value typed by hand |
| **State label** | The demo's state | Dashed = not real yet (simulated), solid = live (section 3.2) | "Live" before F4 |

Costume, forbidden in every direction: dimension lines around headings, tolerance marks with
invented numbers, blueprint grid backgrounds, crosshairs and registration marks, drafting or
stencil typefaces, fake part numbers and revision tables, "Fig." on anything that is not a figure.

## 11. Contrast (WCAG 2.2, computed)

Computed numerically: OKLCH → OKLab → linear sRGB → 8-bit sRGB (what the browser paints) →
relative luminance → ratio. The same 32 pairs exist as elements in the specimen with `data-pair`
and `data-min`; a pre-check in headless Chrome (390 and 1440 px, both schemes) returned the same
ratios. Thresholds: 4.5:1 for text (every pair is held to it, including large text), 3:1 for UI
components, graphical objects and the focus indicator.

| Pair (`data-pair`) | Kind | Foreground on background | Light | Dark | Needs |
| --- | --- | --- | --- | --- | --- |
| `ink/canvas` | text | `ink` on `canvas` | 14.73:1 | 14.48:1 | 4.5:1 |
| `ink/surface` | text | `ink` on `surface` | 15.47:1 | 13.32:1 | 4.5:1 |
| `ink/inset` | text | `ink` on `inset` | 13.59:1 | 15.24:1 | 4.5:1 |
| `muted/canvas` | text | `muted` on `canvas` | 6.30:1 | 8.02:1 | 4.5:1 |
| `muted/surface` | text | `muted` on `surface` | 6.62:1 | 7.38:1 | 4.5:1 |
| `muted/inset` | text | `muted` on `inset` | 5.81:1 | 8.45:1 | 4.5:1 |
| `accent/canvas` | text | `accent` on `canvas` | 5.34:1 | 6.77:1 | 4.5:1 |
| `accent/surface` | text | `accent` on `surface` | 5.61:1 | 6.23:1 | 4.5:1 |
| `accent/inset` | text | `accent` on `inset` | 4.93:1 | 7.13:1 | 4.5:1 |
| `accent-on/accent` | text | `accent-on` on `accent` | 5.61:1 | 6.77:1 | 4.5:1 |
| `accent-on/accent-strong` | text | `accent-on` on `accent-strong` | 7.41:1 | 8.89:1 | 4.5:1 |
| `correct/canvas` | text | `correct` on `canvas` | 5.74:1 | 9.34:1 | 4.5:1 |
| `correct/surface` | text | `correct` on `surface` | 6.03:1 | 8.59:1 | 4.5:1 |
| `correct/inset` | text | `correct` on `inset` | 5.29:1 | 9.83:1 | 4.5:1 |
| `incorrect/canvas` | text | `incorrect` on `canvas` | 6.59:1 | 8.05:1 | 4.5:1 |
| `incorrect/surface` | text | `incorrect` on `surface` | 6.93:1 | 7.41:1 | 4.5:1 |
| `incorrect/inset` | text | `incorrect` on `inset` | 6.08:1 | 8.47:1 | 4.5:1 |
| `pending/canvas` | text | `pending` on `canvas` | 5.62:1 | 9.51:1 | 4.5:1 |
| `pending/surface` | text | `pending` on `surface` | 5.91:1 | 8.75:1 | 4.5:1 |
| `pending/inset` | text | `pending` on `inset` | 5.19:1 | 10.01:1 | 4.5:1 |
| `ink/selection` | text | `ink` on `selection` | 10.97:1 | 8.40:1 | 4.5:1 |
| `focus/canvas` | focus | `focus` outline on `canvas` | 5.34:1 | 6.77:1 | 3:1 |
| `focus/surface` | focus | `focus` outline on `surface` | 5.61:1 | 6.23:1 | 3:1 |
| `focus/inset` | focus | `focus` outline on `inset` | 4.93:1 | 7.13:1 | 3:1 |
| `line-strong/canvas` | UI | secondary-button edge on `canvas` | 3.62:1 | 3.86:1 | 3:1 |
| `line-strong/surface` | UI | secondary-button edge on `surface` | 3.81:1 | 3.55:1 | 3:1 |
| `line-strong/inset` | UI | secondary-button edge on `inset` | 3.34:1 | 4.06:1 | 3:1 |
| `accent-fill/canvas` | UI | primary-button fill on `canvas` | 5.34:1 | 6.77:1 | 3:1 |
| `accent-fill/surface` | UI | primary-button fill on `surface` | 5.61:1 | 6.23:1 | 3:1 |
| `live-rule/surface` | UI | live label edge on `surface` | 5.61:1 | 6.23:1 | 3:1 |
| `ink-rule/surface` | graphic | callout balloon edge on `surface` | 15.47:1 | 13.32:1 | 3:1 |
| `log-key-rule/canvas` | graphic | key log entry rule on `canvas` | 5.34:1 | 6.77:1 | 3:1 |
| `correct-on/correct-fill` | text | option name and "✓ Correct" on the revealed option (V.6 round 2) | 8.93:1 | 8.44:1 | 4.5:1 |
| `correct/surface` | UI | edge of the revealed option against the laptop and phone screens | 6.03:1 | 8.59:1 | 3:1 |
| `correct/correct-fill` | UI | edge of the revealed option against its own fill | 4.19:1 | 5.04:1 | 3:1 |
| `choice/surface` | UI | the player's choice edge against the phone screen | 15.47:1 | 13.32:1 | 3:1 |
| `choice/canvas` | UI | the player's choice edge against an unfilled option | 14.73:1 | 14.48:1 | 3:1 |
| `choice/correct-fill` | UI | the player's choice edge on the revealed option | 10.74:1 | 7.82:1 | 3:1 |

**The fill is not the edge (V.6 round 2).** `correct-fill` against the surfaces around it is
1.37:1 on `canvas` and 1.44:1 on `surface` (light), 1.85:1 and 1.70:1 (dark): under 3:1, so the
fill alone would not satisfy WCAG 1.4.11. It is never alone: the revealed option carries the ✓
glyph and the word "Correct", and normally its `correct` edge (the two `correct/*` UI rows above).
When the revealed option is also the player's own choice, the 2 px `choice` edge replaces the
`correct` edge; there the option is marked by the fill, "✓ Correct" and "Your answer" (the words
carry it; the `choice/correct-fill` row is the edge's contrast). The 2 px `choice` edge is a 1 px
wider border with 1 px less padding, so marking the choice moves nothing.
These rows are in `docs/prototypes/visual-identity/contrast-pairs.json` (direction `combined`) and
pass `measure-contrast.mjs`; they are not yet in the specimen's `data-pair` set.

Lowest: light `line-strong/inset` 3.34:1 (needs 3); dark `line-strong/surface` 3.55:1 (needs 3).
Lowest text pair: light `accent/inset` 4.93:1; dark `accent/surface` 6.23:1. Not measured as
pairs: `line` (decorative hairlines only). The link underline is `line-strong`, so its ratios are
the `line-strong/*` rows. The pre-check now also runs at 320 and 360 px with the same results. No
colour value changed in the review round (`focus` became an alias of `accent` with the same
values), so these numbers stand.

### 11.1 Screenshots

The specimen page captured in Chrome at 390 and 1440 px wide, in both colour schemes, with
reduced motion on: [light 1440](design-system/screenshots/specimen-light-1440.png),
[dark 1440](design-system/screenshots/specimen-dark-1440.png),
[light 390](design-system/screenshots/specimen-light-390.png),
[dark 390](design-system/screenshots/specimen-dark-390.png). The same run read the computed
colours of all 32 `data-pair` elements in each of the four combinations: every pair met its
threshold, no request failed and no page scrolled sideways.

### 11.2 Social card and icons (light tokens only)

Computed by `raster-assets.mjs` with the same method each time it runs; it stops under the
threshold.

| Pair | Kind | Where | Ratio | Needs |
| --- | --- | --- | --- | --- |
| `ink/canvas` | text | Name and headline on the card | 14.73:1 | 4.5:1 |
| `ink/canvas` | graphic | Monogram strokes on the card | 14.73:1 | 3:1 |
| `accent/canvas` | graphic | Monogram crossbar on the card | 5.34:1 | 3:1 |
| `surface/ink` | graphic | Favicon strokes on the ink tile (every icon) | 15.47:1 | 3:1 |

The card's hairline is `line`, decorative only (section 3), and is not measured.

## 12. What V.5 directions may vary

**Fixed for every direction:** all colour tokens and their contrast; the two families and four
files; the type scale, weights and tracking tokens; the measure; radii; rules instead of shadows;
the motion tokens and rules; focus; the component semantics (state-label wording and border
style, outcome = colour + glyph + word, one key log entry, balloons with a parts list); the motif
rules and the costume list; the wordmark and monogram; the budget (section 13); the demo position
at 1440 and 390 px.

**May vary:** composition and column structure within the demo-position rule; which scale step
each heading level uses; heading weight 500 or 600; how much mono is used for section labels; how
many hairlines separate sections; how much `surface` and `inset` framing is used; whether the
reading column is left-aligned or centred; spacing density; which motif components appear beyond
the case study's figure and log.

**The same in every direction (V.5):** the header (one row, a `line` hairline under it, 56 px
minimum height, the narrow-phone rule of section 5), the footer's content, the replay's markup
and controls (in the panel header, next to the state label), and undecided destinations drawn
as unavailable placeholders (a dashed edge or underline, out of the tab order).

| Direction | Recommended variation on this base |
| --- | --- |
| **A — Drawing sheet** (annotation layer only) | The full motif set: balloons on the figure, annotation labels around the demo panes, the log beside the replay, the title block as the footer. Hairline rules between sections, mono section labels (names, not invented numbers), left-aligned reading column. Light and dark as tokens; no grid backgrounds |
| **B — Product console** (reduced, D13) | The demo as the hero object: `panel` framing, `inset` panes, the log in a side column at 1440 px. Headings at 500, denser spacing. Follows the system theme like the others (no dark-first skin), no ⌘K, no extra script beyond the demo |
| **C — Editorial** | Type-led: `text-5xl` for the `<h1>`, few rules, more whitespace, the figure with its caption as the only motif. Italic margin notes beside the reading column on wide screens; the demo still in the first screen |

## 13. Size budget

Rule 7: HTML + CSS + JS of the home page under 200 KB compressed, fonts included.

| Asset | Raw | gzip | Brotli |
| --- | --- | --- | --- |
| `static/dist/site.css` | 22,407 B | 4,902 B | 4,274 B |
| `aw-sans-roman.woff2` (preloaded) | 26,984 B | — | — |
| `aw-sans-italic.woff2` | 29,236 B | — | — |
| `aw-mono-regular.woff2` | 12,284 B | — | — |
| `aw-mono-medium.woff2` | 12,568 B | — | — |
| `favicon.svg` | 969 B | 587 B | 503 B |

Sizes from `npm run build:css` after the review round (gzip at level 9, Brotli at quality 11).
The raster files of section 8.1 are not counted: they are not part of the page's HTML, CSS or JS.
Browsers that read the SVG favicon use it instead of the ICO (2,484 B); Apple devices fetch the
apple-touch icon for home-screen and bookmark tiles; the social card is fetched by the platforms
that show a link preview, not by readers' browsers.
Before `source(none)` the CSS was 29,233 / 5,908 / 5,203 B. WOFF2 is already Brotli-compressed, so
it is counted as is.

Browsers download a font file only when text uses that face. **Today, with production settings (drafts hidden), the home page
downloads only the roman** (no mono or italic text renders without the local-preview draft badges):
**27.0 KB font + 4.3 KB CSS ≈ 31 KB**, leaving about 169 KB for HTML and JS. The local preview also
loads both mono files, for the draft badges and the banner's `<code>`. From V.7 the home page will
use mono labels (state label, annotations), adding 24.9 KB for both mono files; the italic
(29.2 KB) loads only on pages that set italic text.

Estimate for V.7, not measured: CSS grows to 8–12 KB, the HTML is 8–12 KB, the replay script
5–10 KB, and htmx plus Alpine.js about 30 KB together. That last figure assumes htmx 2.0.x at
about 16 KB and Alpine.js 3.14.x at about 15 KB, minified and gzipped, as published by the
projects; it is replaced by measured numbers when the files are added. That keeps the home page
near 110–125 KB, with 75–90 KB of headroom.

### 13.1 Carried forward from the V.4 review

Found by the reviewer agents and not part of V.4:

- **V.5 (done: a 500 fallback face, section 4.5):** weight 500 reused the weight-400 fallback face, so long medium-weight text could
  re-wrap when the font arrives. The
  specimen page itself still shifts when its fonts arrive (30 px at 768 and 1440 px, 74 px at
  320 px); the home page shifts 0 px.
- **V.5 (done: `link-tap` now sets a 44 px minimum width too):** inline links in running text are exempt from the 44 px target (WCAG 2.5.8); every
  standalone link and button meets it.
- **V.5 and F4:** the parts of the demo that change need a live region, the leaderboard is
  better as a table with headers, and the hero must be re-tested above the fold at 390 px
  once it sits at the top of a page.
- **F3:** HTML compression will come from the web server (Caddy, if the pending hosting decision
  confirms it), HTML needs an explicit `Cache-Control`, Lighthouse
  runs in CI (it would not run locally, so there is no Lighthouse score yet), and a test
  should check that the preloaded font is the same hashed file the CSS requests.
- **Not tested:** Safari, and Android without Arial, where the fallback has no overrides.

## 14. Decisions (Antony, 2026-11-17)

1. **Accent:** the redline vermilion. The blueprint blue of section 3.1 is not used.
2. **Font names:** the subsets keep the names "AW Sans" and "AW Mono".
3. **Italic:** the italic file stays; it is downloaded only by pages that use italic text.
4. **The check mark:** Plex's ✓ stays; the word "Correct" always follows it.
5. **Favicon and monogram:** kept as drawn, with the ink tile in light and the paper tile in dark.
6. **Tailwind's licence banner** (`/*! tailwindcss … | MIT License | https://tailwindcss.com */`)
   stays in the built CSS. It is a comment and makes no request.

[ADR-0006](adr/0006-visual-identity.md) (2026-11-18) records the chosen direction and the font
licences (rule 9); this document keeps the sources and hashes (section 4.3).
