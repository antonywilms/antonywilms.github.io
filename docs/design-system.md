# Design system (direction C)

The visual language of the site: direction C, "Blueprint to Product"
([ADR-0010](adr/0010-visual-direction-c.md)), rebuilt in V.7 item 2 (2026-11-23). Tokens live in
[`assets/css/input.css`](../assets/css/input.css); the specimen is
[`design-system/specimen.html`](design-system/specimen.html) (run `npm run build:css` first, then
open the file in a Chromium-based browser). The visual reference is
[`design/direction-c/`](design/direction-c/); where it and this document differ, this document
and ADR-0010 win.

The V.4 design system (the combined direction, [ADR-0006](adr/0006-visual-identity.md)) is in this
file's git history before 2026-11-23. From it, the fonts, their licence duties and provenance
(section 4), the contrast method (section 8) and the raster-file generator (section 7) carry over.

## 1. Position

Product engineering told as a drawing that becomes software. One navy band carries the story (the
hero, the contact panel, the MBA focus card); below it the page is paper, with white cards, large
radii and soft shadows. Blue is the product and the links; amber is the brand accent on navy.
Hierarchy comes from size and weight (headings in 700) and from the contrast between navy and
paper, not from colour on everything.

**Mobile-first** (ADR-0010). The base CSS is the 360 px phone layout; larger screens add to it
with `min-width` steps and container queries, never `max-width` overrides. Every section is
checked at 360 and 390 px before 1440 px. Touch targets are at least 44 × 44 px; primary actions
are 48 px tall. Nothing depends on hover.

## 2. Files

| File | What it is |
| --- | --- |
| `assets/css/input.css` | `@font-face`, every token (`@theme static`), user-preference guards, base rules, component classes |
| `assets/css/layout.css` | Page layout and the Home sections (V.7), in the components layer |
| `static/fonts/aw-*.woff2` | Four subset font files (section 4) |
| `static/fonts/LICENSE-IBM-Plex-Sans.txt`, `LICENSE-IBM-Plex-Mono.txt` | SIL Open Font License 1.1, verbatim from the packages |
| `static/favicon.svg`, `static/img/monogram.svg` and the raster files | The monogram and its fallbacks (section 7), in direction C's navy and amber since item 3 |
| `docs/design-system/specimen.html` + `specimen.css` | Static specimen of the tokens and components; neutral text, never published |
| `docs/design-system/contrast-pairs.json` | Every colour pair the site paints, with its kind (section 8) |
| `apps/core/tests/test_tokens.py` | The palette, the contrast gate, no colour literals, the shapes and weight 700 |

If a value is not a token, no utility exists for it: `@theme` clears Tailwind's default colours,
font weights, font sizes, leading, tracking, max-widths, radii, shadows, blurs, eases and
animations. The theme block is `static`, so every token is emitted in `site.css` and the specimen
can read it through `var()`.

Tailwind is imported with `source(none)` and scans only `templates/` and `apps/` (not the tests,
not the static build module, whose prose would otherwise become classes such as `.table`).

## 3. Colour

One light theme. Plan decision D4 (follow the system theme) is suspended by ADR-0010: the navy
band gives the page its dark moments. Every value is hex, the reference's notation.

| Token | Value | Use |
| --- | --- | --- |
| `canvas` | `#F6F7F9` | Page (paper) |
| `surface` | `#FFFFFF` | Cards, logo tiles, panels |
| `inset` | `#F0F3F8` | Chips, inset grounds |
| `ink` | `#0B1324` | Text |
| `chip-ink` | `#2B3549` | Chip labels |
| `muted` | = `paper-muted` | Secondary text. An alias: navy contexts set it to `on-navy-muted`, white surfaces inside navy set it back |
| `paper-muted` | `#566074` | The paper value of `muted`; raised to `ink` under `prefers-contrast: more` |
| `line` | `#E1E5EC` | Hairlines and card edges. Decorative only: never the only edge of a control |
| `line-strong` | `#7D879B` | Edges that identify a control (secondary button, state label) |
| `accent` | `#1749C9` | The blue: links, the primary button on paper, the product, the software lane, the focus ring on paper |
| `accent-strong` | `#0F3594` | Primary hover; pill labels |
| `accent-on` | `#FFFFFF` | Text on the blue |
| `blue-tint` | `#E7EEFF` | Pill ground; `::selection` |
| `focus` | = `accent` | `:focus-visible` outline on paper |
| `navy` | `#0A1A33` | Hero band, contact panel, MBA focus card |
| `navy-raised` | `#0F2547` | Raised surfaces on navy (stats cells, chips on navy) |
| `on-navy` | `#FFFFFF` | Text on navy |
| `on-navy-muted` | `#B7C7E6` | Secondary text and chip labels on navy |
| `on-navy-line` | `#7F94BD` | Control edges on navy (the outline button) |
| `grid` | `#8DB6FF14` | The blueprint grid lines (8 % alpha), decorative. The reference's 12 % let amber text fall to 3.96:1 where the four line layers cross; at 8 % the crossing keeps amber at 5.25:1 |
| `focus-on-navy` | = `amber` | The focus ring inside `.band` and `.card-focus` |
| `amber` | `#FFB224` | The brand accent on navy: the amber button, eyebrows, the H1 accent; the engineering lane |
| `amber-on` | `#1E1300` | Text on amber |
| `amber-ink` | `#7A4A00` | Amber-family text on paper |
| `amber-pale`, `amber-soft`, `amber-mid` | `#FFF1D6`, `#FFE7B8`, `#FFD27A` | The product engineering lane's bars on the timeline (exchange, internship, Volvo Group); `amber-ink` labels them |
| `blue-soft` | `#B9CCFF` | The software lane's bars and band on the timeline, with `blue-tint`; `accent-strong` labels them |
| `sheet-line` | `#9EC1FF` | Drawing strokes and dimension text on the sheet; code on the code panel |
| `sheet-line-dim` | `#6F92CF` | Secondary drawing strokes |
| `code-ground` | `#07142A` | The code panel |
| `correct` | `#007A48` | "Correct" and confirmations |
| `correct-fill`, `correct-on` | `#ACE0B6`, `#0D371A` | The revealed right option (replay, item 6) and its text |
| `choice` | = `ink` | The player's own option (2 px edge) |
| `incorrect`, `pending` | `#8A4148`, `#875814` | Replay states |
| `live`, `replay` | = `accent`, = `ink` | State labels |
| `backdrop` | `#1C222A99` | Reserved for a dialog scrim; opaque `canvas` under `prefers-reduced-transparency` |

The state colours keep the combined direction's values (converted from OKLCH to the hex the
browser painted), because the replay is rebuilt only in item 6.

**States are never colour alone.** Correct carries ✓ and the word; wrong carries × and the word;
pending carries … and the words; the player's choice carries a 2 px edge and "Your answer"; a
scripted replay is labelled "Replay", never "Live demo" (ADR-0010).

**The replay's phone (item 7c, D7)** is a modern smartphone drawn in CSS: `ql-phone` for the body,
`ql-phone-edge` for the metal edge and the side buttons, `ql-phone-glint` just inside the edge.
The edge and the glint are decoration (the dark body already draws the shape), so they need no
contrast pair. The screen is at least about 1 : 2.05 and grows taller with its content, never
clipping it; the status bar, camera pill and home indicator are empty `aria-hidden` elements, and
the time is generated content with an empty alternative. **The case study's figure** (`arch-*`)
uses `ink` strokes on `surface`, the `accent` for the connections and the markers' `amber` for the
numbers; in forced colours every stroke is `CanvasText`.

## 4. Type

### 4.1 Families

| Role | Family (as named in CSS) | Source font | Files | Weights |
| --- | --- | --- | --- | --- |
| Text: every word you read, headings, buttons, numbers | **AW Sans** | IBM Plex Sans Variable 3.000 (`wght` 400–700, `wdth` pinned at 100) | `aw-sans-roman.woff2`, `aw-sans-italic.woff2` | 400, 500, 600, 700 (+ italic) |
| Labels, chips, code, eyebrows | **AW Mono** | IBM Plex Mono 2.005 | `aw-mono-regular.woff2`, `aw-mono-medium.woff2` | 400, 500 |

`font-synthesis: none`, so the browser never fakes a bold or an italic. Mono is never body text.

**Why 700 (item 2).** The reference's headings are 700. Widening the variable range from 400–600
to 400–700 added 484 bytes to the roman file and 676 to the italic (section 4.3): about 1 KB for
the weight that carries the page's hierarchy, so 700 stays.

**Why the subsets are renamed.** IBM Plex is licensed under the SIL OFL 1.1 with the Reserved Font
Name "Plex" (line 1 of `static/fonts/LICENSE-IBM-Plex-Sans.txt`). The OFL defines a "Modified
Version" as "any derivative made by adding to, deleting, or substituting -- in part or in whole --
any of the components of the Original Version, by changing formats or by porting the Font Software
to a new environment" (lines 39–42), which covers a subset converted to WOFF2. Condition 3
(lines 63–66) says no Modified Version may use the Reserved Font Name without written permission,
for "the primary font name as presented to the users". The subsets therefore carry the names "AW
Sans" and "AW Mono" (name IDs 1, 3, 4, 6, 16, 17 and the instance names); the copyright (ID 0),
trademark (ID 7) and licence (IDs 13, 14) records are unchanged, and the licence text sits next to
the files.

**Why Plex** (V.4, 2026-11-16): one superfamily designed together, so mono labels share the text
face's skeleton and x-height; tabular figures by default; covers every character the copy uses
except ✗. Inter (QuizLive's own face), Geist (one platform's brand) and JetBrains Mono (a second
design family) were rejected; the full evaluation is in this file's history.

### 4.2 Sources, versions, hashes

Downloaded from the foundry's official npm packages (repository `github.com/IBM/plex`). The
tarballs are fetched directly and extracted; nothing is installed, so the packages' `postinstall`
telemetry script never runs. Item 2 fetched the Sans tarball again on 2026-11-23; its SHA-256 and
the two source files' SHA-256 matched the V.4 values below.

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
| `static/fonts/aw-sans-roman.woff2` (400–700) | 27,468 | 232 | `030bceb555f09d3c9dfffd27c00d1b12733e2aba8243d591a4bab565f9b51544` |
| `static/fonts/aw-sans-italic.woff2` (400–700) | 29,912 | 232 | `714ed903c392d84658ae7faf751d367dec313d2265b2272bb3cbcda2e8c8dde4` |
| `static/fonts/aw-mono-regular.woff2` | 12,284 | 231 | `953197eedabf09121f602f4a56fffa1bb4aaa0de78ef8a69c062136fc4985489` |
| `static/fonts/aw-mono-medium.woff2` | 12,568 | 231 | `4a5a0211c97b8d5ca23ab9a5d8d4171bd29583d07ec82b7b9710fa4a656ef95c` |
| **Total** | **82,232** (80.3 KiB) | | Budget: ≤ 100 KB |

The 400–600 files were 26,984 and 29,236 bytes.

### 4.3 How the subsets are made

With fonttools 4.68.0 through `uvx` (no project dependency). Before making the 400–700 files,
item 2 ran the same commands with `wght=400:600` and compared the result with the committed V.4
files table by table: only `head.modified` differed (and the checksum that depends on it), so the
procedure below reproduces the V.4 subsets.

```bash
FT='uvx --from fonttools[woff]==4.68.0'
# Variable fonts: keep wght 400-700, pin the width axis.
$FT fonttools varLib.instancer "IBM Plex Sans Var-Roman.ttf" wght=400:700 wdth=100 -o roman.ttf
$FT fonttools varLib.instancer "IBM Plex Sans Var-Italic.ttf" wght=400:700 wdth=100 -o italic.ttf
# Then, for roman.ttf, italic.ttf, IBMPlexMono-Regular.woff2 and IBMPlexMono-Medium.woff2:
$FT pyftsubset <in> --flavor=woff2 \
  --unicodes="U+0020-007E,U+00A0-00FF,U+2009,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2022,U+2026,U+202F,U+2032,U+2033,U+2190-2193,U+2212,U+2264,U+2265,U+2713" \
  --layout-features=kern,liga,calt,ccmp,locl,mark,mkmk,zero,tnum,lnum,case \
  --name-IDs=0,1,2,3,4,5,6,7,13,14,16,17 --name-languages='*' --output-file=<out>
```

Finally the name records are renamed (section 4.1), leaving IDs 0, 7, 13 and 14 untouched:

```python
from fontTools.ttLib import TTFont

font = TTFont("<subset>.woff2")
for rec in font["name"].names:
    if rec.nameID not in {0, 7, 13, 14}:
        text = str(rec)
        rec.string = text.replace("IBM Plex Sans Var", "AW Sans").replace(
            "IBMPlexSansVar", "AWSans"
        )
font.save("<out>.woff2")
```

The mono files are unchanged since V.4 ("IBM Plex Mono" → "AW Mono", "IBMPlexMono" → "AWMono").
Hinting is kept (about 4 KB a file): many readers are on Windows, where it sharpens small mono
labels.

### 4.4 Metric-matched fallbacks

Until a web font arrives the page uses a local font scaled to the same metrics, so the swap moves
nothing (CLS target < 0.05). `size-adjust` is the average advance width of static Plex instances
divided by the local font's, each character weighted by how often it appears in
`content/facts.yaml` and `docs/copy/*.md`; the overrides are Plex's ascent (1025) and descent
(275) per 1000 divided by `size-adjust`.

| Fallback face | Weight | Local font | `size-adjust` | `ascent-override` | `descent-override` |
| --- | --- | --- | --- | --- | --- |
| `AW Sans Fallback` | 400 | Arial | 101.92% | 100.56% | 26.98% |
| `AW Sans Fallback` | 500 | Arial | 104.13% | 98.44% | 26.41% |
| `AW Sans Fallback` | 600 | Arial Bold | 98.04% | 104.55% | 28.05% |
| `AW Sans Fallback` | **700 (item 2)** | Arial Bold | **99.38%** | **103.14%** | **27.67%** |
| `AW Mono Fallback` | all | Courier New | 99.98% | 102.52% | 27.5% |

`line-gap-override` is 0% everywhere. On 2026-11-23 the same script recomputed 400, 500 and 600
from today's copy at 101.89%, 104.06% and 98.00%, within 0.07 points of the values above, which
were checked in Chrome in V.4 (0 px of page-height change at 390, 768, 1024 and 1440 px); they are
kept. The 700 face is new and is checked when the hero (item 3) sets its headings in 700. Limit:
Android has no Arial; there the stack falls through to `system-ui` without overrides.

The averages match, single words do not (in the hero heading, "2011." is 12% wider in Plex, "since"
3% narrower), so a swap can rewrap a heading: at 320 px the hero's goes from 5 lines to 6 and the
page moves 44 px (CLS 0.066 with the font 400 ms late; item 7a). The roman face, which is
preloaded, is therefore `font-display: optional`: in time (about 100 ms) it is used; late, the visit
keeps the fallback and nothing ever swaps. Italic and mono stay `swap`: they are not in the first
screen's headings and no shift was measured from them.

### 4.5 Type scale

Rem values at a 16 px root. Body is 17/28.

| Token | Size / line height | Use |
| --- | --- | --- |
| `text-display` | 42 → 68 px, line height 1.04, tracking −0.03em | The hero's H1, fluid (`clamp(2.625rem, 4.6vw, 4.25rem)`); 68 px instead of the reference's 78 px keeps it to four lines in the 1440 px column |
| `text-5xl` | 56 / 62 px | Large display text |
| `text-4xl` | 44 / 52 px | The social card's name |
| `text-3xl` | 36 / 44 px | Section headings; stats values from the wide-phone step |
| `text-2xl` | 30 / 38 px | Stats values on phones |
| `text-xl` | 24 / 32 px | Card titles |
| `text-lg` | 20 / 30 px | Lead |
| `text-base` | 17 / 28 px | Body; buttons (600) |
| `text-sm` | 14 / 22 px | Secondary text, stats labels |
| `text-xs` | 12 / 16 px | Chips, pills, eyebrows (mono, `tracking-label` when uppercase) |

`h1` and `h2` are 700, `h3` and `h4` 600 (base layer). Tracking: `display` −0.02em,
`heading` −0.01em, `label` 0.04em.

## 5. Layout, shape and spacing

- **Breakpoints (mobile-first):** the base is the phone. `wide-phone:` is 37.5 rem (600 px) and
  `desktop:` 65 rem (1040 px), the reference's two breakpoints turned into `min-width` steps.
  Tailwind's `sm` to `2xl` and the V.5 narrow-phone tokens (`xs`, `2xs`) remain for the sections
  below the hero until items 4 to 6 rebuild them.
- **The page column:** `<main>` is full width so the hero band runs edge to edge; every other
  child of `<main>` sits in the `--container-wide` column (`layout.css`).
- **Measure and page:** `--container-measure` 42 rem; `--container-wide` 76 rem.
- **Spacing:** Tailwind's 4 px rhythm, plus `--spacing-tap` (44 px, `min-h-tap`, `min-w-tap`) and
  `--spacing-action` (48 px, `min-h-action`) for primary actions.
- **Radii:** `pill` 999 px (buttons, chips, pills), `mark` 12 px (the header's monogram square), `tile` 16 px (logo tiles), `card` 26 px,
  `sheet` 28 px (the drawing sheet), `sheet-code` 4.2 cqi (the code panel on the sheet, which
  scales with the paper), `panel` 36 px (project panels), `band` 48 px (the hero
  band's bottom corners). `sm` 2 px stays for the replay's small controls until item 6.
- **Shadows:** `shadow-soft` (`0 30px 60px -48px`, ink at 50 %) and `shadow-lift` (`0 30px 60px
  -24px`, ink at 60 %). Allowed, soft and few (ADR-0010); never a literal shadow in a template.
- **Rules:** `--rule` 1 px, `--rule-strong` 2 px, `--focus-offset` 2 px.

## 6. Motion and focus

| Token | Value | Use |
| --- | --- | --- |
| `--duration-instant` | 100 ms | Hover colour changes on `btn` and `link` |
| `--duration-fast` | 150 ms | Default for `transition-*` utilities |
| `--duration-base` | 200 ms | A state change in a replay |
| `--duration-slow` | 250 ms | Leaderboard rows re-sorting |
| `--ease-out`, `--ease-in-out` | `cubic-bezier(0.22, 1, 0.36, 1)`, `cubic-bezier(0.65, 0, 0.35, 1)` | Responding; travelling |

| `--duration-grid` | 40 s | The band's grid pan, one 96 px tile per loop |
| `--duration-sheet` | 15 s | The drawing sheet's loop: drawing, code, app |
| `--duration-sheet-step` | 0.3 s | The delay between one drawn stroke and the next |
| `--duration-sheet-line` | 0.35 s | The delay between one typed line of code and the next |
| `--duration-ping` | 2.4 s | The availability dot's ring |

Direction C's loops (item 3; the replays come in item 6) follow ADR-0010's rules:

- **What moves:** the grid is a `::before` layer one tile larger than the band, panned with
  `transform` (no repaint, and the band's focus rings are never clipped by a moving background);
  the dot's ring grows and fades with `transform` and `opacity`; the sheet uses `opacity`,
  `transform`, a `clip-path` reveal for the code lines and `stroke-dashoffset` for the drawing
  (the one property that repaints, on a small SVG, during the first 2.5 s of each loop).
- **Pause:** the hero's "Pause animation" is a native checkbox drawn as a toggle button (a 44 px
  pill with a pause glyph; pressed, amber with a play triangle; the words never change, so the
  visible label is the accessible name). `.site:has(:checked)` holds every loop on the page with
  `animation-play-state: paused`. No JavaScript: a real `<button>` would need a script to hold
  its state. Keyboard and screen reader as any checkbox (WCAG 2.2.2).
- **Reduced motion:** nothing moves (`animation-name: none`); the sheet shows the finished card on
  its faint drawing, without the code panel, the phase pills or the pause control.
- Nothing works only on hover.

`:focus-visible` draws a 2 px solid outline in `--color-focus`, offset 2 px: an outline, not a
box-shadow, so forced-colours mode keeps it. On paper the ring is the blue; `.band` and
`.card-focus` set `--color-focus` to `focus-on-navy` (amber), because blue on navy is 2.34:1.
A white surface inside navy (`.logo-tile`, `.panel`) sets it back to the blue, because amber on
white is 1.8:1.

**Inside navy**, `.band` and `.card-focus` also set `--color-muted` to `on-navy-muted`, so every
secondary text (`text-muted`, `kv-key`, captions) follows the ground, and a `.link` there is
white with an `on-navy-line` underline that turns amber on hover. A white surface inside navy
(`.logo-tile`, `.panel`) restores the paper `muted`, the paper link and the blue ring. An unset placeholder button
(`btn is-unset`, `layout.css`) has a white dashed edge on navy.

`prefers-contrast: more` raises `muted` to `ink` and `line` to `line-strong`;
`prefers-reduced-transparency: reduce` makes `backdrop` opaque.

## 7. Wordmark, monogram and raster files

The header draws the monogram "AW" in an amber outlined square (`--radius-mark`), inline from
`templates/components/monogram.svg` in `currentColor`, beside the name. Since item 3
`static/favicon.svg` is amber on a navy tile and `static/img/monogram.svg` is amber, both in one
theme; [`design-system/raster-assets.mjs`](design-system/raster-assets.mjs) regenerates the
raster files and the social card (navy, the name in `on-navy`, the headline of
`profile-headline-full-stack` in `on-navy-muted`). Its rules stand: text only from `profile.name`
and `profile.headline`, hex tokens read from `input.css` (a translucent or non-hex token is
refused), each SVG's hex values checked against its tokens, deterministic PNGs without metadata,
and a contrast check before writing (on-navy 17.38:1, on-navy-muted 10.20:1, amber 9.64:1 on
navy).

## 8. Contrast (WCAG 2.2, computed and enforced)

[`contrast-pairs.json`](design-system/contrast-pairs.json) lists every pair the site paints as
`[foreground, background, kind, where]`. `apps/core/tests/test_tokens.py` reads the tokens from
`input.css`, resolves aliases, composites a translucent foreground over its background, and
computes the WCAG 2.2 ratio (8-bit sRGB → relative luminance → ratio). A text pair under 4.5:1 or
a UI pair under 3:1 fails the test, so it fails `scripts/check.py` and CI. A pair that fails is
changed, never accepted (ADR-0010). Every text pair is held to 4.5:1, large text included.

| Pair | Kind | Ratio |
| --- | --- | --- |
| `ink` on `canvas` / `surface` | text | 17.29 / 18.54 |
| `muted` on `canvas` / `surface` / `inset` | text | 5.90 / 6.32 / 5.69 |
| `chip-ink` on `inset` | text | 11.05 |
| `accent` on `canvas` / `surface` | text | 6.92 / 7.41 |
| `accent-strong` on `blue-tint` | text | 9.23 |
| `accent-on` on `accent` | text | 7.41 |
| `amber-ink` on `canvas` / `surface` | text | 6.98 / 7.48 |
| `amber-on` on `amber` | text | 10.14 |
| `on-navy` on `navy` | text | 17.38 |
| `on-navy-muted` on `navy` / `navy-raised` | text | 10.20 / 8.96 |
| `amber` on `navy` / `navy-raised` | text | 9.64 / 8.46 |
| `sheet-line` on `navy` / `code-ground` | text | 9.54 / 10.09 |
| `correct` on `canvas` / `surface` | text | 5.05 / 5.42 |
| `correct-on` on `correct-fill` | text | 8.93 |
| `incorrect` / `pending` on `surface` | text | 7.17 / 6.11 |
| `line-strong` on `canvas` / `surface` / `inset` | UI | 3.37 / 3.61 / 3.25 |
| `on-navy-line` on `navy` / `navy-raised` | UI | 5.69 / 5.00 |
| `focus` (blue) on `canvas` | UI | 6.92 |
| `focus-on-navy` (amber) on `navy` | UI | 9.64 |
| `sheet-line-dim` on `navy` | UI | 5.53 |

The full list, with where each pair is used, is the JSON file; the test prints any pair that fails
with its ratio.

**Departures from the reference, for contrast.**

- The outline button on navy. The reference draws its edge in translucent `#B7C7E6` at 45 %,
  3.08:1 on plain navy, with a transparent fill, so the band's grid shows behind it: where the
  grid's four line layers cross, the ground under the edge lightens and the edge falls to about
  2.3:1. The build gives the button an opaque `navy` fill and an opaque `on-navy-line` edge
  (5.69:1), so the edge always has plain navy on its inner side.
- The reference has no focus ring on navy; the build's is amber.

The pair list also covers hover states (the amber button's white fill, the primary button's
`accent-strong`), inset and blue-tint grounds, and the replay's states. A test fails when a
colour token that the components or `layout.css` paint has no pair in the list (only `line` and
`grid` are exempt), so the list cannot fall behind the CSS. A second test composes the band's
lightest ground, where the grid's four line layers cross, and holds the text and edges used on
the band to AA against it.

**A known limit.** The coverage test checks that every painted colour has a pair; it does not
check that each component paints its colours on the ground the pair names (that would mean
simulating the cascade). A swap of a component's background is caught only if the new pair is
missing from the list, so a change to a component's colours also updates its pairs.

**Not measured as pairs:** `line` (1.18:1 on `canvas`), used only for hairlines and card edges.
Cards are not controls, so WCAG 1.4.11 does not ask their edge for 3:1; no control relies on
`line` alone. `grid` is decorative. `correct-fill` against its surroundings is under 3:1, so the
revealed option is never marked by the fill alone (section 3).

## 9. Components (`@layer components` in `input.css`)

Direction C components (item 2):

| Class | What it is |
| --- | --- |
| `btn` + `btn-primary` / `btn-secondary` | Pills 48 px tall, 600; primary is the blue fill, secondary an ink label with a `line-strong` edge |
| `btn` + `btn-amber` / `btn-outline-on-navy` | On navy: the amber fill (the page's main call to action) and an outline with an `on-navy-line` edge |
| `pill` | A short status or kind label ("Flagship", "Real-time"): `blue-tint` ground, `accent-strong` text. Not a control |
| `chip`, `chip chip-on-navy` | A mono label in a pill (stack, skills, MBA subjects) |
| `logo-tile` | A white tile, 64 px tall, 16 px radius, holding an organisation's logo beside its name in text; the image's `alt` is the name (ADR-0010) |
| `card`, `card card-focus` | White card, `line` edge, 26 px radius; the navy focus card turns the focus ring amber |
| `band` | The navy band with the two-scale blueprint grid (96 and 24 px lines) on a panning `::before`, 48 px bottom radius, amber focus ring. The header is a 96 px band, so it hands the same grid to the hero without a seam |
| `stats`, `stats-value`, `stats-label` | One rounded panel of four cells with hairline dividers: 2 × 2 on phones, four across from `desktop:` |

Experience (item 4, in `layout.css`): `timeline` is one white panel of lanes; each `tl-track` is a
16-column grid, a column a year from 2011 to 2026, and a bar (`tl-seg tl-seg-<tone>`) takes its
columns from `col-start-*` / `col-end-*` classes that `apps/core/experience.py` computes from the
facts' `period` (`input.css` generates all 34 with `@source inline`). Labels show from the desktop
step; below it each bar keeps its words and years for screen readers only, except the Electrolux
bar (`tl-seg-label-always`), wide enough for "Electrolux Group" on a phone. Each bar has a 1 px
edge in its tone's ink (`amber-ink` or `accent-strong`, dashed for the exchange), which carries the
years at 3:1 when the pale fill and the label do not; in forced-colors mode the edges are
`CanvasText`. Each lane's list is named by its lane (`aria-labelledby`). The cards are `card`
(`card card-focus` for the MBA) with a `logo-tile`; two logos in one tile are split by
`logo-tile-rule`, and a project with no logo file shows its name as `logo-tile-word`.

Skills and Contact (item 5, in `layout.css`): `skills` reuses Experience's kicker and heading
(`exp-label`, `exp-heading`) over `skills-cards`, one `card skills-card` per area with its chips
(`stack skills-chips` of `chip`): one column on a phone, two from 37.5rem, four from 72rem.
`contact` holds a `band band-still contact-panel`: the navy band and its grid with all four corners
rounded and no pan (`band-still` is left out of the loop's selector), the amber kicker, the heading,
the hours from `profile.availability`, and a row of 48 px pills (`btn-amber`,
`btn-outline-on-navy`). The footer (`site-footer`) is one wrapping line of muted text.

Selected work (item 6, in `layout.css`): `work` reuses the kicker and heading over one
`project` panel per project (white, `radius-panel` from 37.5rem): `project-copy` (name, `pill`,
status, title line, body, `project-legend` of numbered `marker`s, chips, the case-study link)
beside a `stage` from 65rem. The stage is a size container on its project's ground
(`stage-quiz` is `ql-stage`): a caption, then `stage-bar`, the "Replay" label (`stage-label`
with its dot) and `stage-controls`, a slot that keeps one 48 px row for the two buttons the
replay script adds, so their arrival moves nothing. Once the buttons exist the bar is sticky at the top of the screen,
so a phone reader can pause while the tall stage scrolls past. Each block that changes from state
to state (the question, each tile, the caption, the phone's result; nutriapp's clock, review pill
and totals) keeps the size of its largest version with no script measuring it (item 7a): the live
layer and an invisible copy of every version the server lists share one grid cell (`.layers`,
`.layers-inline`; the copies are `.layer-copy`, `visibility: hidden` and `aria-hidden`), so CSS
sizes the block before the first paint, at any width and with any font. Measured layout shift is
0.0005 over the quiz's first two questions at 320, 360 and 390 px. The script used to measure
every state instead; that forced a layout per state and cost 0.8 s of Lighthouse's simulated
blocking time (`docs/qa/v7-item7a/`).
QuizLive's screens (`quiz-*`) use its own colours (`ql-*` tokens, nowhere else): lettered
answer tiles (A violet, B green, C red, D graphite) that turn white with muted words after the
reveal (no opacity, so the words keep 4.5:1), a countdown ring drawn with `pathLength="100"`
(empty by default, the final state), a native `<progress>` for the answers, and a leaderboard
table with fixed columns (`table-layout: fixed`, so no state moves the names) whose rows slide
with `transform`; the phone's player carries a `quiz-me` tag ("Phone") as well as the row's
colour. The phone is a CSS frame (`quiz-phone`); host and
phone sit side by side when the stage is 36rem wide. The stage's numbered markers repeat the
legend for the eye only (`aria-hidden`).
nutriapp's screens (`nu-*`, item 6b) use its own colours (`nu-*` tokens, nowhere else) on the
`stage-nutri` ground: a consultation card (initials, the REC clock in a red pill, a waveform,
the transcript as speaker bubbles, the AI draft's answers each with its source sentence in
amber and a red dose flag, then the review pill: a status word, not a control, so it is an
outlined label before approval and a green fill after), a meal plan whose energy, protein,
carbs and fat totals are numbers in rows (no bars: no fact gives a target), and an agenda
whose attributes are independent tags. A `stage-note`, under the caption and outside the
sticky bar (so the bar is no taller than QuizLive's on a phone), says in words that the patient and data are
invented. The script reveals one element per moment (`data-nu-step`); a later element keeps
its box with `visibility: hidden`, so nothing moves; a cited line gets an inset amber edge
(`box-shadow`, no border). The recording is a timeline: still bars, the recorded
sound, behind a cover that draws back from left to right while the consultation records, its
edge the playhead in the REC red. The replay's own clock sets how much is recorded
(`--nu-recorded`, from replay.js), so a pause holds the playhead where the clock stands and a
resume goes on from there; between ticks it glides (`--duration-tick`, not under reduced motion).
Arriving by Step it stands just begun, the playhead at the left; stopped or without script it is
whole. The REC dot
blinks only while the stage is both recording and playing (`is-recording.is-playing`,
`--duration-blink`). Transcript and draft, and plan and agenda, sit side by
side when the stage is 30rem wide. The engine's hooks are shared by both stages
(`data-replay-controls`, `data-replay-live`).

Carried over until the items that rebuild them: `skip-link`, `wordmark`, `link`, `link-tap`,
`draft-badge`, `state-label`, `panel`, `outcome-*`, `readout`, `annotation`, `figure-*`,
`callout-*`, `log-*`, `title-block-*` and `kv-*` (the Home of part 1a uses them).

The résumé (`resume-*`, item 7b) is a document, not a landing page: one column of reading
width (`--container-measure`) on a phone, and from 48rem each section's heading (`resume-h2`, the
mono label style) moves to an 11rem column on the left. Entries are an `h3` with an optional
`pill`, plain lines and the stack as `chip`s. Contact links and certificate links keep a 44 px tap
area without moving the text. `@media print` turns the same page into the printed résumé:
- the site header, footer and the PDF button are hidden;
- the body is white (`print:bg-surface` on `<body>`, since a utility outranks a component);
- each link's address is written after its words;
- the page is plain block flow. A grid section did not break across pages: a whole section
  jumped to the next page and left half a page blank.

- body text is 14 px (`--text-sm`), the usual résumé size, which fits the résumé on 3 pages;
- pages break between lines, never inside one, and a heading stays with what follows it.

`@page` sets A4 with 16 mm margins. The PDF (item 7b2, ADR-0011) uses this same sheet. WeasyPrint
does not read `@property`, so rules the PDF needs cannot rely on Tailwind's registered properties
(the chips' `border-style` is set plainly in print).

Rules for every component:

- Templates compose classes (`btn btn-amber`); Tailwind v4 cannot `@apply` a component class.
- No colour, radius, shadow or duration literal outside the `@theme` block: `test_tokens.py`
  fails on any colour literal in `input.css` or `layout.css`.
- **Every list styled without markers carries `role="list"`** (chips, stats, navigation): Safari's
  VoiceOver stops announcing a list whose markers were removed.
- Standalone links are `link link-tap` (44 × 44 px); primary actions are `btn` (48 px).

## 10. The motif

ADR-0006 forbade blueprint grids and dimension lines. Direction C uses them once, in the hero, to
tell the career as a story (ADR-0010): the grid on the navy band and the drawing sheet, whose
dimensions (380, 200, Ø 68) are the real CSS values of the card that follows. Below the hero, no
section uses the motif, and nowhere are numbers invented: no fake part numbers, tolerances or
revision tables. The title block of the drawing sheet holds only real years from approved facts.

## 11. Size budget

Rule 7: HTML + CSS + JS of the home page under 200 KB compressed, fonts included. `build_static`
measures every published page (gzip level 9 of the HTML and every same-origin file it loads,
WOFF2 counted as is) and fails a page over the budget.

| Asset | Raw | gzip |
| --- | --- | --- |
| `static/dist/site.css` (item 2) | 41,231 B | 7,462 B |
| `aw-sans-roman.woff2` (preloaded) | 27,468 B | — |
| `aw-sans-italic.woff2` | 29,912 B | — |
| `aw-mono-regular.woff2`, `aw-mono-medium.woff2` | 12,284 B, 12,568 B | — |

Measured by `build_static` on 2026-11-23: the Home weighs 95.7 KB (93.9 KB before item 2), the
404 page 89.2 KB. A font file is downloaded only when text uses that face.

## 12. Decisions

- **Direction C** (Antony, 2026-11-22, ADR-0010): palette, radii, shadows, motion, the motif in
  the hero, logos as identification, mobile-first.
- **Weight 700** (item 2, 2026-11-23): about 1 KB for both files (section 4.1).
- **Dark theme suspended** (ADR-0010; D4).
- **Font names** "AW Sans" and "AW Mono" (Antony, 2026-11-17), required by the OFL.
- **Tailwind's licence banner** stays in the built CSS: a comment, no request.
