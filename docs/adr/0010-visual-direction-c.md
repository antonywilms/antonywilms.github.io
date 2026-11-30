# ADR-0010: Visual direction C, "Blueprint to Product", replaces the combined direction

- **Status:** Accepted (Antony, 2026-11-22)
- **Date:** 2026-11-22
- **Supersedes in part:** [ADR-0006](0006-visual-identity.md): its composition, colour, radii,
  shadow, motion, motif, icon and logo rules. ADR-0006's fonts (IBM Plex as AW Sans and AW Mono,
  with their licence duties), its contrast measurement method, its honesty rules for the replay and
  its raster-file generator stay.

## Context

ADR-0006 (2026-11-18) chose the combined direction of V.6 round 2. Before V.7 went past the Home
page, Antony reviewed the built page and listed thirteen problems (2026-11-22):

- the home page was dense, and the QuizLive proof panel was confusing;
- the "how I work" process facts did not interest a buyer, and the CS50 → QuizLive background was
  not attractive;
- nutriapp, the main project, had no demo;
- the page was monochrome, with small type, small radii and weak hierarchy;
- the engineering career was hard to read, while a site with a logo per career stage was easy to
  understand.

Three new directions were designed on a claude.ai canvas with the same content: A "Night Studio"
(dark, contour lines), B "Bento Daylight" (light, colourful bento) and C "Blueprint to Product"
(a navy blueprint band; the career told as a drawing that becomes software). Antony chose C and
asked for eight changes, all applied in the reference:

1. the hero drawing becomes a short web-code snippet and then the rendered card;
2. the positioning is broader than Django ("Now I build them as software");
3. the stats strip shows a bigger, still true, picture of his software work;
4. the software track is continuous from 2022, with no gap between 2023 and 2026;
5. company and school logos on each experience card;
6. a clearer heading for the work section;
7. the MBA as a focus card;
8. 2024–25 filled with real work.

The reference page, its screenshots and the handoff are in
[`docs/design/direction-c/`](../design/direction-c/). The handoff was written before this record;
where the two differ, this record wins.

## Decision

V.7 builds direction C. [`reference.html`](../design/direction-c/reference.html) and its
screenshots replace `docs/prototypes/visual-identity/combined/` as the visual reference. The
reference is a picture, not code. It has 32 `style=""` attributes, literal colours and fixed
copy, and the build takes none of them. Every colour, radius and duration is a token in
`assets/css/input.css`, every sentence comes from the copy layer (ADR-0009) and its facts
(ADR-0002), and the Content Security Policy stays as it is.

**Mobile-first.** From this record on, the site is designed and built mobile-first:

- the base CSS is the phone layout (360 px wide); larger screens add to it with `min-width` media
  queries and container queries, never the other way round with `max-width`;
- every section is designed and checked at 360 and 390 px before 1440 px;
- touch targets are at least 44 × 44 px, and the primary actions are 48 px tall;
- nothing on a phone depends on hover;
- the page budget is measured on the mobile profile first.

The reference was drawn desktop-first (its breakpoints are `max-width: 1040px` and `600px`), so
its two breakpoints become `min-width` steps at 600 px and 1040 px.

**Page map.**

- Home is one long page: hero, Selected work, Experience, Skills, Contact. The header links are
  anchors on Home: Work, Experience, Skills, and "Email me".
- The About and Contact pages of plan section 7.1 are absorbed into Home.
- `/resume` stays, as HTML and PDF.
  - **Revised 2026-11-30 (Antony, item 7b):** the header gets one page link, "Résumé", after
    the anchors. Without it nothing on the site led to the HTML résumé (the Contact panel's
    "Résumé PDF" goes to the PDF). Like the anchors it shows from 600 px; on a phone the header
    keeps the monogram, the name and "Email me". About and Contact stay absorbed into Home.
- The case studies stay, starting with `/work/quizlive`: "Read the case study" on each project
  panel goes there.

**Palette.** One light theme:

| Role | Colour | Used for |
| --- | --- | --- |
| Navy | `#0A1A33` | Hero band, contact panel, MBA card |
| Raised navy | `#0F2547` | Raised surfaces on navy |
| Paper | `#F6F7F9` | Page |
| Ink | `#0B1324` | Text |
| Muted | `#566074` | Secondary text |
| Line | `#E1E5EC` | Borders |
| Blue | `#1749C9` | Links, the product accent, the software lane |
| Amber | `#FFB224` | The brand accent on navy, the engineering lane |
| Dark amber | `#7A4A00` | Amber-family text on light grounds |
| Success | `#007A48` | "Correct" and confirmations |

The drawing on the sheet uses two blues (`#9EC1FF` and `#6F92CF`), the grid is translucent blue,
and the code panel's ground is `#07142A`.

These are the reference's values. Item 2 turns them into tokens and measures every text and UI
pair with ADR-0006's method before they ship. A pair that fails is changed, never accepted.
- **Dark mode.** Plan decision D4 (follow the system) is suspended. Direction C was designed in
  one theme, and its navy bands already give the page its dark moments. A dark theme is a later
  item, if at all.

**Type.** AW Sans and AW Mono, self-hosted, with no third-party fonts. The reference's headings use
weight 700, and the current subset covers only 400 to 600. Item 2 widens the variable subset to
700 and records the new file size, or uses 600 if the extra bytes do not pay for themselves. Body
text is 15 to 18 px, and section headings are large.

**Shape.**

- **Radii:** 999 px for pills, 26 px for cards, 28 px for the sheet, about 36 px for project
  panels, 16 px for logo tiles and 48 px for the bottom corners of the hero band.
- **Shadows:** allowed, soft and few. They are tokens, never utilities with literal values.

**Hero.** A navy band with a two-scale blueprint grid holds the portrait, the eyebrow, the H1, the
lead, the two calls to action, the availability chip and a four-cell stats strip. Beside them sits
**the drawing sheet**, a CSS-only 15-second loop in three phases:

1. a technical drawing of a profile card;
2. the HTML and CSS that repeat its dimensions;
3. the rendered card.

The sheet is decorative and repeats real content, so it is `aria-hidden`.

**Motion.** Antony likes the loops, and they stay as designed: the grid pan (40 s), the hero loop
(15 s), the availability dot (2.4 s) and the project replays. WCAG 2.2.2 (level A) requires a way
to pause motion that starts by itself, lasts more than 5 seconds and sits beside other content.
`aria-hidden` does not exempt it. So:

- **The hero's pause control works without JavaScript.** It is a native checkbox styled as a
  small "Pause animation" toggle, with a visible label, in the hero. A selector such as
  `.hero:has(.motion-toggle:checked)` sets `animation-play-state: paused` on the grid, the sheet
  and the dot together. A keyboard and a screen reader reach it as an ordinary checkbox, and it
  needs no script, so it also works where the CSP or a blocked file stops scripts.
- **The replays** keep their own pause control. Their animation is driven by the replay script
  (ADR-0006), so without JavaScript they show a still, final state and nothing moves.
- **Reduced motion.** Under `prefers-reduced-motion: reduce` nothing moves. The sheet shows the
  drawing faintly under the finished card, without the code panel or the phase labels.
- **The rule this relaxes.** The grid pan and the dot are atmosphere, not proof of a skill.
  CLAUDE.md's rule against animation that demonstrates nothing is relaxed for these two only, by
  Antony's choice; nothing else moves without showing how something works.

**The motif.** ADR-0006 forbade blueprint grids and dimension lines (design system, section 10).
Direction C uses them once, in the hero, to tell the career as a story: engineering, then
software. The dimensions on the drawing (380, 200, Ø 68) are the real CSS values of the card that
follows, never invented numbers. Below the hero, no section uses the motif, with one exception
recorded in V.7 item 5 (plan approved by Antony on 2026-11-24, following the handoff): the
contact panel that ends Home is a navy band with the same grid, held still (`band-still`), so the
page closes on the ground it opened with. It carries no dimension lines and never moves.

**Selected work.** nutriapp and QuizLive appear as large panels. Each panel pairs copy, with
numbered markers, with a scripted replay on synthetic data, labelled **"Replay"**, never "Live
demo": the real demos are v2 (ADR-0008). nutriapp ships in v1. Antony expects his partner's
agreement before launch (D7), and its panel and every sentence that names it wait for that
agreement and for its facts to be approved. A version of the page without nutriapp must still
read well, as a fallback.

*Recorded in V.7 item 6 (Antony, 2026-11-25):* the QuizLive replay keeps part 1b's synthetic
game (three web questions, five invented players) in the new look; the server log is no longer
drawn (the legend's server-authority item carries that point, and the log's lines remain as the
narration a reader hears when stepping); "How I work" and the CS50 row leave Home, as the page
map above says. QuizLive's own colours enter as `ql-*` tokens, used only inside its replay.

**Experience.** A two-lane timeline covers 2011 to 2026: product engineering in amber, software
from 2022 in blue. Below it are cards with logo tiles, and the MBA is a navy focus card. Timeline
positions are computed from fact dates in the view and emitted as classes, never `style=""`.

**Logos.** This replaces D17's narrow rule. Logos of real employers, schools and Antony's own
projects identify them; they are not decoration, so they are allowed on the experience cards and
the timeline:

- each logo sits in a white tile, with the organisation's name in text beside it and as its `alt`
  text;
- logos stay in their own colours;
- no "trusted by" row.

ADR-0006's "no icons" stays for interface and technology icons. The files in
[`static/img/logos/`](../../static/img/logos/) are **provisional**. Their sources are in that
folder's README, a table with one row per file, and `manage.py build_static` refuses to build
while any row is marked provisional.

The table fails closed. Each of these stops every build, the quality gate's included:

- a logo file without a row, or a row without a file;
- a row the build cannot read;
- a status other than `official` or `provisional`;
- logo files with no README.

`scripts/check.py` and CI pass `--allow-provisional`. It builds the tree for the quality gate and
prints "NOT PUBLISHABLE", and the publishing job must never pass it. Before launch, each file is
replaced by the organisation's official one (SVG where one exists), and its brand rules are
checked.

**What the hero says.** Every sentence about Antony comes from `content/facts.yaml`. Decided by
Antony on 2026-11-22:

- **Availability** follows plan decision D11 exactly: Home shows "up to 25 hours a week" and the
  UTC offset, and Contact shows the clock hours in the reader's time zone. "US afternoons" is not
  used, because 18:00–00:00 in Brasília is evening on the US East Coast.
- **Title.** The title "Global & Regional Domain Manager" may appear on Home, in full: never cut
  to "Global", which drops half of it. This lifts the rule of 2026-11-16 that kept it on About and
  the résumé only. The stats strip may say "Global & Regional / Domain Manager at Electrolux
  Group".
- **Internal work at Electrolux** is mentioned generically, in the words Antony approved
  (`career-electrolux-internal-tools`): "2025–2026: built an internal Python tool that automates
  engineering report preparation at Electrolux Group, as his Lean Six Sigma Yellow Belt
  project." It says what kind of work the tool does and in which language. No tool name, data,
  file format, image or figure appears, and nothing else about it is added.
- **Languages.** English, Portuguese and Spanish appear in the Skills section on Home. German
  stays on the résumé only. This revises D9.
- **Headline.** The hero's H1 is copy: "I've engineered products since 2011. Now I build them as
  software." It cites `career-product-development-since-2011` and the draft
  `profile-positioning-software`, so it renders only once that draft is approved.
  `profile.headline` is the line in the page's meta description, the social card and the
  résumé. In item 3 it becomes `profile-headline-full-stack`, which Antony approved:
  "Full-stack Python/Django developer building AI-powered and real-time web apps, with a
  background in mechanical product development since 2011." The wording is "AI-powered" (apps
  that call an AI model), not "AI-assisted", which also reads as "built with AI help".

## Alternatives considered

- **Keep the combined direction and fix its hierarchy** (bigger headings, a second colour). It
  would have fixed the type but not the dense home, the confusing panel or the hard-to-read
  career, which are composition problems.
- **A "Night Studio".** It is a dark-first skin. The research found dark-first developer pages hard
  to tell apart (trap 5), and it puts every proof on one dark ground.
- **B "Bento Daylight".** It is the most colourful, but a bento grid gives every fact the same
  weight: the hierarchy problem again, in colour.

## Consequences

- **Superseded material.** Plan sections 7.1, 7.2 and 8 of
  [`docs/visual-identity-plan.md`](../visual-identity-plan.md) and the V.5/V.6 prototypes become
  history. The prototypes are frozen: item 2 removes them from `build.py --check`, so new tokens
  do not change their look.
- **What V.7 parts 1a and 1b leave behind.** Part 1a (base layout, copy layer) stays as the
  foundation. Part 1b's replay engine is reused in item 6 with a new look and script: server-built
  states, a `json_script` block, the live region and the controls.
- **Design system.** `docs/design-system.md`, the tokens and the contrast measurements are
  rewritten in item 2.
- **Raster files.** The social card and favicons are regenerated with `raster-assets.mjs` once
  the tokens and the headline change.
- **New facts.** Antony approved three:
  - the headline, `profile-headline-full-stack`;
  - the internal tool, `career-electrolux-internal-tools`;
  - the MBA focus, `education-mba-fgv-focus`.

  Five stay drafts until he approves them:
  - the positioning, `profile-positioning-software`;
  - software since 2022, `software-writing-code-since-2022`;
  - the spec-to-application line, `software-full-stack-spec-to-product`;
  - the QR code tool, `software-qr-code-generator-2024`;
  - the Yellow Belt, `education-lean-six-sigma-yellow-belt`. The certificate (Seta
    Desenvolvimento Gerencial, 24 March 2026) records a 16-hour training, so the claim says
    "training", not "certification"; the wording waits for Antony.
- **Celery and Redis.** Antony added them to `skills-backend` (approved). They are in use in
  nutriapp's private repository, which is their evidence.
- **The reference names nutriapp.** `reference.html`, its screenshots and this record describe
  nutriapp in a repository that becomes public at launch, before the partner's agreement (D7).
  The launch blocker for the nutriapp drafts (`docs/visual-identity-plan.md`, risks table) covers
  them too: if the partner does not agree, they are replaced before the repository is public.
- **Tests with people.** The 10-second test with three real people and the real-device checks
  (ADR-0006, moved to F3) now test direction C.
- **Build order.** Each item gets its own plan, and `PLANNING.md` lists them:
  1. this record;
  2. tokens and base components;
  3. hero and drawing sheet;
  4. experience;
  5. skills, contact and footer;
  6. selected work with the replays;
  7. responsive, accessibility and performance QA.
