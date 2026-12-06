# Home (`/`) — V.3 script, V.6 round 2

V.3 script for the home page (plan section 7.2), revised in V.6 copy round 2 (2026-11-18). Text in
quotes renders exactly as written. Fact ids are in brackets; `[ui]` marks interface text that makes
no claim. "Render verbatim" means the page reads the text from `content/facts.yaml`; do not retype
it. Placeholders in braces are filled by the server.

## Head

Direction C (ADR-0010), V.7 item 3. In this item `profile.headline` takes the text of
`profile-headline-full-stack`, so citing `profile.headline` here cites that approved wording.

- `<title>`: "Antony Wilms · Full-stack Python/Django developer" [profile.name, profile.headline]
- Meta description: "Full-stack Python/Django developer building AI-powered and real-time web
  apps. Remote contract work, up to {weekly_hours} hours a week." [profile.headline,
  profile.availability]
  - `{weekly_hours}` is read from `profile.availability` when the page renders; it is never
    typed (ADR-0009). The clock hours are not on Home (plan decision D11, ADR-0010).
  - The headline's "with a background in mechanical product development since 2011" is left
    out to keep the description short enough for search results; the hero says it first.

## 0. Header

- Skip link: "Skip to content" [ui]
- Monogram: "AW" [ui] — decorative, `aria-hidden="true"`; the name beside it is the link text.
- Name link (to the top of Home): "Antony Wilms" [profile.name]
- Navigation, anchors on Home (ADR-0010 page map): "Work" → `#work` · "Experience" →
  `#experience` · "Skills" → `#skills` [ui], then the pages: "Résumé" → `/resume/` [ui]
  (Antony, 2026-11-30; item 7b). Like the anchors, it shows from 37.5rem: on a phone the header
  keeps only the monogram, the name and "Email me" (ADR-0010).
  - Each link renders only when its section is on the page. In item 3 only "Work" has a section;
    "Experience" arrives in item 4 and "Skills" in item 5.
  - "About", "Résumé" and "Contact" leave the header: ADR-0010 absorbs About and Contact into
    Home.
- Header action, pill: "Email me" → `mailto:{contact_email}` [ui]
- Phone: only the monogram, the name link and "Email me"; the navigation links are hidden.

## 1. Hero

Navy band with the blueprint grid (ADR-0010). Left column top to bottom: eyebrow, `<h1>`, lead,
actions, availability chip, pause control. Right column: the drawing sheet. Below both: the stats
strip.

- Portrait, at the start of the eyebrow: alt text "Portrait of Antony Wilms" [profile.name]
  - The `<h1>` no longer says the name, so the photo needs its own text alternative.
- Eyebrow: "Full-stack Python/Django developer · {location}" [profile-headline-full-stack,
  profile.location]
  - Renders "Full-stack Python/Django developer · Curitiba, Brazil". "Python/Django" above the
    fold is the keyword a recruiter screens for (recruiter review, 2026-12-04). The reference says
    "Curitiba" alone; the city is read from `profile.location`, never typed (ADR-0009), so the
    country comes with it. Uppercase is a CSS style; the text stays as written here.
- `<h1>`, two entries in one heading (the second renders in amber; no markup inside either):
  - "I've engineered products since 2011." [career-product-development-since-2011]
  - "Now I build them as software." [profile-positioning-software]
- Lead: "Product development at Volvo Group and Electrolux Group, and now full-stack web apps,
  from the database to the interface: an AI-powered SaaS and a real-time quiz platform."
  [career-volvo, career-electrolux, profile-positioning-software,
  software-full-stack-spec-to-product, quizlive-what]
  - Changed from the reference. "Requirements" has no backing fact, and a list of tasks after the
    companies would read as if each did them all (fact-checker, 2026-11-23): what each company's
    work was goes in Experience (item 4). X1 Tecnologias, an internship, is left out of the lead
    (Antony, 2026-11-23); Experience keeps it. "Since 2011" is left out too: the H1 says it, and
    "since 2011 at Volvo Group" would be wrong (Volvo began in 2012). "Clinical" needs the draft
    `nutriapp-what`; "an AI-powered SaaS" is the approved wording of
    `software-full-stack-spec-to-product` (its generic mention approved by Antony, partner aware,
    2026-11-23). Company names are written as in the facts. No bold: the layer renders plain
    text.
- Primary action: "Email me" → `mailto:{contact_email}` [ui]
- Secondary action: "See the work" → `#work` [ui]
- Availability chip: "Available for contract work · up to {weekly_hours} h/week · {utc_offset}"
  [profile.availability]
  - `{weekly_hours}` and `{utc_offset}` are read from `profile.availability` when the page
    renders: "up to 25 h/week · UTC-3". No clock hours on Home (D11, ADR-0010). The pulsing dot
    is decoration with no text.
- Pause control, a native checkbox with a visible label (ADR-0010, works without JavaScript):
  "Pause animation" [ui]
- Stats strip, four cells, value then label:
  - "2011" [career-product-development-since-2011] / "in mechanical product development since"
    [career-product-development-since-2011]
  - "Full stack" [software-full-stack-spec-to-product] / "AI SaaS and real-time apps, from spec
    to working application" [software-full-stack-spec-to-product]
    - "Working application", never "production": QuizLive is not deployed
      (`quizlive-how-built`). HANDOFF truth notes.
  - "5,386" [nutriapp-tests] / "passing tests in nutriapp · Dec 2026" [nutriapp-tests]
    - In place of the Electrolux title (Antony, 2026-12-04, after the recruiter review): the
      count is a dated run, so the label keeps its date. Shown only where nutriapp's panel is
      (a product the page does not show is not named in its hero).
  - "3" [education-cs50x, education-cs50p, education-cs50w] / "Harvard CS50 certificates"
    [education-cs50x, education-cs50p, education-cs50w]

### Drawing sheet (decorative)

The whole sheet is `aria-hidden="true"` and repeats real content; its portrait has `alt=""`. Its
numbers (380, 200, Ø 68, the phase numbers 01, 02 and 03, and the CSS with its px values) and the
code syntax around the strings below are drawing geometry rendered from a Python module, not copy.
Only these words are copy:

- Phase labels, after the numbers 01, 02, 03: "drawing" · "code" · "app" [ui]
  - The pills keep the same words on every screen, in one row (the years are in the title block
    only: a pill with its year does not fit a 360 px sheet).
- Code panel, file tabs: "card.html" · "card.css" [ui]
- Code panel, text inside the markup:
  - heading: "Antony Wilms" [profile.name]
  - paragraph: "Product engineer → software" [profile-positioning-software]
  - link: "Email me" [ui]
- Rendered card:
  - name: "Antony Wilms" [profile.name]
  - role: "Product engineer → full-stack developer" [profile-positioning-software,
    profile-headline-full-stack]
  - button: "Email me" [ui]
- Title block (a strip under the drawing, on every screen):
  - "Drawn by" [ui]
  - "Antony Wilms" [profile.name]
    - The reference says "A. Wilms". An initial cannot pass the layer's rule that a sentence
      citing `profile.name` says the full name, and as `[ui]` it would be a name with no fact
      behind it. The full name comes from the fact.
  - "Rev A" [ui] / "drawing · 2011" [career-product-development-since-2011]
  - "Rev B" [ui] / "code · 2022" [software-writing-code-since-2022]
  - "Rev C" [ui] / "app · 2026" [quizlive-rebuild]
    - "App", not "product": the fact backs a rebuild in 2026, and QuizLive is not deployed, so
      "product" would imply one in use (fact-checker, 2026-11-23; Antony chose "app").
  - Uppercase ("DRAWN BY", "REV A") is a CSS style; the text stays as written here.

## 2. Selected work

Direction C (ADR-0010), V.7 item 6. Right after the hero. One large panel per project, nutriapp
first (item 6b), then QuizLive. Each pairs copy, with a numbered legend, with a scripted replay on
synthetic data. The replays are labelled "Replay", never "Live demo": they are scripted
animations, and the real demos come in v2 (ADR-0006, ADR-0008). Every nutriapp sentence cites a
nutriapp fact, all draft until the business partner agrees (D7), so the two-product heading shows
only where drafts are shown, and the section reads whole with QuizLive alone. The V.6 proof panel,
the V.6 Work rows (QuizLive and CS50) and "How I work" left Home in item 6 (sections 3 and 4 of
earlier versions of this script); their facts stay in facts.yaml.

- Kicker: "Selected work" [ui]
- `<h2>`, with nutriapp on the page: "Two products, built end to end." [nutriapp-what,
  quizlive-what, software-full-stack-spec-to-product]
  - "End to end" is the approved fact's own phrase: "from the specification to a working
    application". It does not say deployed or in use.
  - Not "I built": both products are in development, and the past tense read as finished
    (fact-checker, release gate, 2026-12-06; Antony chose this wording).
- `<h2>`, with QuizLive alone: "A real-time app, built end to end."
  [software-full-stack-spec-to-product, quizlive-what]
  - Chosen by Antony on 2026-11-25. Passive, so it claims no sole authorship. No "shipped", "in
    production" or "live": QuizLive is not deployed (`quizlive-how-built`).
- Stage label, on every stage: "Replay" [ui]
- Controls, created by the script: "Pause replay" / "Play replay" / "Step forward" [ui]
- Each panel's link: "Read the case study" [ui] → `/work/<slug>`, dashed until item 7 adds the
  page.

### nutriapp panel (item 6b)

Drawn first, and only beside the QuizLive panel (Antony, 2026-11-26). Every sentence cites
nutriapp facts, all `draft` until the business partner agrees (D7). The stage is drawn only where
every fact the replay names may be shown (`nutri_replay.facts`, all eight `nutriapp-*`), so an
approved title never lets the transcript, the dose flag or the agenda through on its own.

- Name: "nutriapp" [projects.nutriapp.name] · pill: "Flagship" [ui] · status: "In development"
  [projects.nutriapp.status]
  - "Flagship" is Antony's word for his main product (2026-11-26). It is a label, not a claim
    about users or revenue.
- Title line: "AI drafts intake forms and prescriptions. The nutritionist decides."
  [nutriapp-ai] (round 1: "the clinical record" said more than the fact; Antony, 2026-11-27)
- "Practice-management SaaS for nutritionists: scheduling, clinical records, meal plans and
  patient follow-up." [nutriapp-what]
- Legend, an `ol`, bold lead then the rest of the sentence. The numbers match the `aria-hidden`
  markers on the stage:
  1. "Records the consultation" "and transcribes it afterwards, when the nutritionist asks."
     [nutriapp-transcription]
     - Item 7d (2026-12-02): nutriapp records first and transcribes only when asked, so the
       legend no longer says it records and transcribes at once.
  2. "Drafts each answer with its source:" "the passage of the transcript it came from."
     [nutriapp-ai, nutriapp-ai-sources]
  3. "Saves no AI draft until the nutritionist approves it;" "answers that mention a medication
     or a dose are flagged." [nutriapp-ai, nutriapp-dose-flag]
     - `nutriapp-ai` says the professional approves every AI action before anything is saved;
       the lead says "no AI draft", not "nothing", so it claims no more than the fact.
  4. "Plans that add up:" "energy and macronutrients update as foods are added."
     [nutriapp-meal-plan-totals]
- "I am the sole developer; a business partner handles everything outside the code."
  [nutriapp-role]
- Stack chips: render `projects.nutriapp.stack`. [projects.nutriapp.stack]
  - Antony confirmed PostgreSQL, Tailwind CSS and OpenAI on 2026-11-27 (round 1); the
    evidence stays the private repository.
- Stage caption: "nutriapp · consultation, meal plan and agenda" [nutriapp-what,
  nutriapp-transcription]
- Stage note, under the caption and outside the sticky bar, visible with or without script:
  "Invented patient and data" [ui]
- Stage: a consultation screen (the patient's initials and name, a REC clock and a recording
  timeline that fills from left to right until the recording stops; at that moment the label "AI
  transcript · requested by the nutritionist" [ui] appears, and the transcript follows, each
  speaker on their own lines, then the AI draft: two answers, each with its source passage, the dose
  flagged "Medication or dose · check", and "Review & approve", which becomes "Approved by the
  nutritionist · saved"), then a meal plan whose energy, protein, carbs and fat totals rise as each
  food is added, and an agenda whose appointments show Confirmed, Reminder sent and Online as
  independent tags [nutriapp-agenda]. From the synthetic script in `nutri_replay`.
  - No bars on the meal plan (plan T2, Antony 2026-11-26): a bar needs a target, and no fact
    says nutriapp sets one. The totals are numbers, summed from the foods by the server.
  - The approval is a word in a pill, not a button: the stage holds no control that does nothing.
- While the replay has revealed nothing in a panel yet, the panel says so in a muted hint, so
  the stage never looks unloaded: "Nothing transcribed yet", "No draft yet", "No foods yet",
  "No appointments yet" [ui]. Until the first food, the plan totals read "—", not zero.
- Without JavaScript and under reduced motion: the final state (everything shown, the draft
  approved, the recording stopped) renders on the server.
- Text alternative for screen readers (visually hidden): "Replay of a consultation with an
  invented patient, Emma R. The consultation is recorded, and then the recording stops. The
  nutritionist asks for the transcript, and it appears with each speaker on their own lines. The
  AI drafts two intake answers, each with the sentence it came from, and flags the vitamin D dose
  for checking; the nutritionist approves the draft before it is saved. A meal plan adds three
  foods and its totals rise with each one, and the agenda shows whether each appointment is
  confirmed, reminded or online." [nutriapp-transcription, nutriapp-ai, nutriapp-ai-sources,
  nutriapp-dose-flag, nutriapp-meal-plan-totals, nutriapp-agenda]
- Invented people (Antony, 2026-11-26: names familiar to recruiters in the US and Europe): Emma
  R. (the patient), Daniel K. and Sofia L. (the other appointments).

### QuizLive panel

- Name: "QuizLive" [projects.quizlive.name] · pill: "Real-time" [ui] · status: "In development"
  [projects.quizlive.status]
- Title line: "One host screen. Every player in sync. The server keeps score." [quizlive-what,
  quizlive-server-authority]
  - The reference says "Every phone". Players do not always answer on a phone (Antony,
    2026-11-25), so the title says "player".
- "A live quiz platform for sales-team training, rebuilt from scratch in 2026; the 2023
  prototype, built with a partner, checked the server every second instead of receiving live
  updates." [quizlive-what, quizlive-rebuild, quizlive-origin]
  - Says what polling meant instead of the jargon (Antony, 2026-11-26). "Every second" is
    `quizlive-origin`'s figure; "live updates" is the WebSockets of `quizlive-rebuild`.
  - "Live quiz platform" names the kind of app, in `quizlive-what`'s words. It is not a status.
    The partner is said and not named.
- Legend, an `ol`, bold lead then the rest of the sentence. The numbers match the `aria-hidden`
  markers on the stage:
  1. "Join by PIN" "with no account." [quizlive-what]
  2. "Every screen in sync" "over WebSockets: questions, the remaining time and the
     leaderboard." [quizlive-what]
  3. "The server owns the game:" "it runs the timer, scores each answer, and never sends the
     correct answer to players' browsers before the reveal." [quizlive-server-authority]
     - This carries the point of the old "What the server sent" log, which left the replay
       (plan decision 2).
- "The rebuild is my own project; its planning file and commit messages record its steps."
  [quizlive-role]
  - The h2 says "built", so the panel points to the written record, in the fact's words. The
    site names no coding assistant (Antony, 2026-12-04): the repositories say how the code is
    built.
- Stack chips: render `projects.quizlive.stack`. [projects.quizlive.stack]
- Stage caption: "QuizLive · host screen + player phone" [ui]
  - "Phone" matches the phone's accessible name ("Alex's phone") and the criterion (AC-3).
- Stage: host screen (question, countdown ring, answers counter, four lettered tiles, a
  leaderboard that reorders) and Alex's screen (question, then the result, rank and points), from
  the synthetic script below.
- Without JavaScript and under reduced motion: the final state (question 3 revealed, final
  leaderboard) renders on the server, with the same label, caption and legend.
- Text alternative for screen readers (visually hidden): "Replay of a three-question quiz about
  web development, with five invented players. The host screen shows each question, the
  countdown, the answers coming in and the leaderboard. Alex's screen shows the answer Alex chose
  and the result. Final leaderboard: Priya first, Tomas second, Ines third." [ui]

## 5. Experience

Direction C (ADR-0010), V.7 item 4. Replaces "Background". A two-lane timeline, then five cards
with logo tiles. Two tracks, never merged: "since 2011" belongs to product engineering only, and
the software lane is dated by course and project. nutriapp (waits for the partner, D7), the 2024
QR code generator and the Yellow Belt (draft facts) are left out; the section reads whole without
them.

- Kicker: "Experience" [ui]
- `<h2>`: "Two tracks, one engineer." [career-product-development-since-2011, career-electrolux,
  software-writing-code-since-2022]
  - Kept from the reference. "Engineer" is his job title at Electrolux Group ("Senior Product
    Development Engineer"); it does not say "software engineer". The two tracks are the two lanes
    below, and the software fact says they run alongside each other ("alongside his engineering
    job").

### Timeline

Positions come from the dates of the one fact each segment cites (code, not copy). The years in
the screen-reader list are read from those dates, never typed here.

- Lane 1: "Product engineering" [career-product-development-since-2011]
  - Note: "Mechanical · automotive · appliances" [career-product-development-since-2011,
    career-x1-internship, career-volvo, career-electrolux, career-sectors]
    - "Mechanical": `career-product-development-since-2011`. "Automotive" and "appliances":
      `career-sectors` (Volvo Group, Electrolux Group), approved by Antony on 2026-11-24, who
      chose "appliances" over "fabric care" as the word any reader understands.
- Lane 2: "Software" [software-writing-code-since-2022]
  - Note: "Writing code since 2022" [software-writing-code-since-2022]
- Segments, product lane:
  - "X1" [career-x1-internship]
  - "Volvo Group" [career-volvo]
  - "BME" [education-bme-exchange] — a one-year bar is about 50 px on a desktop, so the word
    "exchange" does not fit; the bar is pale and dashed (study, not a job), screen readers hear
    "BME exchange" [education-bme-exchange], and the school card says "exchange".
  - "Electrolux Group" [career-electrolux], at every width. The bar runs from 2016, when he was an
    analyst, so it carries no current title (review of item 4); the card gives the titles and
    says "Analyst until I graduated in 2017".
- Segment, software lane: one continuous bar, "Software development"
  [software-writing-code-since-2022], from 2022 to now, full blue as the Electrolux bar is full
  amber (Antony, 2026-12-05). It replaced three one-year bars (CS50x, Quiz, Tool); the courses
  and projects are told in the software card. Not "Full-stack development": the fact dates
  writing code from 2022, and full-stack is his current title (fact-checker, 2026-12-05).
- Below 65rem each lane lists its bars with their years, under its track (hidden from screen
  readers, which read the bars' own words); only the Electrolux bar keeps its name inside there.
- After a year, for a period that has not ended: "now" [ui] (screen-reader text, e.g.
  "Electrolux Group, 2016–now").

### Cards

Each card: dates, role (`<h3>`), organisation, body. Every logo tile has the organisation's name
as its `alt` text and in text beside it (ADR-0010).

- Electrolux Group
  - "2016 — now" [career-electrolux] · "Senior Product Development Engineer" [career-electrolux] ·
    "Electrolux Group · Fabric Care" [career-electrolux]
  - "Analyst until I graduated in 2017. Now also Global & Regional Domain Manager. I manage the
    new-product development lifecycle. I lead scope and strategy for global modularization and
    standardization, and I coordinate engineering changes across multiple plants with
    Manufacturing, Quality, Purchasing and Design." [career-electrolux, career-electrolux-scope]
    - The analyst years are said, so "2016 — now" under the senior title does not read as senior
      since 2016.
  - Logo alt: "Electrolux Group" [ui]
- Volvo Group
  - "2012 — 2014" [career-volvo] · "Product Development Analyst" [career-volvo] · "Volvo Group"
    [career-volvo]
  - "I developed and validated repair methods and contributed to design reviews, working with
    teams in Sweden and Mexico." [career-volvo]
  - "Before that, 2011–2012: product development intern at X1 Tecnologias. 3D models and technical
    drawings in Pro/ENGINEER and Creo for assembly fixtures and welded structures."
    [career-x1-internship]
    - Full years: the layer refuses "2011–12", whose "12" is in no fact.
  - Logo alt: "Volvo Group" [ui] — the reference says "Volvo"; the alt is the name in the org line.
- School (UFPR and BME logos)
  - "2017 · exchange 2014–2015" [education-ufpr, education-bme-exchange] · "Bachelor's degree in
    Mechanical Engineering" [education-ufpr] · "Federal University of Paraná (UFPR)"
    [education-ufpr]
    - The reference says "B.Sc."; the fact says "Bachelor's degree", so the card does too.
  - "Graduated in 2017. In 2014–2015 I spent a one-year exchange in mechanical engineering at the
    Budapest University of Technology and Economics (BME). It was taught in English, on a Science
    without Borders (CAPES) scholarship." [education-ufpr, education-bme-exchange]
  - Logo alts: "UFPR" [ui] · "BME" [education-bme-exchange] (the logo waits for the exchange fact)
- MBA, the navy focus card (FGV logo)
  - "2026 — now" [education-mba-fgv] · "MBA in Project Management" [education-mba-fgv] ·
    "FGV · Fundação Getulio Vargas" [education-mba-fgv]
    - The school's full name is added for readers abroad; it is the name of FGV, not a claim
      about Antony.
  - "In progress, until October 2027. It covers the management side of delivery: scope, schedule
    and cost, risk, agile methods, negotiation, and AI applied to projects." [education-mba-fgv,
    education-mba-fgv-focus]
  - Chips, each one subject of the curriculum: "Scope" · "Schedule & cost" · "Risk" · "Agile" ·
    "AI in projects" [education-mba-fgv-focus]
  - Logo alt: "FGV" [ui]
- Software, full width (QuizLive and nutriapp word marks)
  - Word marks: "QuizLive" [projects.quizlive] and, where nutriapp may be shown, its name
    [projects.nutriapp.name]
  - "Writing code since 2022" [software-writing-code-since-2022] (not "2022 — now", which read
    as a job title held since 2022; review of item 4) · "Full-stack developer"
    [profile-headline-full-stack] · "Alongside my engineering job"
    [software-writing-code-since-2022], the fact's own words.
  - "Three Harvard CS50 certificates: CS50x in 2022, CS50P and CS50W in 2023. Then QuizLive, a live
    quiz platform for sales-team training. Its first version, in 2023, was a prototype built with
    a partner. In 2026 I rebuilt it from scratch with WebSockets. The rebuild is my own project,
    built in small steps." [education-cs50x, education-cs50p,
    education-cs50w, quizlive-what, quizlive-origin, quizlive-rebuild, quizlive-role]
    - Each course name links to its certificate (the `evidence.ref` URL of its fact); "QuizLive"
      links to `/work/quizlive`. [ui]
    - "My own project" follows `quizlive-role`. The site names no coding assistant: Antony's
      decision of 2026-12-04, an exception to the visual-identity plan's "nothing implies
      unassisted work" (section 5, rule 4), because the repositories say how the code is built.
      The partner is not named.
  - "Since 2026 I have also been building nutriapp, a practice-management SaaS for nutritionists,
    as its sole developer." [nutriapp-since-2026, nutriapp-what, nutriapp-role], only where
    nutriapp may be shown; "nutriapp" links to `/work/nutriapp` [ui]. "Been building", as the
    fact says: nutriapp is in development (fact-checker, 2026-12-05). Approved by Antony and the
    business partner on 2026-12-05.
  - "At my engineering job at Electrolux Group, in 2025–2026, I also built an internal Python tool
    that automates engineering report preparation." [career-electrolux-internal-tools]
    - A separate sentence: the tool was built at his job, not independently. Generic (ADR-0010):
      no tool name, data, file format or figure. "Yellow Belt" waits for its fact.

## 6. Skills

Direction C (ADR-0010), V.7 item 5. Four cards with chips. Every chip comes from a `skills-*`
fact: split on " · ", each part is in the claim of the fact it cites (a test checks it). No skill
bars, no years per skill. Card names are labels [ui]: a card shows while one of its chips may
be shown, so one draft language leaves the other two (review of item 5, round 2).

- Kicker: "Skills" [ui]
- `<h2>`: "What I build with." [ui] — a label, so one card's draft fact hides that card, never
  the section (review of item 5); the chips carry the claims.
  - Kept from the reference. The languages card is not a tool, but the heading reads as the
    section's title, and the card says what it is.
- Card "Back end" [ui]
  - Chips: "Python" · "Django" · "Channels" · "PostgreSQL" · "Celery" · "Redis" [skills-backend] ·
    "pytest" [skills-tooling]
  - "Channels" is "Django Channels" in the fact; the card sits under "Django", so the short name
    keeps the chip on one line at 360 px.
  - SQLite and Flask (coursework) are in the fact and left off to keep the card short, as in the
    reference; Work names Flask. pytest joins this card; Git and GitHub stay out (Antony,
    2026-11-24).
- Card "Front end" [ui]
  - Chips: "HTML" · "CSS" · "Tailwind CSS" · "JavaScript" · "Alpine.js" [skills-frontend]
  - No HTMX: no repository uses it yet (comment on `skills-frontend`).
- Card "AI" [ui]
  - Chip: "OpenAI API" [skills-ai]
  - Nothing else. No "Claude Code" chip: it is shown by the code and the "How I work" section
    (Antony, 2026-11-24). No "Transcript → form": it is nutriapp's, and its fact is a draft.
- Card "Languages" [ui]
  - Chips: "English · full professional" [skills-language-english] · "Portuguese · native"
    [skills-language-portuguese] · "Spanish · limited working" [skills-language-spanish]
  - "Proficiency" is dropped from the chips to keep them short; the levels are the facts' own
    words. German stays off (ADR-0010).

## 7. Contact

Navy panel with the blueprint grid, no motion. The clock hours are shown here and nowhere else on
Home (D11, ADR-0010).

- Kicker: "Contact" [ui]
- `<h2>`: "Hand me the spec. I'll ship the software." [software-full-stack-spec-to-product]
  - The reference's words, chosen by Antony on 2026-11-25 over "I'll build a working
    application.". It is an offer in the future tense, not a status: plan section 6.6 bans
    "shipped" as a word about existing software, and no sentence here says any has shipped.
- "I'm available for remote contract work Monday to Friday, {weekday_hours}, and Saturdays,
  {saturday_hours}, Brasília time ({utc_offset}), up to {weekly_hours} hours a week. Tell me what
  you are building." [profile.availability]
  - Every value is read from `profile.availability` when the page renders: "18:00–00:00",
    "07:00–12:00", "UTC-3", "25". None is typed (ADR-0009).
  - Clock hours, not "weekday evenings and Saturday mornings in Brazil" (the reference): D11 asks
    for the hours a client can plan around.
- Actions: "Email me" → `mailto:{contact_email}` (dashed, with "(not available yet)" for screen
  readers, until the address exists) · "LinkedIn" → `{linkedin_url}` · "GitHub" → the GitHub
  profile (after the recruiter review, 2026-12-04) · "Résumé" → `/resume/`
  · "Résumé PDF" → `/resume.pdf` (dashed until item 7) [ui]
  - "Résumé" (item 7b, Codex review): on a phone the header's links are hidden (ADR-0010), so
    Contact is the way to the HTML résumé there.
  - "Résumé PDF", the reference's shorter label (Antony, 2026-11-25), so the three pills fit on a
    phone; it replaces "Download my résumé (PDF)" in the shared copy.
  - "Book a call" leaves Home (Antony, 2026-11-24); the booking setting stays for later.

## 8. Footer

One line (AC-5).

- "© {current_year} Antony Wilms" [profile.name]
- "Built with Django, published as a static site" [ui] — about the site, not about Antony
  (ADR-0001, ADR-0008).
- "Source on GitHub" → `{repo_url}` — renders only when the repository is public (D8). [ui]
- "Last deploy: {deploy_date}" — only in the static build, from the build artifact, never typed.
  [ui]
- "How this site is built" leaves the footer; the "How I work" section keeps the link.

## Synthetic replay content (invented — not real QuizLive data)

Everything in this section is fictional. It drives the scripted replay on Home. The points are invented display values; they do not describe QuizLive's scoring
rules. The questions are about web development, so a reader who does not write code can follow
them, and each has exactly one right option.

- Game PIN shown on the host screen: "PIN 000 000" (an obviously fake PIN)
- Timer per question: 20 s
- Players: Ines, Tomas, Priya, Alex, Lena
- The player pane follows Alex, so it shows one right answer and two wrong ones. Alex's choices:
  Q1 "Django", Q2 "Python", Q3 "GitHub".

| # | Question | Options (correct in bold) |
| --- | --- | --- |
| 1 | "Which of these is a Python web framework?" | React · **Django** · Rails · Laravel |
| 2 | "Which language do web browsers run natively?" | Python · Java · **JavaScript** · Go |
| 3 | "Which of these is a database?" | Tailwind CSS · **PostgreSQL** · GitHub · Linux |

Answers (✓ correct, ✗ wrong, — no answer):

| Player | Q1 | Q2 | Q3 |
| --- | --- | --- | --- |
| Priya | ✓ | ✓ | ✓ |
| Tomas | ✓ | ✗ | ✓ |
| Ines | ✗ | ✓ | ✓ |
| Alex | ✓ | ✗ | ✗ |
| Lena | — | ✓ | ✗ |

Leaderboard after each question (invented points; a faster right answer earns more):

| After | 1st | 2nd | 3rd | 4th | 5th |
| --- | --- | --- | --- | --- | --- |
| Q1 | Priya 900 | Tomas 850 | Alex 700 | Ines 0 | Lena 0 |
| Q2 | Priya 1,750 | Tomas 850 | Ines 800 | Alex 700 | Lena 650 |
| Q3 | Priya 2,600 | Tomas 1,650 | Ines 1,550 | Alex 700 | Lena 650 |

Narration, one cycle per question. It is not drawn (item 6, plan decision 2): the live region
reads it when the reader steps through the replay (plain words, not QuizLive's message format):

1. "Question 1 sent to 5 players — 4 options, no correct answer"
2. "Timer started on the server — 20 s"
3. "Answer from Priya received — scored on the server" (one line per player who answers)
4. "Time is up"
5. "Reveal sent — correct answer: Django"
6. "Leaderboard sent"
