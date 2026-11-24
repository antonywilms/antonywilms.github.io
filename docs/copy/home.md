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
  `#experience` · "Skills" → `#skills` [ui]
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
- Eyebrow: "Full-stack developer · Python · JavaScript · {location}" [profile-headline-full-stack,
  skills-backend, skills-frontend, profile.location]
  - Renders "Full-stack developer · Python · JavaScript · Curitiba, Brazil". The reference says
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
  - "2011" [career-product-development-since-2011] / "in product development since"
    [career-product-development-since-2011]
  - "Full stack" [software-full-stack-spec-to-product] / "AI SaaS and real-time apps, from spec
    to working application" [software-full-stack-spec-to-product]
    - "Working application", never "production": QuizLive is not deployed
      (`quizlive-how-built`). HANDOFF truth notes.
  - "Global & Regional" [career-electrolux] / "Domain Manager at Electrolux Group"
    [career-electrolux]
    - The title is always whole; never cut to "Global" (ADR-0010).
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

## 2. Proof panel (QuizLive replay)

Since V.7 item 3 this panel sits right below the hero band, unchanged until V.7 item 6.

- State label, first in the panel header: "Simulated replay · synthetic players" [ui]
- Panel heading: "QuizLive — a real-time quiz app" [quizlive-what]
- Panel content: question, timer, answers arriving, leaderboard — from the synthetic script below.
  No quiz title.
- Pane labels: "Host · laptop" and "Player · Kofi's phone" [ui]
- Controls: "Pause replay" / "Play replay" [ui]
- Caption: "In QuizLive, the server runs the timer and scores each answer. It never sends the
  correct answer to a player's browser before the reveal." [quizlive-server-authority]
- Action: "Read how it works" → `/work/quizlive` [ui]
- Without JavaScript and under reduced motion: the final state (question 3 revealed, final
  leaderboard) renders on the server, with the same label and caption.
- Text alternative for screen readers (visually hidden): "Simulated replay of a three-question quiz
  about web development, with five invented players. Final leaderboard: Priya first, Tomas second, Ines
  third." [ui]

## 3. Work

- `<h2>`: "Work" [ui]
- First feature row (not a card grid):
  - Name: "QuizLive" · status: "In development" [projects.quizlive.status]
  - "A quiz app for sales-team training. Players join by PIN, with no account. Questions, the
    remaining time and the leaderboard reach every screen in real time." [quizlive-what]
  - "The 2023 prototype, built with a partner, polled the server every second. The 2026 rebuild
    replaced polling with WebSockets." [quizlive-origin, quizlive-rebuild]
  - Stack: render `projects.quizlive.stack` as a plain list. [projects.quizlive.stack]
  - Link: "Read the case study" → `/work/quizlive` [ui]
- Second row, shorter than the first:
  - Name: "CS50 final projects" [education-cs50-final-projects] · status: "Coursework"
    [education-cs50-final-projects]
  - "Final projects from three Harvard CS50 courses: a car marketplace in Flask, a Python
    command-line tool with tests and PDF export, and a Django chatbot on the OpenAI API."
    [education-cs50-final-projects, education-cs50x, education-cs50p, education-cs50w]
  - Link: "Read about the courses" → `/work/cs50` [ui]
  - Link: "See the code" → `{cs50_repo_url}`, only when the repository is public (D8). [ui]
  - The course names and years are not repeated here: Background lists them, with certificate
    links.

## 4. How I work

- `<h2>`: "How I work" [ui]
- The process first, then the career. One habit per sentence.
- "I build this site with Claude Code, an AI coding assistant, and I approve each plan before work
  starts." [skills-ai-assisted-workflow]
- "On this site, automated checks run before every commit." [skills-ai-assisted-workflow]
- "After the initial setup, changes to this site go through short-lived branches and pull
  requests." [skills-pr-workflow]
- "Every pull request on this site runs a CI pipeline: lint, strict type checks, security scans,
  and tests with a coverage gate." [skills-ci-pipeline]
- "This site's non-obvious decisions are recorded as ADRs." [skills-ai-assisted-workflow]
- Every process sentence names this site, so no reader takes it to describe QuizLive, which has
  no automated test suite yet.
- "At Electrolux Group, I manage the new-product development lifecycle." [career-electrolux-scope]
- "I coordinate engineering changes across multiple plants with Manufacturing, Quality, Purchasing
  and Design." [career-electrolux-scope]
- "At Volvo Group, I worked with teams in Sweden and Mexico." [career-volvo]
- Link: "How this site is built" → `/about#how-this-site-is-built` [ui]

## 5. Background

- `<h2>`: "Background" [ui]
- Two separate lines: the mechanical career, then software. "Since 2011" belongs to the first line
  only and never sits in the software line.
- "Mechanical product development since 2011: X1 Tecnologias (2011–2012), Volvo Group (2012–2014),
  Electrolux Group (since 2016)." [career-product-development-since-2011, career-x1-internship,
  career-volvo, career-electrolux]
- "Software: CS50x (2022) → CS50P (2023) → CS50W (2023) → QuizLive rebuilt (2026)."
  [education-cs50x, education-cs50p, education-cs50w, quizlive-rebuild]
  - Each course name links to its certificate (the `evidence.ref` URL of its fact); "QuizLive
    rebuilt" links to `/work/quizlive`. Years render from the facts. [ui]
- Link: "More about me" → `/about` [ui]

## 6. Work with me

- `<h2>`: "Work with me" [ui]
- "I am available for remote contract work in Python and Django." [profile.availability, profile.headline]
- "Tell me about the project, the stack, and the hours you need." [ui]
- Actions: "Email me" → `mailto:{contact_email}` · "Book a call" → `{booking_url}` · "Download my
  résumé (PDF)" → `/resume.pdf` [ui]

## 7. Footer

- "© {current_year} Antony Wilms" [profile.name]
- "How this site is built" → `/about#how-this-site-is-built` [ui]
- "Source code" → `{repo_url}` — renders only when the repository is public (D8). [ui]
- "Last deploy: {deploy_date}" — from the build artifact, never typed. [ui]

## Synthetic replay content (invented — not real QuizLive data)

Everything in this section is fictional. It drives the scripted replay on Home and on
`/work/quizlive`. The points are invented display values; they do not describe QuizLive's scoring
rules. The questions are about web development, so a reader who does not write code can follow
them, and each has exactly one right option.

- Game PIN shown on the host screen: "PIN 000 000" (an obviously fake PIN)
- Timer per question: 20 s
- Players: Ines, Tomas, Priya, Kofi, Lena
- The player pane follows Kofi, so it shows one right answer and two wrong ones. His choices:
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
| Kofi | ✓ | ✗ | ✗ |
| Lena | — | ✓ | ✗ |

Leaderboard after each question (invented points; a faster right answer earns more):

| After | 1st | 2nd | 3rd | 4th | 5th |
| --- | --- | --- | --- | --- | --- |
| Q1 | Priya 900 | Tomas 850 | Kofi 700 | Ines 0 | Lena 0 |
| Q2 | Priya 1,750 | Tomas 850 | Ines 800 | Kofi 700 | Lena 650 |
| Q3 | Priya 2,600 | Tomas 1,650 | Ines 1,550 | Kofi 700 | Lena 650 |

"What the server sent" log, one cycle per question (shown on `/work/quizlive` and in the Home
panel, beside the host from 1152 px and below it on narrower screens; plain words, not QuizLive's
message format):

1. "Question 1 sent to 5 players — 4 options, no correct answer"
2. "Timer started on the server — 20 s"
3. "Answer from Priya received — scored on the server" (one line per player who answers)
4. "Time is up"
5. "Reveal sent — correct answer: Django"
6. "Leaderboard sent"

Log caption: "A simplified log of the messages in this replay." [ui]
