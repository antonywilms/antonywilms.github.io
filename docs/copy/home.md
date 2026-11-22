# Home (`/`) — V.3 script, V.6 round 2

V.3 script for the home page (plan section 7.2), revised in V.6 copy round 2 (2026-11-18). Text in
quotes renders exactly as written. Fact ids are in brackets; `[ui]` marks interface text that makes
no claim. "Render verbatim" means the page reads the text from `content/facts.yaml`; do not retype
it. Placeholders in braces are filled by the server.

## Head

- `<title>`: "Antony Wilms · Python/Django developer" [profile.name, profile.headline]
- Meta description: "Python/Django developer building real-time web apps. Remote contract work,
  up to {weekly_hours} hours a week." [profile.headline, profile.availability]
  - `{weekly_hours}` is read from `profile.availability` when the page renders; it is never
    typed (ADR-0009). The clock hours are not on Home: they are on Contact (plan decision D11).

## 0. Header

- Skip link: "Skip to content" [ui]
- Wordmark (link to `/`): "Antony Wilms" [profile.name]
- Navigation: "Work" · "About" · "Résumé" · "Contact" [ui]

## 1. Hero

- Portrait photo, beside the name: empty alt text (`alt=""`). The `<h1>` right after it already
  says the name, so a screen reader does not read it twice. [ui]
- `<h1>`: "Antony Wilms" [profile.name]
- Headline: render `profile.headline` verbatim (variant A). Variants B and C (plan 7.4) appear only
  in the prototype toolbar until Antony approves one. [profile.headline]
- Bridge to the replay, right under the headline, one line at 390 px: "Watch a simulated game
  below." [ui]
- Offer, first item of the availability line: "Remote contract work" [profile.availability]
- Availability line, after the offer: "up to {weekly_hours} h a week" [profile.availability]
  - `{weekly_hours}` is read from `profile.availability` when the page renders (ADR-0009).
  - No clock hours and no time-zone conversion on Home (plan decision D11, revised on
    2026-11-21): the clock hours, Saturday included, are on Contact. No "part-time" wording:
    the weekly hours already say it.
- Primary action: "Email me" → `mailto:{contact_email}` [ui]
- Secondary action: "Book a call" → `{booking_url}` [ui]
- Text links: "GitHub" → `{github_url}` · "LinkedIn" → `{linkedin_url}` [ui]
- Location, after the actions: "{location} ({utc_offset}) · English: full professional
  proficiency" [profile.location, profile.availability, skills-language-english]
  - `{location}` is `profile.location` and `{utc_offset}` is read from `profile.availability`
    and checked against `profile.timezone` when the page renders: "Curitiba, Brazil (UTC-3)".

## 2. Proof panel (QuizLive replay)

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
