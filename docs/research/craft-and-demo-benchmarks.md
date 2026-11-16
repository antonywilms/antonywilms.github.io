# Craft and live-demo benchmarks — groups 3 and 4

Phase V.1 of `docs/visual-identity-plan.md` (section 4). Author: `portfolio-strategist`.
All pages accessed on **2026-11-16**. Groups 1, 2 and 5 are in
[`reference-matrix.md`](reference-matrix.md); the job-keyword analysis is in
[`job-keywords.md`](job-keywords.md). The consolidated findings are in section 11 of the plan.


**Method.** Every page was opened on 2026-11-16 with WebFetch (text extraction) and, for the 7 selected sites, also with `curl` (served HTML and linked stylesheets read for font, animation and media-query declarations). Nothing was rendered in a browser: no screenshots, no JavaScript executed. "O" marks an observation from the served page; "J" marks my judgement. `Page weight` and `mobile LCP` were added afterwards by the main session. Measured by the main session on 2026-11-16 with Lighthouse 13.6: mobile emulation, simulated slow 4G, headless Chrome, median of 3 runs, total transfer size. Indicative only.

## 1. Benchmark table (7 sites)

| # | URL | Who / group | First-screen message | Audience | Section order | Visual type | Signature interaction | Proof shown | Contact path / primary action | Pattern worth learning | Avoid for Antony | Page weight | Mobile LCP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | https://paco.me | Paco Coursey, design engineer — G3 craft | Name, then three plain sentences: what he does ("Crafting interfaces"), current employer, past employer | Design-engineering peers and employers (J) | Intro → three short columns (Building / Projects / Writing) → Now → Connect → one-line footer | Type-only single column (640 px content width in CSS), no images | One staggered fade-and-rise of the text blocks on load (0.6 s, 0.12 s stagger), only under `prefers-reduced-motion: no-preference` | Three open-source projects linked to GitHub; employers named as text links, no logos | "Connect" at the bottom: X link and `mailto:`; no button | Identity in three sentences, work as title + one-line rows | No availability, no primary action, contact last: it relies on a known name | 323 KB | 2.6 s |
| C2 | https://emilkowal.ski | Emil Kowalski, design engineer — G3 craft | Name and a two-word role, then a short "Today" status paragraph naming past employers; a course banner sits on top | Front-end and design engineers; course buyers (J) | Header (name, role) → Today → Projects (4) → Writing (7) → More | Single column (`max-w-[692px]`), text rows with a hover background, no images | On the home page only the banner slides in; craft is shown inside the articles, not the home page | Shipped libraries and a course; articles; past employers in one sentence | X and GitHub only; no email | Role in the first two words; restraint argued in writing (see note below) | Section labels are `<span>`, not headings; no email path | 2,096 KB | 1.1 s |
| C3 | https://www.joshwcomeau.com | Josh W. Comeau, educator — G3 craft | Navigation, then straight into a list of recent articles and tutorials | Front-end learners and course customers (J) | Nav → Articles (12, "Show more") → Categories → Popular content (10) → Newsletter → Footer (courses, about, contact, sound and dark-mode toggles, RSS, social) | Colourful, illustrative, content-list | Many small animations (54 `@keyframes` in the CSS), each with a reduced-motion counterpart (27 `prefers-reduced-motion` queries); sound toggle | The body of work: articles, popular list, three courses | Newsletter form; Contact page; Bluesky, GitHub, LinkedIn | If something moves, it ships with its reduced-motion version | Whimsy, sound and three type families are a teacher's brand, not a contractor's | 690 KB | 2.6 s |
| C4 | https://leerob.com | Lee Robinson, engineer and writer — G3 craft | Handle as title, a bio with a Default/Long switch: "I'm an engineer and writer", current and past employers | Developers, companies he advises (J) | Title → Bio → Notes (10 topic links) → Blogs (8 dated rows) → side illustration (hidden by default in CSS) | Reading column (600 px), serif body from system-installed fonts, one inline SVG painting | Bio length switch (`aria-pressed` buttons); painting animates only on hover (`animation … paused`) | Employers named in the bio; dated writing | X link in the title; `mailto:` inside the bio; no button | Nothing moves on load; body text costs zero font bytes (`local()` serif stack) | A quiet text page whose HTML document is very large (see Traps T8) | 505 KB | 1.7 s |
| C5 | https://yjs.dev | Yjs, CRDT library — G4 live demo | A status label ("You are live.") and a name field pre-filled "Anonymous" sit above the headline about building collaborative apps | Developers building collaborative software | Nav → hero (status label, name field, headline, six links) inside a shared-cursor area → three benefits → ecosystem and sponsors → Demos (editor with versions, live tracking, drawing canvas) → adopters → footer | Light, gradient hero, Inter only | The visitor is placed in the multi-user demo before reading the headline (wrapper class `cursorArea`; cursor behaviour itself `not observable via fetch`) | A "900k weekly downloads" link to npm; list of adopters as text links; sponsors | Docs link; no button | Label the demo by its state in three words, above the headline | Real visitors in a shared room; canvas empty without JS; no reduced-motion query in its CSS | 395 KB | 1.4 s |
| C6 | https://www.instantdb.com | Instant, real-time backend — G4 live panels | Headline on being the backend for AI-coded apps, then a demo video with controls and investor badges | Developers and founders | Hero + video → investors → "Built for AI" (code tabs) → testimonials (looping videos) → "Batteries included" (six mini-panels) → "A database in your frontend" (with/without pair, two phones, offline) → relational board → footer | Light marketing page; many small product panels built as real DOM (lists, buttons) | Paired panels: the same list on two named phones; a with/without pair captioned by consequence ("Updates right away" against the server-wait version); state chips ("Live", "Synced") | Investors, testimonials, GitHub star count | Nav "Dashboard" link; no hero button in the served HTML | Two named clients side by side make "real-time" legible without a click; panel content is in the served HTML | Demos far below the fold behind a video; several autoplaying loops at once; proof types Antony does not have | 18,725 KB | 6.2 s |
| C7 | https://htmx.org/examples/progress-bar/ | htmx example page — G4 demo with server log | Title and one sentence saying what the example shows, then code | Developers learning htmx | H1 → explanation with three code states (start, running, complete) and CSS → "Server Requests ↑ Show" panel (count, timeline, selected request) → "Demo" heading → footer | Plain documentation page | The demo runs against a fake in-browser server and logs every request and response in a collapsible timeline; states are words with ARIA (`role="status"`, `role="progressbar"`, `aria-valuenow`) | The working demo and the exact code above it | None; docs navigation | Show what the server sent next to what the user sees | Demo last on the page and empty without JS (`#demo-canvas` has no content in served HTML); loads a script from a third-party CDN | 703 KB | 5.1 s |

**Group 3 detail (O, from served CSS).**

| Site | Families and files | Weights in use | Moves on load | Theme | Phone |
| --- | --- | --- | --- | --- | --- |
| paco.me | 3 preloaded subset files: Inter (variable), Söhne 400, Newsreader 400 italic; mono is a system stack; `font-display: block` | Mostly 400 and 500, 600 twice | One staggered entrance, guarded | `prefers-color-scheme`, `theme-color` meta for both; no toggle in home markup | ≤ 768 px: grid becomes one column; the three lists become a horizontal scroller |
| emilkowal.ski | 4 declared families (variable sans, mono, serif regular + italic, inline serif italic 400/500); 6 files preloaded; fallbacks with `size-adjust` | 400, 500, 600 | Banner only | `.dark` class rules; no toggle in home markup | Same column, tighter spacing (`py-12`, `gap-5`) |
| joshwcomeau.com | 3 families, 8 `@font-face` files (Wotfard 400/400i/500/600, Cartograph CF 400/400i/700, Sriracha 400); `font-display: fallback`; metric fallback face | 400, 500, 600 | Home article cards carry `data-include-enter-animation="false"` | `data-color-mode` set from `prefers-color-scheme`; toggle in footer | 19 rules at `max-width: 48rem` |
| leerob.com | Body: system serif via `local()`; UI: system sans; one webfont (Caveat 500) | 400, 500, 700 | Nothing (animations `paused` until hover) | `prefers-color-scheme` + `.dark`; `theme-color` for both | Illustration `display: none` by default; the breakpoint that shows it was not found |

Emil Kowalski's article https://emilkowal.ski/ui/you-dont-need-animations (O): animate only with a purpose; the more often something is seen, the less it should animate; never animate keyboard-initiated actions; keep UI animation under about 300 ms. Its demos are labelled with a plain "Animation / No animation" switch.

**Opened but not selected (used as evidence below).** https://rauno.me (fifth G3 candidate: the home page is a horizontal canvas of 1200 × 720 frames with a minimap; distinctive, nothing transferable except the warnings in T1–T2), https://linear.app, https://liveblocks.io, https://www.partykit.io, https://www.convex.dev, https://supabase.com/realtime, https://kahoot.com, https://www.mentimeter.com, https://replicache.dev, https://jazz.tools, https://www.tldraw.com, https://htmx.org/examples/.

## 2. Patterns that work

1. **One reading column, text first, no hero image.** Content width 640 px (paco.me), 692 px (emilkowal.ski), 600 px (leerob.com).
2. **Identity in one to three plain sentences, role early.** Two-word role (emilkowal.ski), first-person sentence (leerob.com), three short sentences (paco.me). Employers appear as text, never as logos.
3. **Few type voices.** One sans at 400/500, a second voice only for emphasis (serif italic on paco.me and emilkowal.ski; Georgia italics on rauno.me), mono from the system or one file. linear.app and yjs.dev preload or declare a single variable Inter.
4. **Little or nothing moves on load, and it is guarded.** Nothing (leerob.com), a banner (emilkowal.ski), one 0.6 s entrance under `no-preference` (paco.me), 27 guards for 54 keyframes (joshwcomeau.com).
5. **Theme follows the system.** `theme-color` metas for both schemes on paco.me and leerob.com; joshwcomeau.com reads `prefers-color-scheme` at load. A toggle is the exception (joshwcomeau.com footer; jazz.tools offers Light / System / Dark as a radio group).
6. **Work as short rows: title plus one line.** Three projects (paco.me), four (emilkowal.ski), dated rows (leerob.com).
7. **Label a demo by its state, in two or three words.** yjs.dev's status label above the headline; "Live" and "Synced" chips on instantdb.com; "Running" then "Complete" with `role="status"` on the htmx example.
8. **Make real-time legible with two named clients side by side.** instantdb.com shows the same list on two phones named after people, and a with/without pair captioned by consequence. No click is needed to understand it.
9. **Show the server's side.** The htmx example keeps a "Server Requests" count and timeline beside the demo.
10. **Diagrams readable without interaction.** replicache.dev explains sync in five captioned figures; jazz.tools switches architecture diagrams with a radio group and gives each SVG a full-sentence `aria-label`; linear.app captions product visuals "Fig 0.1" to "Fig 0.3".
11. **State the product's status plainly.** partykit.io (shutdown dates), instantdb.com (sunset date) and replicache.dev (maintenance mode) say it at the top of the page.

## 3. Traps

- **T1 — Content hidden until script and animation run.** rauno.me serves its frames with `opacity:0`, `transform:scale(0)` and text at `translateY(100px)`; its viewport meta sets `user-scalable=no`; its CSS has no `prefers-reduced-motion` query.
- **T2 — Signature navigation.** rauno.me's panning canvas and minimap are a personal trademark and slow a 10-second scan (J).
- **T3 — The demo is not on the first screen.** instantdb.com and replicache.dev lead with a video (replicache.dev with a YouTube embed); the htmx demo is the last thing on the page; kahoot.com and mentimeter.com, the closest analogues to QuizLive, show no usable quiz or poll on their home pages as extracted (static images and animation files only). A running quiz in the first screen is therefore uncommon even among quiz products (J).
- **T4 — Demos that are empty without JavaScript.** htmx `#demo-canvas`, the yjs.dev canvas, the canvas before the headline on liveblocks.io (contents `not observable via fetch`), tldraw.com (only a title and one heading came through).
- **T5 — Third-party runtime for the demo.** The htmx example loads a script from jsdelivr and a GitHub buttons script; replicache.dev embeds YouTube; instantdb.com streams video from a third-party host. All are excluded by rule 5.9.
- **T6 — Proof Antony cannot use.** Logo rows, investor portraits, testimonial carousels and user counts on linear.app, liveblocks.io, convex.dev, instantdb.com, kahoot.com and mentimeter.com. The four dev-tool pages share one skeleton: headline → product visual → logos → feature grid → testimonials → call to action.
- **T7 — Minimalism carried by reputation.** paco.me, emilkowal.ski and leerob.com have no primary action, no availability and contact at the bottom (emilkowal.ski has no email). Their proof is employer names and widely used libraries.
- **T8 — A quiet page is not a light page.** leerob.com's home HTML document alone is 802,774 bytes uncompressed (162,165 bytes transferred to `curl`, 213 `<script>` tags); linear.app's is 1,267,773 bytes uncompressed (186,542 transferred). These are document sizes only, not page weight.
- **T9 — Several things moving at once.** instantdb.com autoplays and loops five testimonial videos plus a stream clip.
- **T10 — Labels that are not headings.** emilkowal.ski marks "Projects" and "Writing" with `<span>`.
- **T11 — Clichés to stay away from (J, with evidence).** The fixed-side-navigation layout (Colorlib, section 2); the dev-tool skeleton in T6; a ⌘K palette as ornament (it is paco.me's own library, and on jazz.tools it is functional docs search); parallax, custom cursors and heavy animation (Standout, section 2); grid lines, crosshairs and figure numbers as decoration (rauno.me's CSS ships `.gridLine` and `.cross`; linear.app uses "Fig" captions), which means technical-drawing styling alone is not distinctive.
- **T12 — Real visitors inside the demo.** yjs.dev puts each visitor in a shared room. For Antony this would add moderation and privacy work and can look empty; rule 5.3 (synthetic only) stands.

## 4. Changes proposed to sections 6, 7 and 8

**Section 6**
- **6.3 Main message — change the wording.** "You can try one now" is only true once the real demo exists (F4). The prototype and v1 panel is a scripted replay with synthetic players. Label it as that (for example a state chip plus "simulated game, synthetic players") and point the action to the case study until F4. Any new wording is a draft fact.
- **6.4 — add one proof row: honest status.** QuizLive is `in-development` (`projects.quizlive.status`) and its first version was never put into use (`quizlive-origin`). Pattern 11 shows that saying so at the top reads as confidence.
- **6.4 "We do not use" — keep.** T6 confirms these are the conventional proofs; the substitutes are the running panel, the code and the visible process.
- **6.5 objection 1 — keep, strengthen placement.** T7 shows the minimal form works only with known names, so the first screen needs a proof object, not text alone.
- **6.2 and 6.3 — two wording checks for the `fact-checker`.** "Teams in several countries" traces only to `career-volvo` (Sweden and Mexico); "tests and CI on every change" is a build artifact of this site, not a fact about Antony in `facts.yaml` (`skills-tooling` lists Git, GitHub and pytest).
- **6.1 and 6.6 — no change.** This research does not test the personas; the voice matches pattern 2.

**Section 7**
- **7.2 rows 1–2 — keep the order, change the label.** Replace "Try it" with a state label and the honest caption above.
- **7.2 row 3 — change.** With QuizLive alone in v1, use one feature row (problem line, trade-off line, stack, links), not a grid built for several cards. The CS50 projects (`education-cs50-final-projects`) stay in Background.
- **7.2 rows 0 and 6 — keep.** The benchmarks put contact last or omit it; Antony's primary metric is a contact click, so the action stays in the header and hero.
- **7.3 — add three things.** A status line at the top (pattern 11); a two-client view, host and player, in "What I built" (pattern 8); a "what the server sent" log beside the demo (pattern 9), which shows `quizlive-server-authority` directly: the correct answer appears in the log only at the reveal. The log lists pushed events, not polled requests (`quizlive-rebuild`).
- **7.3 Architecture — change.** A static, captioned, numbered figure first; interaction as an enhancement with a text alternative per state (pattern 10).
- **7.4 — keep the test.** Weak evidence favours A or B: the benchmarks put the role in the first words, and C reaches the stack last.

**Section 8**
- **(a) Directions.**
  - **A "Drawing sheet":** viable only as an annotation layer. T11 shows drawing-style decoration already exists on design-engineer sites, so the look alone will not read as Antony's story.
  - **B "Product console":** highest risk. T6 shows the skeleton is shared by all four dev-tool pages opened and its slots are built for proof Antony must not use.
  - **C "Editorial":** closest to three of the four craft benchmarks, but T7 shows it under-proves without known names.
  - **Recommendation for V.5:** prototype C as the base in all three and vary how far A's annotation and B's panel go, or keep A, B and C but drop B's dark-first full skin and ⌘K.
- **(b) Motif.**
  - **Honest:** numbered figure captions and callouts on the architecture diagram; labels on the demo panel that name real parts (server, player, timer); a footer title block whose fields are real build data (author, last deploy, commit, revision). The root is `career-x1-internship` (technical drawings in Pro/ENGINEER and Creo, 2011–2012) and `career-product-development-since-2011`.
  - **Costume:** dimension lines around headings or text, tolerance marks with invented numbers, blueprint-blue backgrounds, drafting typefaces, a title block on every section, or copy implying he produces drawings today (`career-electrolux-scope` describes lifecycle and standardisation work).
- **(c) Demo position.**
  - **1440 × 900:** two columns in one screen. Name, headline, availability and actions on the left; the panel on the right with its state label at the top, level with the headline.
  - **390 × 844:** name, headline, availability and the primary action first; then the panel in a compact state (label, question, timer, top three of the leaderboard) with at least its label, question and timer visible before scrolling.
  - **Evidence:** moderate for "same screen as the headline" (yjs.dev, linear.app); none for exact heights, which V.5 must measure.
- **(d) Type.**
  - **Contradiction to fix:** 8.3 asks for a display/text pairing plus a monospace and also "at most two families". That is three families.
  - **What the benchmarks do:** one sans, often variable, at 400/500 with occasional 600; a second voice in one file; a system mono (paco.me, leerob.com).
  - **Proposed rule:** two self-hosted families and at most four files, a variable file counting as one; weights 400, 500 and 600 only; the third voice is italics or a system stack. If direction A needs a self-hosted mono for annotations, the serif goes.
  - **Additions:** metric-matched fallbacks (`size-adjust`, as on emilkowal.ski and joshwcomeau.com) to protect CLS. Inter is the anonymous default (paco.me, linear.app, yjs.dev), so it will not differentiate on its own.
- **(e) Motion.**
  - **"Nothing moves on load except the demo" — keep.** It matches the strictest benchmark (leerob.com) and is stricter than paco.me.
  - **Add three rules:** content is never hidden pending script (T1); no animation on keyboard-initiated actions (Emil Kowalski's article); only one moving region per screen (T9).
  - **Duration:** "≤ 250 ms" is consistent with his "under 300 ms".
  - **Easing:** "spring-like" is not supported either way; the sites checked declare ease-out cubic-bezier tokens. Suggest "ease-out tokens" unless a prototype shows a need.
- **8.1 Wordmark — simplify.** The craft sites set the name in the text face (paco.me, emilkowal.ski, leerob.com). A drawn monogram is needed only for the favicon and social card.
- **8.4 Grid — add.** Text measure about 640–700 px; only the demo panel and diagrams go wider.

## 5. Decisions D1–D10

| # | What the research says | Recommendation | Evidence |
| --- | --- | --- | --- |
| D1 | Nothing | Research cannot answer | — |
| D2 | Role and stack come first on the benchmarks | Still test all three; expect A or B to do better at 10 seconds | Weak |
| D3 | No portrait on the first screen of paco.me, emilkowal.ski, leerob.com or rauno.me; joshwcomeau.com shows author images lower down | Keep: optional, in About, not the hero | Moderate |
| D4 | System setting is the norm (pattern 5) | Keep: follow the system | Strong |
| D5 | No toggle in the served home markup of paco.me, emilkowal.ski, leerob.com; a client-rendered toggle would not show in a fetch | No toggle in v1; if added later, three states in the footer | Moderate |
| D6 | No contact form on any of the four craft home pages; contact is `mailto:` or a social link. None has a booking link, so that half is untested here | Keep: email first, no form in v1 | Moderate for "no form"; none for the booking link |
| D7 | Nothing (partner decision) | Research cannot answer | — |
| D8 | Craft sites link code from each project row; section 2 sources call GitHub the deciding signal. QuizLive's repository is private today (`quizlive-what` evidence) | Make a public QuizLive repository a condition for the home panel's code link, not "if ready" | Moderate |
| D9 | No site lists spoken languages | Research cannot answer | — |
| D10 | Domain and on-page name match on all five personal sites | Keep: domain first, wordmark matches | Moderate |

## 6. The 7 URLs

```
https://paco.me
https://emilkowal.ski
https://www.joshwcomeau.com
https://leerob.com
https://yjs.dev
https://www.instantdb.com
https://htmx.org/examples/progress-bar/
```

## 7. Limits

- **Pages opened and read: 20.** Seventeen through WebFetch (the 7 above except yjs.dev, plus rauno.me, the Emil Kowalski article, liveblocks.io, partykit.io, convex.dev, tldraw.com, htmx.org/examples/, supabase.com/realtime, linear.app, kahoot.com, mentimeter.com) and three through `curl` only (yjs.dev, replicache.dev, jazz.tools). Stylesheets were read for paco.me, emilkowal.ski, joshwcomeau.com, leerob.com, rauno.me, yjs.dev and instantdb.com, plus the htmx demo script.
- **Nothing was rendered.** No browser, no screenshots, no JavaScript. Phone behaviour is inferred from media queries; cursor, canvas and video behaviour is `not observable via fetch`; "no toggle" and "no button" mean "not in the served HTML".
- **Not measured:** CLS and contrast for every site. The byte counts in T8 are HTML documents only.
- **Could not see properly:** tldraw.com (title and one heading only); liveblocks.io (the fetch tool received a link index written for automated clients, and a browser-style `curl` showed the real page but not what its canvas draws); supabase.com/realtime (text description only); kahoot.com and mentimeter.com (image and animation contents known only by alt text or file reference).
- **Downloaded but not read, so not used as evidence:** ably.com, electric-sql.com, stripe.com, vercel.com, excalidraw.com, tldraw.dev, zero.rocicorp.dev.
- **No inner pages opened** for joshwcomeau.com (interactive articles), paco.me/craft or rauno.me/craft, so the "signature interaction" cells for those sites describe the home page only.
- **Sample size:** seven sites plus twelve supporting pages give patterns, not statistics. Every "strong / moderate / weak" above is my judgement of that small sample.
