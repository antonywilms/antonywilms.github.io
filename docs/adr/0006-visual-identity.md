# ADR-0006: Visual identity: the combined direction, its tokens and its fonts

- **Status:** Accepted; superseded in part by [ADR-0010](0010-visual-direction-c.md) (composition,
  colour, radii, shadows, motion, motif, icons and logos). The fonts, the contrast method, the
  replay's honesty rules and the raster-file generator stay.
- **Date:** 2026-11-18

## Context

The site is itself the first portfolio piece, so its craft is judged with its content. Phase F2
([`docs/visual-identity-plan.md`](../visual-identity-plan.md)) took the identity through six
steps before any page is built in Django:

- **V.1 research** (2026-11-16): 16 reference sites and 20 job postings, in
  [`docs/research/`](../research/) and section 11 of the plan. Its traps include the shared
  dev-tool page skeleton (trap 5) and drawing-themed costume (trap 11).
- **V.2 strategy and V.3 copy**: the direct buyer as first reader (D12), and page scripts in
  [`docs/copy/`](../copy/) with every sentence tied to a fact id (ADR-0002).
- **V.4 base** (2026-11-16, decisions 2026-11-17): tokens in
  [`assets/css/input.css`](../../assets/css/input.css), two self-hosted font families, a monogram,
  measured contrast; all of it in [`docs/design-system.md`](../design-system.md).
- **V.5 prototypes** (2026-11-17): three directions on that base, with the same copy, the same
  section order and the same scripted replay, in
  [`docs/prototypes/visual-identity/`](../prototypes/visual-identity/): **A, drawing sheet** (the
  full annotation set, hairlines, mono section labels), **B, product console, reduced** (D13: the
  demo as the hero object in framed panes, no dark-first skin, no ⌘K) and **C, editorial**
  (type-led, one centred column, few rules).
- **V.6 round 1** (2026-11-17): reviewer agents reviewed the three directions; their findings were applied to the prototypes (commit `b4a32ea`, "apply the V.6
  review findings") and the third measurement run, the comparison and a recommendation (A, with
  C's larger section headings) are in the prototypes' README.
- **V.6 round 2** (2026-11-18): after round 1, Antony chose one combined direction (D16). It was
  built in `combined/`, measured with the same method, reviewed by eleven reviewer agents
  including the `recruiter-persona`, and its review findings applied (commit `3fc0bca`; the
  reviewers and the persona's result are in the prototypes' README, "Round 2 review").

The plan asked for a 10-second test with three real people and a check on a real iPhone and Mac
before this record. On 2026-11-18 Antony moved both to F3, on the site's final domain, before
launch, and approved closing V.6 with this ADR now. Decision D2 (which of the three headlines) waits for those
tests.

## Decision

The site is built in the **combined direction** of V.6 round 2, on the V.4 tokens and fonts,
plus the two narrow-phone breakpoints and the 500 fallback face added in V.5 and the three colour
tokens added in round 2. The prototype pages
[`combined/index.html`](../prototypes/visual-identity/combined/index.html) and
[`combined/work-quizlive.html`](../prototypes/visual-identity/combined/work-quizlive.html) are the
reference for V.7.

**Composition (D16).**

- **Hero: B's, made lighter, in two lines.** Line 1 says who: the portrait (D3:
  `static/img/antony-192.webp`, 192 × 192, drawn at 56 px on a phone and 72 px from 1024 px, with
  empty alt text because the name beside it says who it is), the name as the `<h1>` and the
  headline. Line 2, after a hairline, says how to reach him: the availability line, the contact
  actions, GitHub, LinkedIn, and the location with the English level. The portrait appears on
  Home and About only (D3).
- **Proof panel: B's**, with the host's screen drawn as a laptop and the player's as a phone
  (CSS rules and the two token radii, no image, no shadow) and "What the server sent" beside them
  from 1152 px. The revealed right answer is filled; the player's own choice has its own edge and
  the words "Your answer".
- **Below the panel: A's sections**, with about a third more vertical space: hairlines between
  zones, mono section labels in a gutter, ruled lists and the title block as the footer.

**Tokens.** Defined once in `assets/css/input.css` (`@theme static`, light, and a
`prefers-color-scheme: dark` block); values, uses and contrast are in `docs/design-system.md`,
sections 3 to 7 and 11. The families:

- **Colour roles:** `canvas`, `surface`, `inset` (grounds); `ink`, `muted` (text); `line`
  (decorative hairlines), `line-strong` (edges that identify a component); `accent`,
  `accent-strong`, `accent-on`, `focus` (= accent); the demo states `correct`, `correct-fill`,
  `correct-on`, `choice` (= ink), `incorrect`, `pending`, `live` (= accent), `replay` (= ink);
  `selection` and `backdrop`. `correct-fill`, `correct-on` and `choice` are the round-2
  additions. Every text pair is at least 4.5:1 and every UI, graphic and focus pair at least 3:1,
  computed in both themes; `correct-fill` is under 3:1 against its surroundings and is therefore
  never the only mark (design system, section 11).
- **Type scale:** `text-xs` to `text-5xl` with their own line heights (body 17/28 px), weights
  400, 500 and 600 only, three tracking tokens, one leading token.
- **Spacing and measure:** Tailwind's 4 px rhythm plus `--spacing-tap` (44 px); a 42 rem reading
  measure and a 76 rem page; two narrow-phone breakpoints (`2xs` 360 px, `xs` 400 px).
- **Radii and rules:** 2 px and 4 px (`rounded-full` only for circular markers); 1 px and 2 px
  rules. **No shadows:** every shadow, blur and Tailwind default palette is cleared, so no utility
  for them exists.
- **Motion:** four durations from 100 to 250 ms, an ease-out and an ease-in-out curve, no spring;
  nothing moves on load except the demo, and every duration is 0 under
  `prefers-reduced-motion`.

**Fonts.** Two self-hosted families, four WOFF2 files, 81,072 bytes together:
**IBM Plex Sans** (variable 3.000, `wght` 400–600, roman and italic: 26,984 and 29,236 bytes) for
every word you read, and **IBM Plex Mono** (2.005, 400 and 500: 12,284 and 12,568 bytes) for
annotations only. Both are under the SIL Open Font License 1.1 with the Reserved Font Name "Plex"
(line 1 of each licence file). A subset is a Modified Version under the OFL, and condition 3
forbids a Modified Version from using the Reserved Font Name, so the subsets are renamed
**AW Sans** and **AW Mono**; the copyright, trademark and licence name records are kept. The
licence texts sit next to the fonts, in `static/fonts/LICENSE-IBM-Plex-Sans.txt` and
`static/fonts/LICENSE-IBM-Plex-Mono.txt`, and are collected and served with them (condition 2).
Sources, package versions and SHA-256 hashes of every original and subset are in the design
system, section 4.3; the subsetting commands in section 4.4.

**Theme.** It follows the system setting (D4); there is no toggle in v1 (D5).

**One accent.** The redline vermilion marks only what to act on and what changed: the primary
action, the focus ring, the live dot, the key log entry, link underlines on hover, the draft
badge (local preview only) and the monogram's crossbar. Never headings, backgrounds or
decoration.

**The motif annotates software only.** A numbered figure with a parts list, annotation labels
that name real parts of the demo, the server log, a footer title block filled only with data the
server renders, and the state label. A dashed line means one thing: not real yet. Dimension
lines, tolerance marks with invented numbers, blueprint grids, crosshairs, drafting typefaces and
fake part numbers are forbidden (design system, section 10).

**No icons** (D15): technologies and languages are a plain text list.

**Employer logos** (D17, added 2026-11-21): allowed only on the career timeline, beside the
company's name, which stays in text; never in place of the name and never as a "trusted by" row.
Each logo is the employer's official SVG with its drawing unchanged, single-colour in the text
colour (`currentColor`, so it works in light and dark), as tall as the text, with descriptive alt
text, about 2 KB, inside the 200 KB page budget. Files live in `static/img/logos/`, with each
file's source and download date in that folder's README. Approved for Volvo Group and Electrolux
Group; X1 Tecnologias has no official logo and stays text only.

**Headline.** The site renders `profile.headline` (variant A of plan section 7.4) until D2 is
decided after the tests with real people; the winner replaces `profile.headline` once Antony
approves it.

**Raster files.** The social card (1200 × 630, light theme only, showing only `profile.name` and
`profile.headline` and the monogram) and the PNG and ICO favicon fallbacks are generated from
`content/facts.yaml`, the tokens, the roman font file and the two SVGs by
[`docs/design-system/raster-assets.mjs`](../design-system/raster-assets.mjs). Files, sizes and the
tags V.7 adds are in the design system, section 8.

## Alternatives considered

The reasons below are the risks recorded in the prototypes' README comparison and in the plan's
direction table (section 8).

- **A alone (drawing sheet)** — recommended after round 1, and its sections are kept. Its first
  screen held the most to read: the README notes that a reader may need more than 10 seconds to
  see what each pane is, and that its small mono section labels are quieter than headings. The
  combined direction keeps A's sections and annotations and takes B's compact hero and panel for
  the first screen.
- **B alone (product console, reduced)** — the proof is impossible to miss, but every section on
  a framed `surface` repeats the shared dev-tool skeleton the research warns about (trap 5), and
  its identity row was small next to the demo. The combined direction keeps B's hero and panel,
  makes the hero lighter, gives it the portrait, and drops the framing below the panel.
- **C alone (editorial)** — reads fastest as writing, but at 1440 px only the top of the host
  screen (question, timer, first options) was in the first screen, so the replay read as one
  element among the text: it under-proves exactly where the plan said C was at risk. Its italic
  notes also download the italic file (+29 KB on both pages).

## Consequences

- **V.7 rebuilds, it does not copy.** The prototype CSS (`base.css`, `combined/style.css`) and
  the prototype scripts are not shipped. V.7 writes the components in `templates/components/`
  (Django 6 template partials where HTMX swaps them) and the pages from `apps.core.facts`,
  using the tokens and component classes already in `input.css`. The parts in
  `docs/prototypes/visual-identity/parts/` are already Django template partials, which shortens
  the port. A, B and C stay in the folder as the record of round 1.
- **Measured before the build.** With the combined direction, the prototype Home page is
  75.3 KB Brotli with fonts and the portrait (budget 200 KB), CLS 0.0000 and a median mobile LCP
  of 1.68 s under simulated slow 4G (README, round 2). V.7 has to keep these numbers on the real
  stack (HTMX and Alpine.js are not in them yet).
- **Not yet tested with people or Safari.** The 10-second test with three real people and the
  check on a real iPhone and Mac happen in F3, on the final domain. They may change details,
  such as the headline (D2). A change to the composition or the
  tokens would be a new ADR that supersedes this one.
- **Generators to maintain.** The prototypes' `build.py` stays covered by `scripts/check.py` and
  CI. `raster-assets.mjs` is a Node script outside the coverage gate and outside CI (its text
  rasterisation depends on the Chrome version and the operating system); it must be re-run by
  hand whenever `profile.name`, `profile.headline` (for example after D2), a colour or type token
  or the monogram changes. It refuses to run if the SVGs' hex colours no longer mirror the
  tokens, if the profile is not approved, or if the card's text overflows.
- **Licence duties travel with the fonts.** Any new font file is subset and named the same way
  and ships with its licence text; the names "AW Sans" and "AW Mono" stay. Images made with the
  fonts, such as the social card, are documents created using the Font Software, which the OFL
  does not restrict (condition 5).
- **Known gaps carried to F3:** Android without Arial falls back to `system-ui` without metric
  overrides, and the screen-reader behaviour of the live region and the scrollable log was
  checked in the DOM, not with a real screen reader (design system, section 13.1; README, "Not
  measured").
