# Direction C — "Blueprint to Product": handoff for V.7

- **Date:** 2026-11-22
- **Source:** the claude.ai design canvas "Portfólio — 3 direções de design", board C (revision 5), and
  the study "Estudo — novo design do portfólio" (claude.ai doc). Antony chose direction C on
  2026-11-22 after critiquing the V.6 combined direction (13 points: dense home, confusing
  QuizLive panel, monochrome, small type, small radii, weak hierarchy, no working demos of
  nutriapp, engineering career hard to read).
- **Status:** chosen by Antony; recorded in
  [ADR-0010](../../adr/0010-visual-direction-c.md), which **overrides this handoff wherever the
  two differ** (availability, the Domain Manager title, internal work, languages, motion, logos,
  page map, mobile-first). Imported into this repository on 2026-11-22: the draft ADR became
  ADR-0010, the proposed facts were merged into `content/facts.yaml` (ADR-0010 lists which are
  approved), and the logos moved to `static/img/logos/`. On 2026-11-23 the reference's copy was
  corrected to the facts and the decisions, and the screenshots were retaken from it.

## What is in this folder

| File | What it is |
| --- | --- |
| `reference.html` | The whole home page as one static HTML file. Open it in a browser from this folder: it loads the repo's own fonts (`static/fonts/`) and portrait (`static/img/`). **A visual reference, not code to copy** (see "Rules that the reference breaks"). |
| `screenshots/page-1440.png`, `page-390.png` | Full page at 1440 px and 390 px, animations frozen. |
| `screenshots/hero-*.png` | The hero sheet in each phase of its loop: drawing, transition, code, product. |
| `static/img/logos/` (moved there) | Provisional logos: Electrolux Group, Volvo, UFPR, BME, FGV. See "Logos". |

## The page, top to bottom

The sections and their order are final. Copy below is the reference's wording; every sentence
about Antony must still come from `content/facts.yaml` (ADR-0002) — the "Fact" column says which.

### 1. Hero band (navy, blueprint grid)

- Full-width navy band (`#0A1A33`) with a two-scale blueprint grid (96 px and 24 px lines) that pans
  slowly (40 s loop); rounded bottom corners (48 px).
- Nav: monogram "AW" in an amber outlined square + name; links Work, Experience, Skills; amber
  pill "Email me". Phone: only the monogram, the name and "Email me".
- Left column:
  - eyebrow, mono, amber, uppercase: portrait (56 px, radius 18 px) + "Full-stack developer · Python ·
    JavaScript · Curitiba" — *fact:* `profile-headline-full-stack` + `skills-frontend` / `skills-backend`.
  - H1, 42–78 px fluid, weight 700, tracking −0.03em: "I’ve engineered products since 2011. **Now I
    build them as software.**" (second sentence amber) — *fact:* `career-product-development-since-2011`
    + new positioning (draft `profile-positioning-software`).
  - lead: "Since 2011: product development at X1, **Volvo** and **Electrolux** — requirements,
    validation and engineering change, now applied to software, from the database to the
    interface: an AI-powered clinical SaaS and a real-time quiz platform." — *facts:*
    `career-*`, `nutriapp-what` (draft), `quizlive-what`.
  - CTAs: "Email me" (amber pill) and "See the work" (outlined pill), min height 48 px.
  - availability chip with a pulsing green dot: "Available for contract work · up to 25 h/week ·
    UTC-3" — *fact:* `profile.availability`. Home shows the hours per week and the offset; the
    contact section shows the clock hours (decision D11, ADR-0010).
- Right column: **the drawing sheet**, the signature animation (next section).
- Below both columns: a four-cell stats strip (one rounded panel, 1 px dividers; 2 × 2 on phones):
  - **2011** in product development since — `career-product-development-since-2011`;
  - **Full stack** AI SaaS and real-time apps, from spec to working application — draft
    `software-full-stack-spec-to-product`, and see the truth note below;
  - **Global & Regional** Domain Manager at Electrolux Group — `career-electrolux` (never cut to
    "Global");
  - **3** Harvard CS50 certificates — `education-cs50x/p/w`.

### 2. The drawing sheet (hero animation)

One 15-second CSS loop, three phases, labelled by three pills at the top-left ("01 drawing",
"02 code", "03 product"; the active one turns amber). Desktop also shows a title block at the
bottom-right: DRAWN BY A. WILMS / REV A drawing · 2011 / REV B code · 2022 / REV C product · 2026.
On phones the title block is hidden and the pills carry the years ("01 drawing · 2011" …).

| Time (of 15 s) | Phase | What happens |
| --- | --- | --- |
| 0 – 36 % | 01 drawing | An SVG technical drawing of a card draws itself (stroke-dashoffset with `pathLength="1"`): centre lines, a 380 × 200 rounded plate, a Ø 68 circle, three text lines and a button outline; amber dimension lines with "380", "200" and "Ø 68". Then it fades. |
| 32 – 67 % | 02 code | A dark code panel (`card.html` / `card.css` tabs) types in line by line (clip-path reveal, 0.35 s apart): the `<article class="card">` markup with the avatar, the name, "Product engineer → software" and an "Email me" link, then `.card { width: 380px; height: 200px; }` and `.avatar { width: 68px; } /* Ø 68 */`. **The CSS repeats the drawing's dimensions**: that is the story — the drawing becomes code. |
| 62 – 100 % | 03 product | The rendered card appears where the drawing was: Antony's portrait in the Ø 68 circle, "Antony Wilms", "Product engineer → full-stack developer", a blue "Email me" pill, three window dots. |

Implementation notes:

- The sheet is a size container (`container-type: inline-size`); the code and the card size their
  type in `cqi`, so the whole sheet scales from 1440 px down to a 360 px phone.
- Everything in the sheet is decorative and repeats real content: `aria-hidden="true"` on the
  sheet, the portrait inside it with `alt=""`.
- `prefers-reduced-motion: reduce`: no animation; show the drawing at low opacity under the
  finished product card; hide the code panel and the pills.
- CSS only — no JavaScript needed for this loop.

### 3. Selected work — "Two products I built end to end."

Two large project panels (radius ~36 px), each with copy on one side and an animated **scripted
replay** of the product on the other, with numbered markers (1–4) that tie each sentence of the
copy to the part of the screen it describes.

- **nutriapp** ("Flagship"): "AI drafts the clinical record. The nutritionist
  decides." Replay: transcript lines appear, the AI fills an intake form with the source sentence
  under each answer, a dose is flagged "check", "Review & approve", a meal plan whose energy and
  macro bars grow, an agenda. Synthetic patient data only. *Facts:* `nutriapp-*` — **all draft
  until the business partner agrees** (PLANNING open decision). Without that agreement the panel
  does not ship.
- **QuizLive** ("Real-time"): "One host screen. Every phone in sync. The server keeps score."
  Replay: host screen (question, 14 s countdown, answers counter) and a player phone; answer tiles,
  then a leaderboard that reorders with the old and new points cross-fading; the phone shows
  "Correct! +850 — You're 1st of 18". *Facts:* `quizlive-*` (approved).
- Stack chips under each project come from `projects[].stack`.
- **Label the replays "Replay", never "Live demo"**: they are
  scripted animations, and the real demos come in v2 (ADR-0008). Same honesty rule as ADR-0006's
  replay.

### 4. Experience — "Two tracks, one engineer."

- **Two-lane timeline** (2011 → 2026, ticks every three years) in one white panel:
  - *Product engineering* (amber family): X1 2011–12, Volvo Group 2012–14, BME exchange 2014–15
    (dashed), Electrolux Group 2016–now (full label on desktop, "Electrolux Group" on phones).
  - *Software* — "Writing code since 2022" (blue family), continuous from 2022: CS50 (2022–23),
    Quiz (2023), **Tools** (the QR code generator, 2024, and the internal tool, 2025–26), nutriapp
    (2026). A thin gradient band runs under the segments. The lane says "since 2022" and shows
    dated projects; it must not suggest a continuous activity the facts do not record.
  - Phones: segment labels hidden except Electrolux; lane names above the tracks.
- **Cards** (2 columns ≥ 1040 px, 1 column below; radius 26 px), each with a **logo tile** (white,
  1 px border, radius 16 px, 64 px tall):
  1. Electrolux Group — Senior Product Development Engineer, 2016 — now (`career-electrolux`,
     `career-electrolux-scope`).
  2. Volvo Group — Product Development Analyst, 2012 — 2014, plus the X1 internship line
     (`career-volvo`, `career-x1-internship`).
  3. UFPR + BME logos — B.Sc. Mechanical Engineering, UFPR, 2017; exchange year at BME in English
     (`education-ufpr`, `education-bme-exchange`).
  4. **FGV — MBA in Project Management, 2026 — now. A focus card: navy background, amber org line,
     white logo tile**, a one-line description and five mono chips (Scope, Schedule & cost, Risk,
     Agile, AI in projects) (`education-mba-fgv` + approved `education-mba-fgv-focus`).
  5. Full width: nutriapp + QuizLive word marks — Full-stack developer, Independent · evenings,
     2022 — now: CS50 → QuizLive → the 2024 QR code generator → nutriapp (draft facts in
     `content/facts.yaml`). The internal tool (`career-electrolux-internal-tools`) was built at
     his engineering job, not independently, and its sentence says so.

### 5. Skills — "What I build with."

Four cards: Back end, Front end, AI, Languages, with chips. **Chips must come from the `skills-*`
facts.** Celery and Redis are in `skills-backend` (Antony, 2026-11-22). Languages: English,
Portuguese and Spanish (ADR-0010).

### 6. Contact

Navy rounded panel with the grid: "Hand me the spec. I’ll ship the software." / "Weekday evenings
and Saturday mornings in Brazil, up to 25 hours a week. Tell me what you are building." / Email
me, LinkedIn, Résumé PDF. The build shows the clock hours from `profile.availability` (D11).

### 7. Footer

"© 2026 Antony Wilms" · "Built with Django, published as a static site · Source on GitHub".

## Design tokens (new values for `assets/css/input.css`)

| Token (suggested) | Value | Use |
| --- | --- | --- |
| navy | `#0A1A33` | hero band, contact, MBA card |
| navy-2 | `#0F2547` | raised navy surfaces |
| grid | `rgba(141,182,255,.12)` | blueprint grid lines |
| paper | `#F6F7F9` | page background |
| ink | `#0B1324` | text |
| mute | `#566074` | secondary text |
| line | `#E1E5EC` | borders |
| blue | `#1749C9` | links, product accent, software lane |
| amber | `#FFB224` | brand accent on navy, engineering lane |
| amber-ink | `#7A4A00` | amber-family text on light |
| success | `#007A48` | "Correct!" and confirmations (contrast-checked) |
| sheet blue | `#9EC1FF` / `#6F92CF` | drawing strokes and dimension text |
| code bg | `#07142A` | code panel |

- Type: IBM Plex Sans (AW Sans) and IBM Plex Mono (AW Mono) — **already self-hosted**; the
  reference's `Inter` is only inside the product replays and maps to AW Sans.
- Radii: pills 999 px; sheet 28 px; project panels ~36 px; cards 26 px; logo tiles 16 px; hero
  band bottom 48 px. (Larger than ADR-0006 — Antony asked for bigger radii.)
- Body text 15–18 px; section headings large (the `.h2` scale in the reference).
- Breakpoints used: 1040 px (two columns → one) and 600 px (phone layout).
- Motion: the grid pan (40 s), the availability ping (2.4 s), the hero loop (15 s), the replays
  (14 s), button hover lift. All off under `prefers-reduced-motion`.
- **Measure contrast again** with the repo's `measure-contrast.mjs` method for every new pair
  (amber on navy, mute on paper, the sheet blues on navy, white on blue).

## Rules that the reference breaks (fix in the build)

The reference was made on a design canvas, so it ignores several project rules. The Django build
must not:

- **`style=""` attributes** (32 in the reference: timeline segment positions, logo heights): use
  classes or Tailwind arbitrary values; segment positions can be computed from dates in the view
  (fact data) and emitted as classes, or as CSS custom properties set from a stylesheet.
- **Literal colours** in CSS: everything through tokens in `assets/css/input.css`.
- **Hardcoded copy about Antony**: all of it from `content/facts.yaml` via `apps.core.facts`.
- **Third-party fonts**: the canvas used Google Fonts; the build uses the self-hosted AW fonts.
- **"Live demo" labels**: say "Replay" (see above).
- Inline `<script>`: none is needed; the reference has none.

## Logos (plan decision D17, extended)

`static/img/logos/` holds **provisional** files, good enough for local work, **not cleared for
publication**:

| File | Source | Before launch |
| --- | --- | --- |
| `electrolux-group.png` | Copied from a third-party public website; original source not recorded | Get the official file and check the Electrolux Group brand rules (D17). |
| `volvo.svg` | SVG Repo, copied from a third-party public website | Get the official Volvo Group file; check the brand rules. |
| `ufpr.png` | Public SVG collection on GitHub (`detain/svg-logos`) | Replace with the file from UFPR's brand manual. |
| `bme.png` | BME research-group template repo (`ftsrg/templates`, `bme-1782-logo`) | Likely official; confirm usage terms. |
| `fgv.png` | Cropped from a third-party repo's "FGV Conhecimento" SVG | Replace with the file from FGV's brand manual. |

They are in `static/img/logos/`, whose README is the registry the build reads (ADR-0010). Prefer
SVG where available and give each `alt` the organisation's name. ADR-0006 says "no icons":
logos of real employers and schools are identification, not decoration — ADR-0010
records this exception.

## Truth notes (for `fact-checker`)

- **"from spec to working application"** (stats strip): not "production", because QuizLive is
  not deployed (`quizlive-how-built`) and nutriapp's status is a draft; not "working product",
  which implies a product in use.
- **Internal work at Electrolux** (2025–26): Antony decided on 2026-11-22 to mention it
  generically only — that he built internal tools at his engineering job — with no tool name, data,
  file formats, images or figures (ADR-0010).
- **QR code generator (2024)** for a construction company: a small job; keep the wording modest.
- **MBA**: the dates are approved (May 2026 – October 2027), and so is the description line
  (`education-mba-fgv-focus`, from the curriculum).
- **"US afternoons"** is not used: 18:00–00:00 in Brasília is evening on the US East Coast
  (ADR-0010).

## Suggested build order (each a `PLANNING.md` item with its own plan)

1. ADR-0010 (from the draft), PLANNING update (V.7 now targets direction C), facts merged.
2. Tokens and base components: colours, radii, buttons/pills, chips, logo tile, card, navy band
   with grid, stats strip; contrast measured.
3. Hero + drawing sheet (CSS-only loop, reduced motion, size container).
4. Experience: timeline from fact dates + cards with logos.
5. Skills, contact, footer.
6. Selected work with the two replays (QuizLive first; nutriapp only after the partner agrees).
7. Responsive QA at 360/390/768/1040/1440, axe, Lighthouse, static build check (`build_static`),
   CSP `<meta>` with no inline styles.
