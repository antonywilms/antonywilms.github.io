# Plan — Visual identity and page design (phase F2)

> Requested by Antony on 2026-11-16: give the portfolio a visual identity and layout worthy of an
> experienced engineer, at the level of candidates applying to the best US tech companies, using the
> same process used for an earlier product's welcome page: research →
> strategy → page script → three visual directions as HTML prototypes → measurement and review →
> choice → build in Django.
>
> Responsible agent: `portfolio-strategist` (definition in `docs/agents/portfolio-strategist.md`,
> installed into `.claude/agents/` in phase V.0). Design and prototypes are produced in Claude Code
> with **Fable 5.2** selected (`/model`), while it is included in Antony's plan.
>
> This plan replaces the three F2 lines in `PLANNING.md`; the agents tick its phases there.

## 1. Goal

A site that, in **10 seconds**, tells a recruiter what Antony builds, his stack, his availability and
how to reach him; that in **2 minutes** lets an engineering manager see real engineering judgement
(a live demo, a case study with trade-offs, the code); and whose own craft — type, layout, motion,
speed, accessibility — reads as the work of a senior engineer, **without a single claim that
`content/facts.yaml` does not back**.

**Primary metric:** visitors who click a contact action (email, booking link, résumé download).
**Secondary:** visits to a case study, demo started, GitHub link clicked, source of the visit
(LinkedIn, marketplaces, direct). Measured with the cookie-less analytics of F3.

**A note on the target, said plainly.** The design can and should be at the bar of portfolios that
land interviews at top US companies. The realistic buyer of *part-time, evening, contract* work,
though, is a startup, an agency or a vetted marketplace (Lemon.io, Arc, Toptal, Scalable Path), not
a big-tech payroll. The page is written for that buyer and still holds up if a big-tech engineer
opens it.

## 2. First look at the market (2026-11-16)

| Source | What it says | For us |
| --- | --- | --- |
| [Standout — portfolio for senior engineers](https://standout.work/blog/portfolio-for-senior-software-engineers) | Order of checks: LinkedIn (7–11 s first scan) → GitHub (deciding signal) → personal site (tie-breaker, < 30 s). Outcome bullets (system, scale, before/after, your role). Avoid skill walls, logo grids, parallax, custom cursors, heavy animation; page under ~200 KB | The site is a tie-breaker unless it **proves** something. Our proof must be visible in the first screen and must link to code |
| [techinterview.org — when a site helps](https://www.techinterview.org/post/3233474627/personal-website-portfolio-engineers/) | Sites pay off for product/front-end engineers and **career switchers who need to frame a transition**; 3–6 projects with context, decisions, outcomes; email and LinkedIn, no generic passion statements | Antony is exactly the career-switcher case: the site's job is to frame "mechanical product development → software" as an asset |
| [Underdog.io — portfolio that proves you can ship](https://underdog.io/blog/software-engineer-portfolio) | Per project: problem, role, stack and why, **one explicit trade-off**, limitations, a production note; for AI-assisted code, an evidence block on how the work was split and what stayed under human control. Managers skim 2–3 finished projects, green CI, a live link | The case-study template (section 7.3) follows this, including an honest "How it was built" block |
| [Colorlib — 21 developer portfolios (2026)](https://colorlib.com/wp/developer-portfolios/) | Patterns: text-only hero, fixed side navigation (Brittany Chiang, "the most-copied portfolio"), career story on the home page (Arpit Bhayani), case-study pages with a measured result (Leland Jansen), intros where every name links to its repo (Anthony Fu) | Learn the patterns, copy none of the distinctive layouts — Brittany Chiang's layout in particular is a cliché recruiters recognise |

**Tension to resolve in the strategy:** the research warns against decoration (animation, theme
toggles, contact forms), while `PLANNING.md` plans a ⌘K palette, a theme toggle and a contact form.
Rule adopted here: **interaction must demonstrate engineering, not decorate**. The live QuizLive
demo and the interactive architecture diagram stay (they are evidence); the theme follows the system
setting and a toggle is optional (decision D5); contact is email + booking link first, a form only if
it adds something (D6).

## 3. How to proceed — phases

| Phase | Output | Who | Model | Code? |
| --- | --- | --- | --- | --- |
| **V.0** — Install the agent | `.claude/agents/portfolio-strategist.md` (copied from `docs/agents/`) | Claude Code | any | No |
| **V.1** — Research | Benchmark of 12–15 sites (section 4), patterns and traps, in section 11 of this plan | `research-analyst` + `portfolio-strategist` | Fable 5.2 | No |
| **V.2** — Strategy | Personas, positioning, message hierarchy, proofs, objections, voice (section 6) | `portfolio-strategist` + Antony | Fable 5.2 | No |
| **V.3** — Page script and copy | Page map, section-by-section copy from facts, 3 headlines to test (section 7) | `content-writer` + `fact-checker` | Fable 5.2 | No |
| **V.4** — Visual identity | Wordmark/monogram, palette with measured contrast, type pairing, grid, motion, signature motif (section 8) | `design-system-architect` | **Fable 5.2** | No |
| **V.5** — Three prototypes | Home + one case study per direction, static HTML/CSS, live demo panel with synthetic data (section 9) | `design-system-architect` + `frontend-interaction-engineer` | **Fable 5.2** | Prototype |
| **V.6** — Review and choice | Reviewer findings fixed; ADR-0006 with the chosen direction (section 10); the 10-second test with 3 real people moved to F3, on the final domain | Reviewers + Antony | any | No |
| **V.7** — Build in Django | Tokens, components and pages in the real app (section 12) | Builders | any | Yes |

**When:** V.0–V.3 start now (no code). V.4–V.5 need V.3's copy, so the prototypes show the real
text. V.7 is F3. The original F2 window (Nov 9–19) has slipped; decision D1 moved the v1 launch to Dec 14.

## 4. Research (V.1) — what to look at

1. **Engineers hired at top US companies with personal sites** — product, full-stack and backend
   engineers (not designers). What the first screen says, how they show depth, where they link.
2. **Career-switcher and "second-career" engineers** — how they frame earlier careers as an asset
   without overselling.
3. **Craft benchmarks** — sites known among engineers for type, motion and interaction detail
   (e.g. rauno.me, paco.me, emilkowal.ski, joshwcomeau.com, leerob.com). Learn the *restraint*, not the
   effects.
4. **Pages that let you use the product** — developer tools and SaaS whose page includes a working
   demo or an interactive diagram, to learn how they make a live demo legible in seconds.
5. **Marketplace profiles** (Lemon.io, Arc, Toptal public profiles) — what the realistic buyer sees
   next to the site.

For each site: first-screen message, audience, section order, visual type, signature interaction,
proof, contact path, page weight and mobile LCP. Output: table + patterns + traps in section 11,
with the access date. Screenshots, if any, stay out of git.

## 5. Rules of the site

1. **Only approved facts.** Every statement about Antony comes from `content/facts.yaml` through
   `apps.core.facts` (ADR-0002). Prototypes read the same file through the generator (section 9);
   no biography typed into a prototype.
2. **No number without evidence.** "15 years" is not in facts — "since 2011" is. Metrics about this
   site (coverage, Lighthouse, CI) come from build artifacts, never typed by hand.
3. **Synthetic data only** in every demo, panel and screenshot. No nutriapp patient data, no
   Electrolux material. Employer logos appear only on the career timeline, under D17.
4. **Authorship explicit.** QuizLive's first version was a prototype built with a partner; nutriapp
   has a business partner who handles everything outside the code (draft fact); nothing implies unassisted work (see the `fact-checker`). Exception decided by Antony on 2026-12-04, after the recruiter review: the site names no coding assistant, because the public repositories (this one and QuizLive's) say how the code is built; nutriapp's role reads "Sole developer" with no mention of it.
5. **Nothing from nutriapp is public** until the partner agrees (D7); until then it appears only in
   local previews, marked draft.
6. **Copy nothing distinctive** from any reference site (layout, illustration, wordmark, copy).
7. **Performance:** LCP < 2.0 s, CLS < 0.05, INP < 200 ms on a mid-range phone; HTML + CSS + JS of
   every page under 200 KB compressed, fonts included (the home page first), not counting
   project screenshots loaded lazily below the fold, each at most 150 KB (D18); Lighthouse ≥ 95 in all four categories.
8. **Accessibility:** WCAG 2.2 AA measured (not eyeballed) in light and dark; HTML order = visual
   order; full keyboard path; `prefers-reduced-motion` and `prefers-reduced-transparency` respected;
   every page works without JavaScript.
9. **No third party at runtime:** fonts, scripts and images self-hosted (the CSP is `'self'` only);
   font licences (OFL or equivalent) recorded in the ADR.
10. **Safari:** pages checked on a real iPhone and Mac before launch, on the final domain (moved
    from V.6 by Antony on 2026-11-18) — the nutriapp prototypes were never opened in Safari; do
    not repeat that gap.
11. **A generated site, no server (ADR-0008).** Every page is built ahead of time by
    `manage.py build_static` and served as files by GitHub Pages. Nothing is computed per request:
    what changes with the facts (the weekly hours, the UTC offset) is read from them at build time,
    and only Contact converts the clock hours to the reader's time zone, with a small script (D11). The CSP is a `<meta>` tag. The 200 KB budget of rule 7 holds for every page. In this plan and in the design system,
    "demo" still names the QuizLive panel in design discussion; site copy never calls it a demo.
    In v1 the QuizLive panel is the scripted simulation with invented data, never called a demo;
    the real QuizLive demo and the AI assistant come in v2, hosted elsewhere.

## 6. Strategy (V.2 — refined by the `portfolio-strategist` on 2026-11-16 from the research and decisions D1–D14)

Fact ids are in brackets. The four facts this section proposed (availability hours, CI pipeline,
pull-request workflow, AI-assisted workflow) were approved by Antony on 2026-11-16; the
availability text now lives in `profile.availability`.

### 6.1 Who reads the site

**Primary — Sam, the direct buyer** (D12): a founder, a small-agency lead or a startup CTO hiring one
contractor for a Django product. Often the same person who reviews the code. Reads on a laptop
between other tasks.

- **10 seconds:** what Antony builds, the stack, when he can work and for how many hours, and one
  labelled way to reach him.
- **2 minutes:** one thing that runs, one decision explained, a code link.
- **Fear:** paying someone who disappears, cannot finish the work or cannot explain it.

**Decision maker — Daniel, engineering manager** at a startup that already has a team. Opens the
site, then GitHub.

- **10 seconds:** is there proof, or only text?
- **2 minutes:** a case study with a trade-off and a limit, CI that passes, code he can read.
- **Fear:** AI-written code nobody understands; a contractor who cannot work with the team's
  pull-request habits.

**Secondary — Maya, technical recruiter** filling a part-time Python/Django contract.

- **10 seconds:** role, stack in the words job postings use, time zone with a UTC offset, weekly
  hours, contact.
- **Fear:** a profile she cannot place against "3+ years commercial".

Vetted marketplaces are a later channel. They become a target only after a first paid contract
exists as a fact (11.5).

### 6.2 Positioning

- **One sentence:** a Python/Django developer building real-time web apps [`profile.headline`], who
  brings mechanical product-development experience since 2011, including the product lifecycle and
  engineering changes coordinated across plants [`career-product-development-since-2011`,
  `career-electrolux-scope`]. Available for remote contract work, for the weekly hours the
  availability fact gives (D11: no clock hours on Home) [`profile.availability`].
- **Short:** real-time Django apps, built by someone who has spent his career in mechanical product
  development
  [`profile.headline`, `career-product-development-since-2011`].
- **Category and proof:** "Python/Django developer" is the category, in the words postings use;
  real-time is the proof, not the label (11.5: Channels, WebSockets and HTMX appear in 0 of 20
  postings).

### 6.3 Message hierarchy

- **Main, until F4:** "Python/Django developer building real-time web apps. Watch a simulated game
  below, then read how it works." [`profile.headline`, `quizlive-what`]. The panel is labelled
  "Simulated replay · synthetic players". From F4, when the real demo exists, the main message
  becomes "…you can try one now."
- **Support 1 — engineering judgement:** the server owns the game [`quizlive-server-authority`];
  polling was replaced by WebSockets [`quizlive-origin`, `quizlive-rebuild`]. Each decision comes
  with its trade-off and its limit.
- **Support 2 — how I work:** the product lifecycle and cross-plant change coordination with
  Manufacturing, Quality, Purchasing and Design [`career-electrolux-scope`]; teams in Sweden and
  Mexico [`career-volvo`]; a CI pipeline and a pull-request workflow on this site's code
  [`skills-ci-pipeline`, `skills-pr-workflow`].
- **Support 3 — working with me:** Monday to Friday, 18:00–00:00, and Saturdays, 07:00–12:00,
  Brasília time (UTC-3), up to 25 hours a week, remote contract work [`profile.availability`];
  contact by email and a booking link (D6).

**The availability line, true all year (revised on 2026-11-21, D11).** Home shows the offer, the
weekly capacity and the UTC offset — "Remote contract work · up to 25 h a week", then
"Curitiba, Brazil (UTC-3)" — and no clock hours: a fixed window read before a first call filters
out buyers whose hours could be negotiated, and clients come from Europe as well as the US, where
the evening window does not overlap office hours. Both numbers are read from
`profile.availability` when the page renders (ADR-0009), never typed. The clock hours, Saturday
included, are on Contact in Brasília time; a later enhancement adds them in the reader's own time
zone with a small script (the site is static, ADR-0008). The résumé prints the fact as written.
The phrases "overlapping US afternoons" and the ET/PT conversion are retired.

### 6.4 Proofs we really have (approved facts)

| Proof | Fact ids | How to show it |
| --- | --- | --- |
| A real-time quiz app over WebSockets, rebuilt from polling | `quizlive-what`, `quizlive-rebuild`, `quizlive-origin` | Scripted replay panel labelled as simulated (synthetic players) + case study with the before/after |
| Server-side authority: answers never reach the browser early | `quizlive-server-authority` | A static numbered figure first; a "what the server sent" log beside the replay |
| The honest status of QuizLive | `quizlive-origin`, the project's `status` | A status line at the top of the case study: in development; the first version (2023, a prototype built with a partner) was never put into use |
| Dated evidence line | `education-cs50x`, `education-cs50p`, `education-cs50w`, `quizlive-rebuild` | CS50x → CS50P → CS50W → QuizLive rebuilt 2026, each with the year from its fact and a link. Never years per skill |
| Stack in the order postings use | `skills-backend`, `skills-tooling`, `skills-frontend` | Python and Django first, then the rest of what the facts name, ordered as postings rank them (11.5); Channels and WebSockets after that |
| Product lifecycle and cross-plant change coordination | `career-electrolux`, `career-electrolux-scope` | One sentence in "How I work"; detail in About |
| International teams; a year of engineering in English | `career-volvo`, `education-bme-exchange`, `skills-language-english` | About + "Working with me" |
| Formal CS foundation with verifiable certificates | `education-cs50x`, `education-cs50p`, `education-cs50w`, `education-cs50-final-projects` | Education list with certificate links |
| This site's CI and pull-request workflow | `skills-ci-pipeline`, `skills-pr-workflow` | "How I work"; footer link "How this site is built" |

**Not usable yet:** nutriapp (`nutriapp-*`, draft) — nothing public until the partner agrees (D7).

**Become facts only when they ship:**

- The static build and its publication on GitHub Pages (F3, ADR-0008).
- A small documented JSON API with tests (F3).
- Coverage and Lighthouse numbers from build artifacts (F3, `measurement` evidence).
- Redis and Channels behind the real demo, and "try it now" (F4).
- A public QuizLive repository (D8).
- HTMX as a skill, and this site described as built with HTMX and Alpine.js: when the site ships
  its first interaction built with them (F3). QuizLive uses neither, so its stack no longer
  names them.
- A first paid contract (this is what opens the marketplaces).

**We do not use:** years of software experience or "senior software engineer"; "commercial",
"production" or "shipped" about any software; sole authorship; review by other people; usage
numbers; client logos, or employer logos outside the career timeline (D17); testimonials; skill bars or percentage ratings; day-job hours;
anything internal to Electrolux.

### 6.5 Objections

| # | Objection | Answer | Where |
| --- | --- | --- | --- |
| 1 | "He has never held a software job." | Not denied and not dressed up. The dated evidence line [`education-cs50x`, `education-cs50p`, `education-cs50w`, `quizlive-rebuild`]; a proof object in the first screen; code to read (D8); CI on this repository [`skills-ci-pipeline`]; a product-development career [`career-electrolux-scope`] | Hero panel, case study, About |
| 2 | "Part-time, evenings — will he be reachable?" | The weekly capacity and the UTC offset on Home, the clock hours on Contact [`profile.availability`]. Written, asynchronous updates are shown by the pull requests, not claimed | Hero availability line, Contact |
| 3 | "Was this written by AI? Can he explain it?" | One block that speaks to both camps: it names the AI-assisted workflow and the plans Antony approved, the decisions he recorded (ADRs) and the automated checks that run before every commit [`skills-ai-assisted-workflow`]. Case studies explain decisions in his words | Case study "How it was built" |
| 4 | "No React?" | A choice, not a gap: server-rendered Django (ADR-0001). The site is described as using HTMX and Alpine.js only after it ships an interaction built with them; Alpine.js is a listed skill [`skills-frontend`]. React is never listed as a skill | Case study, "How this site is built" |
| 5 | "Is his English good enough?" | The writing on the site; a year of engineering taught in English; teams in Sweden and Mexico [`education-bme-exchange`, `career-volvo`, `skills-language-english`] | Whole site, About |
| 6 | "Can I see code?" | Public repositories linked from each case study; the panel's code link appears only when the QuizLive repository is public (D8) | Case study, footer |
| 7 | "Will his day job get in the way?" | Not addressed on the site beyond the stated hours; answered in conversation | — |

### 6.6 Voice

- First person, plain US English, short sentences.
- Concrete verbs: built, rebuilt, replaced, decided, measured.
- Status words are exact: "in development", "simulated", "prototype". Never "shipped", "in
  production" or "live" until a fact says so.
- Banned: "passionate", "ninja", "rockstar", "cutting-edge", "solutions", superlatives, emoji.
- The mechanical background is stated as fact, in one place, one habit per sentence: never
  apologised for, never inflated, never turned into a second title.

## 7. Page map and script (V.3 — for the `content-writer`)

Written by the `content-writer` on 2026-11-16 from sections 5, 6, 11.6 and 14. The exact text of
every page, with a fact id after each sentence, is in [`docs/copy/`](copy/): `home.md`,
`work-quizlive.md`, `about.md`, `contact.md`, `resume.md`. The `fact-checker` reviews those files
before V.4 uses them. Rules that apply to every page:

- Only facts with `status: approved` render. Nothing about nutriapp appears anywhere until its facts
  are approved and the partner agrees (D7).
- Every number comes from the server: years and dates from `content/facts.yaml`, the weekly hours and
  the UTC offset parsed from `profile.availability` for the build date, build data from build artifacts. No counters, no number typed in
  a template. The replay's points and timer are synthetic and live in the replay script only.
- Contact is a labelled text action ("Email me") plus a booking link; no form (D6), no phone number,
  no icon-only links. The address and the booking link are the placeholders `{contact_email}` and
  `{booking_url}` until Antony sets them.
- "Global & Regional Domain Manager" appears on About and the résumé only (approved by Antony on
  2026-11-16), never in the headline or the first screen.
- No theme toggle (D5) and no ⌘K (D13) in v1. Spanish and German appear on the résumé only (D9). A
  small portrait sits beside the name in the Home hero and a larger one on About (D3). No
  technology or language icons anywhere: the stack is a plain text list (D15).

### 7.1 Pages

> **Superseded (2026-11-22):** this page map (About and Contact are absorbed into Home). [ADR-0010](adr/0010-visual-direction-c.md) and
> [`docs/design/direction-c/`](design/direction-c/) replace it for V.7. Kept as history.

| Page | Purpose | Copy | Ships in |
| --- | --- | --- | --- |
| `/` Home | The 10-second answer (role, stack, hours, contact) and the 2-minute path (replay → case study → code) | `home.md` | v1 |
| `/work/quizlive` | Flagship case study: status, replay with two clients and a server log, numbered architecture figure, decisions, limits, how it was built | `work-quizlive.md` | v1 |
| `/about` | Career story, software timeline with certificates, how this site is built, education, languages; the 640 px portrait (D3) | `about.md` | v1 |
| `/contact` | Email, booking link, availability in the reader's time zone (D11), what to send in a first email | `contact.md` | v1 |
| `/resume` | HTML résumé and a PDF from the same facts; the hours in Brasília time with the UTC offset (D11) | `resume.md` | v1 |
| `/work/nutriapp` | Case study, after the nutriapp facts are approved and the partner agrees (D7) | — | v2 |
| `/engineering` | How this site is built, with numbers from build artifacts (coverage, Lighthouse, CI) | — | v2 |
| Real QuizLive demo | Replaces the scripted replay; only then "Try it" and "you can try one now" | — | v2 (F4) |

Until `/engineering` exists, "How this site is built" links to a section of `/about`.

### 7.2 Home — section order

> **Superseded (2026-11-22):** this section order. [ADR-0010](adr/0010-visual-direction-c.md) and
> [`docs/design/direction-c/`](design/direction-c/) replace it for V.7. Kept as history.

| # | Section | Content (source) |
| --- | --- | --- |
| 0 | Header | Name as wordmark (`profile.name`) · Work · About · Résumé · Contact. Text links only; no toggle, no ⌘K |
| 1 | Hero | Line 1: a small portrait (192 px WebP), the name and the headline (`profile.headline`; B and C only in the prototype toolbar), then the one-line bridge to the replay. Line 2: "Remote contract work" and "up to 25 h a week", read from `profile.availability` (no clock hours, D11); **"Email me"** (primary, text label) and "Book a call"; GitHub and LinkedIn as text links; then the location with the UTC offset and the English level (`profile.location`, `profile.availability`, `skills-language-english`). The portrait has empty alt text, because the name is beside it |
| 2 | Proof panel | The QuizLive replay: question, timer, answers arriving, leaderboard. The host pane is drawn as a laptop and the player pane as a phone, labelled "Host · laptop" and "Player · Kofi's phone" (Kofi answers one right and two wrong, so the phone shows both outcomes). State label **"Simulated replay · synthetic players"** first in the panel header (level with the headline in the V.5 directions); caption on how the server keeps the answer (`quizlive-server-authority`); action "Read how it works" → `/work/quizlive`. The correct answer has a green fill and a ✓; the player's choice has its own border. Pause control; final state rendered on the server without script; no "Try it" until F4 |
| 3 | Work | **Feature rows**, not a card grid. First, QuizLive: name, status "In development", one line on what it is (`quizlive-what`), one line on the decision with the authorship of the 2023 prototype (`quizlive-origin`, `quizlive-rebuild`), the stack from `projects.quizlive.stack`, "Read the case study". Second, shorter: "CS50 final projects", status "Coursework", one line from `education-cs50-final-projects`, "Read about the courses" → `/work/cs50` |
| 4 | How I work | **One habit per sentence**, each from one approved fact, in this one place. The process first: the AI-assisted workflow (`skills-ai-assisted-workflow`), pull requests (`skills-pr-workflow`), CI (`skills-ci-pipeline`); then the career: product lifecycle and cross-plant changes (`career-electrolux-scope`), teams in Sweden and Mexico (`career-volvo`). Link "How this site is built" |
| 5 | Background | Two dated lines: mechanical product development since 2011 (X1 → Volvo → Electrolux, years from facts), then the software line CS50x → CS50P → CS50W → QuizLive rebuilt, each year from its fact, each course with its certificate link. Never years per skill |
| 6 | Work with me | One line on the availability for Python and Django work (the hours appear once, in the hero), **"Email me"** again, "Book a call", "Download my résumé (PDF)", one line on what to send |
| 7 | Footer | Name and year; "How this site is built"; "Source code" (only when the repository is public, D8); last deploy date from the build artifact |

### 7.3 Case-study template

| # | Block | Content |
| --- | --- | --- |
| 0 | Status line | First thing under the title: the project's `status` in words ("In development") and its history in one sentence (for QuizLive: the 2023 prototype, built with a partner, was never put into use) |
| 1 | The problem | Who it is for and what must happen, from the project's "what" fact |
| 2 | My role | Only from an approved role fact. QuizLive has a fact for the 2023 prototype (`quizlive-origin`) but none for the 2026 rebuild: the block shows the 2023 role only until a `quizlive-role` fact is approved |
| 3 | The replay | Two clients side by side, **host and player**, drawn as a laptop and a phone and labelled "Host · laptop" and "Player · Kofi's phone"; the state label "Simulated replay · synthetic players"; beside them a **"What the server sent"** log in plain words, which shows the correct answer arriving only at the reveal (`quizlive-server-authority`). No caption under the replay: "Limits and status" says once what the replay is and is not. Pause control; final state without script |
| 4 | Architecture | **A static, captioned, numbered figure first** (Figure 1), with alt text. The interactive version is an enhancement: one text alternative per state, readable without script |
| 5 | Decisions and trade-offs | One block per decision: what was decided (fact), why it matters, the trade-off. A trade-off renders only from an approved fact; ADR links when the ADRs are public |
| 6 | Limits and status | Exact status words; what the replay is and is not; no usage numbers |
| 7 | How it was built | Stack from `projects.<slug>.stack`; tools, AI assistance and tests only from an approved fact about this project (for QuizLive, `quizlive-role` and `quizlive-how-built`); a link to "How this site is built" for this site's own workflow |
| 8 | What's next | Only from an approved fact; for QuizLive, `quizlive-next` |
| 9 | Links | "Email me"; code (only when the repository is public, D8); back to Work |

### 7.4 Headlines to test (from approved facts only)

| Variant | Text | Facts | Identical to `profile.headline`? |
| --- | --- | --- | --- |
| **A** | Renders `profile.headline` verbatim: "Python/Django developer building real-time web apps, with a background in mechanical product development since 2011." | `profile.headline` | Yes — renders today |
| **B** | "I build real-time web apps with Python and Django. I have worked in mechanical product development since 2011." | `profile.headline`, `career-product-development-since-2011` | No — approved by Antony on 2026-11-16 as a prototype variant |
| **C** | "Python/Django developer. I build real-time web apps with Django Channels and WebSockets." | `profile.headline`, `skills-backend`, `quizlive-what` | No — approved by Antony on 2026-11-16 as a prototype variant |

A leads with the role and keeps the background in the same line. B says the same in first person, in
two short sentences, and drops "background", which some readers take as "former". C leads with the
role and names the proof stack; the mechanical background moves to "How I work" and Background. The
old B ("an engineer's discipline since 2011") and the old C ("From mechanical product development to
software", which implies Antony left mechanical work) are retired. B and C are prototype variants
only; the winner after the 10-second tests (D2) replaces `profile.headline` once Antony approves it.

## 8. Visual identity brief (V.4)

> **Superseded (2026-11-22):** this brief's composition, colour, radii, motion and motif rules; the fonts stay. [ADR-0010](adr/0010-visual-direction-c.md) and
> [`docs/design/direction-c/`](design/direction-c/) replace it for V.7. Kept as history.

Decided in V.4 (2026-11-16) and applied from the 11.6 table "Section 8 — visual brief (V.4)". The
tokens, files, contrast table, sources and hashes are in
[`docs/design-system.md`](design-system.md); the specimen is
[`docs/design-system/specimen.html`](design-system/specimen.html).

**Position.** Precise engineering work with a real origin. Character comes from type, proportion,
rules and alignment, never from shadows, gradients, glass or animation.

**What the identity delivers**

1. **Wordmark:** the name set in the text face (AW Sans 600, −0.01em at header size, −0.02em at
   display sizes), no drawn logo. An "AW" **monogram** drawn by geometry in SVG serves only the
   favicon and, later, the social card; it never sits beside the wordmark in the header.
2. **Palette** in light and dark, as tokens (`--color-*`) that follow the system setting (D4, D5).
   Light is ink on paper; dark is blueprint ink, re-tuned rather than inverted. **One accent, the
   redline vermilion**: on a mechanical drawing, engineering changes are marked in red, so the
   accent marks only what to act on and what changed. Every text pair is at least 4.5:1 and every
   UI, graphic and focus pair at least 3:1, computed in both themes (lowest: 3.34:1 for a UI edge,
   4.93:1 for text).
3. **Type: two self-hosted families, at most four files** (a variable file counts as one),
   weights 400, 500 and 600; the third voice is the italic. **IBM Plex Sans** (variable, 400–600,
   roman and italic) for every word you read and **IBM Plex Mono** (400, 500) for annotations only,
   subset and renamed "AW Sans" and "AW Mono" because of the OFL Reserved Font Name. Chosen for one
   skeleton across both voices, tabular figures by default and full coverage of the copy; Inter
   was ruled out because QuizLive uses it. WOFF2 only, `font-display: swap`, metric-matched
   fallbacks so the swap causes no layout shift. Four files, 81 KB together; licences next to
   the files and recorded in ADR-0006 at V.6.
4. **Grid and measure:** reading column of 42 rem (about 670 px, about 70 characters); only the
   demo panel and diagrams go wider, up to the 76 rem page. Tailwind's 4 px spacing rhythm, a
   44 px touch target, radii of 2–4 px, rules instead of shadows (no shadow tokens exist).
5. **Motion:** nothing moves on load except the demo; content is never hidden pending script; no
   animation on keyboard-initiated actions; one moving region per screen. UI feedback takes
   100–250 ms with ease-out tokens (no spring); everything stops under `prefers-reduced-motion`,
   and nothing is translucent under `prefers-reduced-transparency`.
6. **The motif annotates software content only.** Honest: a numbered figure with balloons, a parts
   list and a caption on the architecture diagram; mono labels naming real parts of the demo
   ("Host screen", "Server log"); the "What the server sent" log; a footer title block filled
   only with data the server renders (year, last deploy date, links); the dashed state label for
   the simulated replay. Dashed lines mean one thing: not real yet (simulated or not approved).
   Costume, forbidden: dimension lines around headings, tolerance marks with
   invented numbers, blueprint grid backgrounds, crosshairs, drafting or stencil typefaces, fake
   part numbers. Rules per component are in `docs/design-system.md`, section 10.
7. **Social card** (1200 × 630) and **PNG/ICO favicon fallbacks:** made at the end of V.6 in the
   combined direction, by `docs/design-system/raster-assets.mjs` from the tokens and the approved
   `profile` facts (`docs/design-system.md`, section 8.1). V.7 adds the tags that use them.

**Demo position.** At 1440 px in V.5: two columns in one screen — name, headline, availability
and actions on the left, the panel on the right with its state label level with the headline.
In the combined direction (round 2, D16) the hero takes two short rows and the panel spans the
page below them, with the laptop, the phone and the log side by side, all within the first
900 px. At 390 px: name, headline, availability and the primary action, then the panel in a
compact state with its label, question and timer visible before scrolling. V.5 and round 2
measure the exact heights.

**Budget (rule 7).** The home page stays under 200 KB compressed, fonts included. Today, with
production settings (drafts hidden), the home page downloads one font file (the roman) and the
CSS, about 31 KB, which
leaves about 169 KB for HTML and JavaScript; the two mono files (about 25 KB) join when V.7 adds
the demo labels. The budget is far below every site measured in 11.2; once the home page is built
and measured against it, that result can become a proof (a `measurement` fact).

**Three directions to prototype** (same content, same order, same demo, same base). Each varies
only composition, type emphasis within the scale, framing and density on top of the fixed base
(tokens, families, scale, measure, motion, motif rules); the full list of what is fixed is in
`docs/design-system.md`, section 12.

| Direction | Varies on top of the base | Signals | Risk |
| --- | --- | --- | --- |
| **A — Drawing sheet** | Viable only as an annotation layer: the full motif set (balloons on the figure, labels around the demo panes, the log beside the replay, the title block as the footer), hairline rules between sections, mono section labels, left-aligned reading column | Rigour, an engineer's mind, a memorable and honest story | Becoming a costume if the motif spreads beyond software content |
| **B — Product console** (reduced, D13) | The demo as the hero object: panels on `surface`, `inset` panes, the log in a side column at 1440 px, headings at 500, denser spacing. No dark-first skin (the theme follows the system) and no ⌘K | "Ships production software" | Highest: its skeleton is the shared dev-tool page, built for proofs Antony cannot use, and it needs the most JavaScript |
| **C — Editorial** | Type-led: the largest display step for the `<h1>`, few rules, more whitespace, the numbered figure as the only motif, italic margin notes beside the reading column on wide screens | Clear thinking and writing, care through restraint | Closest to the benchmarks but under-proves without a known name, so the demo must stay in the first screen |

## 9. Prototype setup (V.5)

Built on 2026-11-17 in [`docs/prototypes/visual-identity/`](prototypes/visual-identity/) (not
served by Django). Its `README.md` says how to view, rebuild and change text, and holds the
measurements and the comparison of the three directions.

- **Generator in Python, through the site's own loader.** `build.py` (run as `uv run python
  docs/prototypes/visual-identity/build.py [--drafts] [--check] [--date YYYY-MM-DD]`) reads
  `content/facts.yaml` with `apps.core.facts.load_factbook`, so a sentence renders only under the
  rule the site obeys: every fact it cites is approved, or `--drafts` is on and it carries a draft
  badge. Drafts builds go to `drafts/`, which is git-ignored. `build.py` is covered by ruff, mypy
  strict and bandit through `scripts/check.py`, and its guarantees by
  `apps/core/tests/test_prototype_build.py` (pytest); it stays outside the measured coverage
  source (`apps`, `config`). `build.py --check` runs in `scripts/check.py` and in CI after the
  CSS build, and fails if a committed page or asset differs from what the sources produce.
- **One copy file.** `copy.yaml` holds every sentence the pages render, each with the fact ids it
  relies on (`ui` for interface text) or a `verbatim` fact id. The build fails on an unknown fact
  id, on a sentence not found word for word (whitespace normalised) in `docs/copy/home.md` or
  `docs/copy/work-quizlive.md` (headlines B and C: in section 7.4 of this plan; no other source is
  accepted), on a whole number of two or more digits that is not a whole number of a cited fact, on availability hours that differ from
  `profile.availability`, and on replay data (names, questions, points, log lines) not in
  `home.md`. Interface labels that are not in the page scripts (table headers, state words, the
  toolbar) sit in a separate `interface` list for the `fact-checker`; they may hold no digit.
  Templates and parts are linted: they contain no words of their own, in text or in attributes.
- **Placeholders.** The weekly hours and the UTC offset come from a strict parse of
  `profile.availability` for the build date (`apps/core/availability.py`). Nothing links to `#`. `{deploy_date}` shows as its name in a
  dashed box. Every destination the plan has not decided ("Email me" `{contact_email}`, "Book a
  call" `{booking_url}`, "Download my résumé (PDF)", GitHub, About, Résumé, "More about me",
  "How this site is built") is drawn like the control it will be, with a dashed edge or
  underline, announced to screen readers as an unavailable link followed by "not set", and kept
  out of the tab order. LinkedIn links to the profile URL that the approved career facts cite as
  evidence. The build refuses a link to `#`.
- **Files.** `parts/*.html` (Django template partials, section skeletons without text),
  `base.css` (shared layout, replay, figure, accessibility, motion), `<direction>/template-*.html`
  + `style.css`, generated `<direction>/index.html` and `work-quizlive.html` (committed, marked
  "do not edit", open from disk), `assets/site.css` (a build copy of `static/dist/site.css` with
  font URLs pointing at `static/fonts/`), `assets/replay-data.js` (the replay states),
  `demo.js` (the scripted replay, no text of its own), `toolbar.js`/`toolbar.css` (prototype
  controls: direction, headline A/B/C, theme, draft labels; excluded from every measurement).
- **Measurement.** `measure-contrast.mjs` + `contrast-pairs.json` (token pairs per direction, both
  themes, exits non-zero under AA); `measure.mjs` (system Chrome through playwright-core installed
  outside the project) for weight, LCP and CLS, computed contrast, keyboard path, overflow,
  reduced motion, no-JS and fold heights. Screenshots in `screenshots/`: each direction × page ×
  390 × 844 and 1440 × 900 × light and dark, first screen and full page.
- **Round 2 (V.6, 2026-11-18).** After the V.5 review, Antony chose one combined direction (D16)
  in `combined/`: B's hero, lighter, with the portrait, name and headline on the first line and
  the offer, hours, contact actions, location and English level on the second; B's panel with the host
  drawn as a laptop and the player as a phone, a green fill for the correct answer (its own
  token, measured in both themes) and a separate border and the words "Your answer" for the
  player's choice, which follows Kofi so that both outcomes show; A's sections
  below, with more space between lines, and the CS50 row in Work. No icons (D15). A, B and C stay
  in the folder as the round-1 record and are not reworked. The same measurements and
  screenshots apply, and the timer must be above the fold at 390 × 844.

## 10. Review and choice (V.6)

1. **Reviewers in parallel** (`/review` on the prototype folder): `portfolio-strategist` (message,
   hierarchy, rules), `recruiter-persona` (10 s / 30 s / 2 min passes per direction),
   `accessibility-reviewer`, `performance-reviewer`, `responsive-visual-qa`, `ui-consistency-reviewer`,
   `fact-checker`. Blocking findings fixed before Antony chooses.
2. **Three real people** (one developer, one recruiter or hiring manager if possible, one non-native
   English speaker): 10-second test — "what does he do, what stack, how do you contact him?"
   Moved by Antony on 2026-11-18 to F3, on the built site at its final domain.
3. **Safari** on a real iPhone and Mac, moved with the tests above.
4. **Decision:** Antony picks a direction (or a combination the strategist recommends) and records it
   in **ADR-0006 — Visual identity**, with the tokens, fonts and licences.

## 11. Research annex (V.1 output)

All pages accessed on **2026-11-16**. This section is the consolidated view; the full rows, with
every field of section 4, are in:

- [`docs/research/reference-matrix.md`](research/reference-matrix.md) — groups 1, 2 and 5 (rows R1–R9, `research-analyst`);
- [`docs/research/craft-and-demo-benchmarks.md`](research/craft-and-demo-benchmarks.md) — groups 3 and 4 (rows C1–C7, `portfolio-strategist`);
- [`docs/research/job-keywords.md`](research/job-keywords.md) — 20 job postings (rows J1–J20), keyword ranking and gap table;
- [`docs/research/recommendations.md`](research/recommendations.md) — the analyst's ten recommendations.

### 11.1 Method and limits

- **Sample:** 16 benchmark sites (R1–R9, C1–C7), 17 more pages opened as supporting evidence, and
  20 job postings. These are patterns from a small sample, not statistics.
- **How pages were read:** as served text, HTML and CSS. The agents did not render anything in a
  browser, so "first screen" means the first content in document order, and colour, layout and
  behaviour on a phone are known only from what the CSS declares.
- **Page weight and mobile LCP:** measured by the main session with Lighthouse 13.6 (mobile
  emulation, simulated slow 4G, headless Chrome, median of 3 runs, one home connection in Curitiba).
  Weight is the total transfer size of the page. The numbers are indicative, good for comparing
  orders of magnitude, not a lab benchmark. Pages that refused the headless browser are
  `not measured`.
- **Observation and opinion** are separated in the detail files. In this section, sections 11.2 and
  11.5 are observations; 11.3, 11.4, 11.6 and 11.7 are conclusions drawn from them.

### 11.2 Benchmark table

| ID | Site | Group | First-screen message | Signature interaction | Proof shown | Contact path | Page weight | Mobile LCP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | [brandur.org](https://brandur.org/) | 1 — backend engineer (Snowflake, Stripe, Heroku on About) | A note that this is where he publishes; no role on the home page | None | Employers and tenure in prose; dated writing; source of the site's generator | None on the pages opened (newsletter only) | 511 KB | 3.2 s |
| R2 | [roguelynn.com](https://www.roguelynn.com/) | 1 — staff engineer (Spotify on About); also a career switcher | Photo, name, one line (blogs, speaks, teaches), icon row | None | Role on About; 14 dated talks; one open-source library | Email icon under the tagline, no text label | 1,740 KB | 10.4 s |
| R3 | [arpitbhayani.me](https://arpitbhayani.me/) | 1 — principal engineer (ex-Google, ex-Amazon on the home page) | Greeting, tagline, photo, three-sentence bio: role now, focus, where before | None | Employers in text; projects with star counts; follower counts | No email on the home page; contact link in the footer | 816 KB | 2.1 s |
| R4 | [swyx.io/about](https://www.swyx.io/about) | 2 — came from finance | Introduction and a "what brings you here" menu | ⌘K search, copy buttons, theme toggle | Employers, talks, essays, an open-source handbook | No general contact address | 414 KB | 2.2 s |
| R5 | A full-stack engineer's single-page portfolio (URL withheld — see the detail file) | 2 — came from mechanical engineering and consulting | Name, navigation, photo; the title sits under About | "Details" buttons on project cards; contact form | Six projects with code links, two live demos; no case study | Contact section at the end: email, form | 5,618 KB | 26.0 s |
| R6 | A mechanical engineer's freelance site (URL withheld — see the detail file) | 2 — mechanical engineer now building AI tools | A question pairing CAD and AI, a two-title headline, two résumé downloads | Animated stat counters that read "0+" before script runs | Repositories and demos; employer logos; counters | "Work with me" in the header (1 click) | 299 KB | 3.2 s |
| R7 | Toptal public résumé pages | 5 — marketplace profile | Photo, availability status, name, "verified" badge, title, city, expertise chips | None | Platform badge; named clients; **years per skill** | Marketplace funnel only; no hours, rate or time zone | not measured | not measured |
| R8 | Lemon.io shared profile | 5 — marketplace profile | Photo, first name, country, **UTC offset**, role and seniority, platform statistics | None | Verification date; hours on the platform; **years per technology** | Marketplace funnel only; no hours per week, no rate | not measured | not measured |
| R9 | Arc profile and Django hire page | 5 — marketplace profile | Photo, name, headline, named time zone plus **UTC offset**, "Hire now" | None | **Years per skill**; employers; one live project URL | Marketplace funnel only; no rate | not measured | not measured |
| C1 | [paco.me](https://paco.me) | 3 — craft | Name, then three plain sentences: what he does, where, where before | One staggered fade on load (0.6 s), off under reduced motion | Three open-source projects; employers as text links | `mailto:` at the bottom; no button | 323 KB | 2.6 s |
| C2 | [emilkowal.ski](https://emilkowal.ski) | 3 — craft | Name and a two-word role, a short "Today" paragraph | Only a banner moves on the home page; craft is inside the articles | Shipped libraries, a course, articles | Social links only; no email | 2,096 KB | 1.1 s |
| C3 | [joshwcomeau.com](https://www.joshwcomeau.com) | 3 — craft | Navigation, then a list of recent articles | Many small animations, each with a reduced-motion version; sound toggle | The body of work: articles and courses | Newsletter form; Contact page | 690 KB | 2.6 s |
| C4 | [leerob.com](https://leerob.com) | 3 — craft | Handle, a bio with a short/long switch, employers in the text | Bio length switch; nothing moves on load | Employers in the bio; dated writing | `mailto:` inside the bio; no button | 505 KB | 1.7 s |
| C5 | [yjs.dev](https://yjs.dev) | 4 — live demo | A status label ("You are live.") and a name field **above** the headline | The visitor is inside the multi-user demo before reading the headline | Download count linked to npm; adopters as text | Docs link | 395 KB | 1.4 s |
| C6 | [instantdb.com](https://www.instantdb.com) | 4 — live panels | Headline, then a demo video and investor badges | The same list on two named phones; a with/without pair; "Live" and "Synced" chips | Investors, testimonials, star count | Dashboard link | 18,725 KB | 6.2 s |
| C7 | [htmx.org progress-bar example](https://htmx.org/examples/progress-bar/) | 4 — demo with a server log | Title, one sentence, then code | The demo logs every request and response in a timeline beside it | The working demo and its exact code | None (documentation) | 703 KB | 5.1 s |

### 11.3 Patterns that work

1. **Text first, one reading column, no hero image.** Content width 600–692 px on C1, C2 and C4;
   R1–R3 are text-led with no signature interaction. Restraint is the norm among hired engineers.
2. **Role in the first words, in plain language.** A two-word role (C2), a first-person sentence
   (C4), three short sentences (C1, R3). Employers appear as text; logos only on the career timeline (D17).
3. **Depth is shown with dated lists, not adjectives** (R1, R2, R3) and work as short rows: a title
   plus one line (C1, C2, C4).
4. **Career switchers name what carried over, in one concrete sentence, and do not apologise**
   (R4, R5, R6; R2 does it in one neutral sentence).
5. **Few type voices.** One sans at 400/500, a second voice only for emphasis, mono from the system
   or one file (C1, C2, C4).
6. **Little or nothing moves on load, and what moves is guarded by `prefers-reduced-motion`**
   (C4: nothing; C2: a banner; C1: one 0.6 s entrance; C3: a guard for every animation).
7. **The theme follows the system;** a toggle is the exception (C1, C4; C3 keeps one in the footer).
8. **A demo is labelled by its state, in two or three words** (C5's status label, C6's "Live" and
   "Synced" chips, C7's "Running" and "Complete" with `role="status"`).
9. **Real-time is made legible by two named clients side by side,** with no click needed (C6).
10. **The server's side is shown next to the demo** (C7's request timeline).
11. **Diagrams read without interaction:** captioned, numbered figures first, interaction as an
    extra (supporting pages replicache.dev, jazz.tools, linear.app).
12. **The site explains its own construction as proof** (R1 "Technology", R2 "About This Site"),
    and products state their status plainly at the top (supporting pages partykit.io, replicache.dev).
13. **Marketplace profiles share one order:** identity line with country and UTC offset →
    verification → a bio of 3–4 sentences → skills with years → experience ending in a stack line
    (R7, R8, R9).

### 11.4 Traps

1. **No contact route, or a hidden one** (R1, R3, R4, C2), or an icon-only row (R2). It works only
   for people with an existing audience (C1, C2, C4 are minimal because the name is known).
2. **A first screen with no role and no proof** (R1, R2).
3. **A split identity:** a two-title headline, two résumés and a separate project section for the
   old career (R6).
4. **Numbers that break:** counters that read "0+" without JavaScript, and two different year
   counts on the same site (R6); self-rated skill percentages (R6).
5. **Proof Antony cannot use:** employer logos as "trusted by" (R6, R9), audience counts (R3, R4),
   investor and testimonial rows (C6). The dev-tool pages opened share one skeleton — headline,
   product visual, logos, feature grid, testimonials — built for exactly those proofs.
6. **Skill walls** (R5, R6, R7) and a phone number in plain page text (R5).
7. **The demo is not on the first screen.** C6 leads with a video and C7 puts the demo last; the two
   quiz products opened as supporting pages (kahoot.com, mentimeter.com) show no usable quiz on
   their home pages. A running quiz in the first screen is uncommon even among quiz products.
8. **Demos that are empty without JavaScript** (C5, C7) or that depend on a third-party script or
   video host (C6, C7) — both excluded by rules 8 and 9 of section 5.
9. **Content hidden until script and animation run,** and signature navigation that slows a
   10-second scan (supporting page rauno.me).
10. **A quiet page is not a light page:** see the weights of C2, C4 and C6 in 11.2.
11. **Drawing-style decoration is already common.** Grid lines, crosshairs and "Fig." captions
    appear on design-engineer and dev-tool sites (rauno.me, linear.app), so technical-drawing
    styling alone will not read as Antony's story.
12. **Real visitors inside a shared demo** (C5) bring moderation and privacy work; rule 3 of
    section 5 (synthetic data only) stands.

### 11.5 The job market (20 postings)

- **Years of experience are the main filter.** 16 of 20 postings state years and 14 ask for three
  or more; 10 use the words "commercial", "professional" or "production". No approved fact
  describes paid software work.
- **Vetted marketplaces lead with years per skill** (R7, R8, R9), and the one marketplace posting
  read in full (J1) asks for 3+ years of commercial Django and 20+ hours a week.
- **Only 3 of the 20** are contract or part-time, not marked closed, and open to a Brazil-based
  candidate as written (J1, J2, J6).
- **What postings ask for:** Python 18, SQL 15 (PostgreSQL 12), cloud 14 (AWS 12), communication 14,
  REST API or DRF 12, CI/CD 11, testing 11, Git 10, a stated English level 10, a JavaScript
  framework 10 (React 8), Docker 9, Celery 6.
- **What no posting asks for:** Django Channels, WebSockets, HTMX, Alpine.js (0 of 20).
- **Hours and time zone:** part-time postings state 15–25 hours a week or more (J1, J3, J4); three
  cite US Eastern time (J1, J8, J14). `profile.availability` gives neither clock hours nor weekly
  hours.
- **AI:** coding tools are required in J8 and J19 and welcome in J18; one posting opened and not
  counted rejects engineers who ship code they do not understand.
- **Gaps against approved facts** (full table in `job-keywords.md`, section 5): years of commercial
  experience, cloud, REST API, CI/CD (the pipeline exists; only the fact is missing), Docker,
  monitoring, Celery, Redis, React and TypeScript.

### 11.6 What this changes in sections 6 to 8

Proposals for V.2 to V.4. The strategy rows were applied to section 6 in V.2 (2026-11-16); the
rows for sections 7 and 8 are applied in V.3 and V.4. Any new wording about Antony becomes a draft
fact first.

**Section 1 and 6 — strategy (V.2)**

| Where | Change | Why |
| --- | --- | --- |
| 1 (note on the target), 6.1 | Make the direct buyer — a founder, a small agency, a startup hiring one contractor — the first reader. Vetted marketplaces become a later channel, after a first paid contract exists as a fact | 11.5: marketplaces and most postings filter on years of commercial experience |
| 6.2, 6.3 | Keep "Python/Django developer" as the category and real-time as the proof. Order stack lines by what postings ask for: Python, Django, PostgreSQL, tests, Git; then Channels, WebSockets and HTMX (HTMX later dropped: no repository uses it, see 6.4) | 11.5: the differentiators are in 0 of 20 postings |
| 6.3 main message | "You can try one now" is true only when the real demo exists (F4). Until then the panel is a scripted replay with synthetic players and must be labelled as that | Rule 1 of section 5; pattern 8 |
| 6.3 support 3, 6.5 objection 2 | Availability needs clock hours with their US conversion and hours per week | 11.5; pattern 13 |
| 6.4 | Show dated evidence (CS50x 2022 → CS50W 2023 → QuizLive rebuilt 2026), never years per skill. Add a row for the honest status of QuizLive (in development; first version never used). Add rows for proofs that ship in F3 and F4 and become facts only then: CI, Docker and deployment, a small JSON API, error tracking, Redis | 11.5 gaps; patterns 3 and 12 |
| 6.5 objection 1 | The first screen needs a proof object, not text alone | Trap 1: minimal pages work only for known names |
| 6.5 new objection | "No React?" — answered plainly as a choice: server-rendered Django with HTMX (ADR-0001) (superseded by row 4 of 6.5) | 11.5: React in 8 of 20 |
| 6.5 objection 3 | State both the AI tools used and what Antony decided, reviewed and can explain | 11.5: postings split on AI |
| 6.2, 6.3, 7.3 wording | Four phrases need a fact, or new wording, before they render: "teams in several countries" (only `career-volvo` supports Sweden and Mexico); "tests and CI on every change" (not in `skills-tooling`); "build and ship" in the main message (QuizLive is in development and its first version was never put into use); and "an engineer's discipline since 2011" in headline B (2011 is the start of an internship, the degree is from 2017 — `career-product-development-since-2011` says "product development experience since 2011") | Rule 1 of section 5 |

**Section 7 — page script (V.3)**

| Where | Change | Why |
| --- | --- | --- |
| 7.2 hero | One labelled text action ("Email me") in the first screen and again at the end; never icon-only, never a phone number. Location, UTC offset, hours and weekly capacity in the availability line | Traps 1 and 6; pattern 13 |
| 7.2 proof panel | Replace "Try it" with a state label and an honest caption ("simulated game, synthetic players"); the action points to the case study until F4 | Pattern 8; rule 1 |
| 7.2 selected work | With QuizLive alone in v1, one feature row instead of a card grid | Pattern 3 |
| 7.2 how I work | One habit per sentence, each from an approved fact, in one place. One title in the headline | Pattern 4; trap 3 |
| 7.2 footer, rule 2 | Every number rendered on the server from one source; no animated counters | Trap 4 |
| 7.3 case study | Add a status line at the top; a two-client view (host and player); a "what the server sent" log beside the demo, which shows `quizlive-server-authority` directly | Patterns 8, 9, 10, 12 |
| 7.3 architecture | A static, captioned, numbered figure first; interaction as an enhancement with a text alternative per state | Pattern 11; trap 8 |
| 7.4 headlines | Keep the three-way test; the evidence weakly favours A or B (role first; C reaches the stack last and leans towards a two-part identity) | Pattern 2; trap 3 |

**Section 8 — visual brief (V.4)**

| Where | Change | Why |
| --- | --- | --- |
| 8.1 wordmark | Set the name in the text face; draw a monogram only for the favicon and social card | C1, C2, C4 |
| 8.3 type | Fix a contradiction: the brief asks for a display/text pairing plus a monospace and also "at most two families". Proposed rule: two self-hosted families, at most four files (a variable file counts as one), weights 400, 500 and 600; the third voice is italics or a system stack. Add metric-matched fallbacks to protect CLS. Inter alone will not differentiate | Pattern 5 |
| 8.4 grid | Text measure about 640–700 px; only the demo panel and diagrams go wider | Pattern 1 |
| 8.5 motion | Keep "nothing moves on load except the demo". Add: content is never hidden pending script; no animation on keyboard-initiated actions; one moving region per screen. Replace "spring-like easing" with ease-out tokens unless a prototype shows a need | Pattern 6; traps 9 and 10 |
| 8.6 motif | The drawing motif annotates software content only. Honest: numbered figure captions and callouts on the architecture diagram, labels naming real parts of the demo, a footer title block filled with real build data. Costume: dimension lines around headings, tolerance marks with invented numbers, blueprint backgrounds, drafting typefaces | Trap 11; `career-x1-internship` |
| Directions | **A** is viable only as an annotation layer. **B** carries the highest risk: its skeleton is the shared dev-tool page, built for proofs Antony cannot use, and it needs the most JavaScript. **C** is closest to the benchmarks but under-proves without a known name, so it needs the demo in the first screen. Option for V.5: keep A, B and C but drop B's dark-first full skin and ⌘K | Patterns 1, 6; traps 1, 5 |
| Demo position | 1440 px: two columns in one screen — name, headline, availability and actions on the left, the panel on the right with its state label level with the headline. 390 px: name, headline, availability and the primary action, then the panel in a compact state with its label, question and timer visible before scrolling. V.5 measures the exact heights | C5; trap 7 |
| Budget (rule 7) | The 200 KB budget is far below every site measured in 11.2. Keep it: it is achievable for a server-rendered page, and meeting it can become a proof once the page is measured | 11.2 |

### 11.7 Decisions the research informs

| # | What the research says | Evidence |
| --- | --- | --- |
| D1 | Nothing; it depends on Antony's evenings | — |
| D2 | Test all three; expect A or B to do better at 10 seconds | Weak |
| D3 | No portrait in the first screen of the craft sites; R2 and R3 use one. Optional, in About | Moderate |
| D4 | Following the system setting is the norm | Strong |
| D5 | No toggle in v1; if added later, in the footer | Moderate |
| D6 | No contact form on the craft sites; contact is a `mailto:`. Email first, no form in v1. The booking link is untested by this research | Moderate |
| D7 | Nothing (the partner's decision) | — |
| D8 | Code links are standard on peer portfolios (R5, R6) and the case study is what sets one apart. A public QuizLive repository should be a condition for the panel's code link, not "if ready" | Moderate |
| D9 | No site lists spoken languages except marketplace profiles, which label the English level (R8) | Weak |
| D10 | Domain and on-page name match on every personal site | Moderate |

**New decisions raised by the research** (added to section 14 and decided on 2026-11-16):

| # | Decision | Recommended |
| --- | --- | --- |
| D11 | Clock hours and weekly hours in the availability line | Yes — Antony states a realistic number; it becomes a fact |
| D12 | First reader of the site: marketplace recruiter or direct buyer | Direct buyer first; marketplaces after a first paid contract |
| D13 | Direction B in V.5: full "product console" or a reduced version | Reduced: no dark-first full skin, no ⌘K |
| D14 | A draft fact for the CI pipeline and pull-request workflow that already exist in this repository | Yes — the work exists, only the fact is missing |

## 12. From prototype to Django (V.7, part of F3)

- Tokens into `assets/css/input.css` (`@theme`, light and dark); fonts into `static/fonts/` with the
  licence files.
- Components into `templates/components/` (Django 6 template partials where HTMX swaps them).
- Pages built from `apps.core.facts`; the demo becomes the real QuizLive demo in F4.
- Playwright visual baselines taken from the approved prototype screenshots; axe and Lighthouse in CI.

## 13. Risks

| Risk | Mitigation |
| --- | --- |
| Text that must stay private (employer-internal context, personal notes) once sat in this repository, which goes public at launch | Done on 2026-11-16: the text left the files, the history was rewritten and the GitHub repository was recreated from the clean history. The loader now refuses hidden entries, unknown keys and non-text values in `content/facts.yaml`. **Before going public:** Antony repeats the private term scan over every commit |
| `status: draft` hides a fact from the pages, not from a public repository: the nutriapp draft facts would be readable on GitHub at launch | **Blocking for launch:** the partner agrees (D7), or the nutriapp drafts move out of the repository and its history before it becomes public. Antony decided on 2026-11-16 to keep the drafts in the repository for the local preview, so this check stays on the launch gate. Since 2026-11-23 it also covers `docs/design/direction-c/` (the reference, its screenshots and the handoff) and ADR-0010, which describe nutriapp (ADR-0010). Since 2026-11-26 (item 6b) it also covers `nutri_replay` and the `nu_*` copy in `content/copy/`, `interface.nutri`, `docs/copy/home.md`, `apps/core/tests/test_nutri.py`, and the published assets: the built site never draws the panel while the facts are drafts, but `site.css` carries the `nu-*` and `stage-nutri` class names and `replay.js` the `nutri` renderer (its comments name no product detail). If D7 is refused, all of it leaves the repository and its history |
| Over-design: effects that read as "junior trying hard" | Rule 7 budget, the "interaction must prove engineering" rule, `recruiter-persona` passes |
| The drawing motif becomes a gimmick | It annotates real content only (diagrams, specs), never decoration on every section |
| nutriapp not approved by the partner in time | v1 ships with QuizLive alone; nutriapp in v2 |
| Fonts or illustrations with unclear licences | Only open-licence fonts; all graphics drawn for this site |
| Timeline: F1 copy not written yet | V.3 before V.4; launch date decision D1 |

## 14. Decisions for Antony

Decided on 2026-11-16 unless marked open or dated.

| # | Decision | Recommended | Decided |
| --- | --- | --- | --- |
| D1 | Launch v1 date: keep Dec 7 or move to Dec 14 | Dec 14 — V.3 to V.6 need about three weeks of evenings | **Dec 14** |
| D2 | Headline A, B or C (7.4) | Test all three in the prototypes; pick after the 10-second tests | Open — decided after the tests with real people on the final domain (F3); A renders until then |
| D3 | Portrait photo on the site | Optional; if used, one recent, natural photo in About, not the hero | **Home hero (192 px) and About (640 px)**, WebP without metadata; the original stays out of the repository (changed on 2026-11-18, after the V.5 prototypes) |
| D4 | Default theme | Follow the system setting | **Follows the system** |
| D5 | Theme toggle | Only if the chosen direction needs it | **No toggle in v1** |
| D6 | Contact: email + booking link, or also a form | Email + booking link; no form in v1 | **Email + booking link, no form** |
| D7 | What of nutriapp is public (with the partner) | Case study without screenshots of real data, synthetic sandbox later | Open — with the partner |
| D8 | Which repositories are public at launch | This portfolio and `cs50-final-projects`; QuizLive as a condition for the code link in the replay panel | Open |
| D9 | Spanish and German on the site | Résumé only, as stated in facts | **Résumé only** |
| D10 | Domain and wordmark text | Domain first, then the wordmark matches it | **Domain first** (the name itself is open) |
| D11 | Clock hours and weekly capacity in the availability line | Yes, as a fact | **Monday to Friday, 18:00–00:00, and Saturdays, 07:00–12:00, Brasília time (UTC-3), up to 25 hours a week** (revised on 2026-11-21; was weekdays only, up to 20 hours). Home shows the weekly capacity and the UTC offset, not the clock hours; Contact shows the hours, converted to the reader's time zone by a later script; no ET/PT conversion |
| D12 | First reader of the site | The direct buyer; vetted marketplaces after a first paid contract | **Direct buyer** |
| D13 | Direction B in V.5 | Reduced: no dark-first full skin, no ⌘K | **Reduced** |
| D14 | A fact for the CI and pull-request workflow that already exists | Yes, as a draft for Antony to approve | **Yes** |
| D15 | Technology and language icons | None: a plain text list reads faster and needs no third-party artwork | **No icons** (2026-11-18) |
| D16 | Direction after V.5 | One combined direction: B's header and panel, A's sections below | **Combined** (2026-11-18); recorded in ADR-0006. The tests with real people come in F3 and may change details |
| D17 | Employer logos | — | **Yes, on the career timeline only** (2026-11-21; ADR-0006): beside the company name, which stays in text, never instead of it and never as a "trusted by" row; the official SVG with its drawing unchanged, single-colour in `currentColor`, as tall as the text, descriptive alt text, about 2 KB each, inside the 200 KB budget; files in `static/img/logos/` with source and date in its README. Volvo Group and Electrolux Group; X1 Tecnologias has no official logo and stays text only |
| D18 | Project screenshots | Lazy-loaded below the fold, so the page budget holds | **Yes, in case studies** (2026-11-21): below the fold, `loading="lazy"`, explicit width and height, WebP, at most 150 KB each and outside the 200 KB page budget (`build_static` checks both); synthetic data only (rule 3), nothing from nutriapp before D7 |

## 15. Sources

- [Standout — Portfolio for senior software engineers](https://standout.work/blog/portfolio-for-senior-software-engineers) (accessed 2026-11-16)
- [techinterview.org — Personal website and portfolio for engineers: when to build one](https://www.techinterview.org/post/3233474627/personal-website-portfolio-engineers/) (accessed 2026-11-16)
- [Underdog.io — Software engineer portfolio that proves you can ship](https://underdog.io/blog/software-engineer-portfolio) (accessed 2026-11-16)
- [Colorlib — 21 best developer and software engineer portfolio websites (2026)](https://colorlib.com/wp/developer-portfolios/) (accessed 2026-11-16)
- V.1 research (16 benchmark sites and 20 job postings, each cited with its URL, accessed 2026-11-16): [`docs/research/`](research/)
