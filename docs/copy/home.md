# Home (`/`) — V.3 script

V.3 script for the home page (plan section 7.2). Text in quotes renders exactly as written. Fact ids
are in brackets; `[ui]` marks interface text that makes no claim. "Render verbatim" means the page
reads the text from `content/facts.yaml`; do not retype it. Placeholders in braces are filled by
the server.

## Head

- `<title>`: "Antony Wilms · Python/Django developer" [profile.name, profile.headline]
- Meta description: "Python/Django developer building real-time web apps. Remote contract work,
  Monday to Friday, 18:00–00:00 Brasília time, up to 20 hours a week." [profile.headline,
  profile.availability]

## 0. Header

- Skip link: "Skip to content" [ui]
- Wordmark (link to `/`): "Antony Wilms" [profile.name]
- Navigation: "Work" · "About" · "Résumé" · "Contact" [ui]

## 1. Hero

- `<h1>`: "Antony Wilms" [profile.name]
- Headline: render `profile.headline` verbatim (variant A). Variants B and C (plan 7.4) appear only
  in the prototype toolbar until Antony approves one. [profile.headline]
- Location: "Curitiba, Brazil · Remote contract work" [profile.location, profile.availability]
- Availability line (server-rendered; US hours computed for today's date with `zoneinfo`):
  "Mon–Fri, 18:00–00:00 Brasília (UTC-3) · today {us_eastern_hours} ET / {us_pacific_hours} PT ·
  up to 20 h a week" [profile.availability]
  - Example in US winter: "today 4–10 pm ET / 1–7 pm PT". In US summer: "today 5–11 pm ET / 2–8 pm
    PT". [profile.availability]
- Primary action: "Email me" → `mailto:{contact_email}` [ui]
- Secondary action: "Book a call" → `{booking_url}` [ui]
- Text links: "GitHub" → `{github_url}` · "LinkedIn" → `{linkedin_url}` [ui]

## 2. Proof panel (QuizLive replay)

- State label, level with the headline: "Simulated replay · synthetic players" [ui]
- Panel heading: "QuizLive — a live quiz app" [quizlive-what]
- Panel content: question, timer, answers arriving, leaderboard — from the synthetic script below.
- Controls: "Pause replay" / "Play replay" [ui]
- Caption: "A scripted replay of a QuizLive game. The players, questions and points are invented." [ui]
  "In QuizLive, the server runs the timer and scores each answer. It never sends the correct answer
  to a player's browser before the reveal." [quizlive-server-authority]
- Action: "Read how it works" → `/work/quizlive` [ui]
- Without JavaScript and under reduced motion: the final state (question 3 revealed, final
  leaderboard) renders on the server, with the same label and caption.
- Text alternative for screen readers (visually hidden): "Replay of a three-question geography
  quiz with five invented players. Final leaderboard: Priya first, Tomas second, Ines third." [ui]

## 3. Work

- `<h2>`: "Work" [ui]
- One feature row (not a card grid):
  - Name: "QuizLive" · status: "In development" [projects.quizlive.status]
  - "A live quiz app for sales-team training. Players join by PIN, with no account. Questions,
    the remaining time and the leaderboard reach every screen in real time." [quizlive-what]
  - "The 2023 prototype, built with a partner, polled the server every second. The 2026 rebuild
    replaced polling with WebSockets." [quizlive-origin, quizlive-rebuild]
  - Stack: render `projects.quizlive.stack` as a plain list. [projects.quizlive.stack]
  - Link: "Read the case study" → `/work/quizlive` [ui]

## 4. How I work

- `<h2>`: "How I work" [ui]
- "At Electrolux Group, I manage the new-product development lifecycle." [career-electrolux-scope]
- "I coordinate engineering changes across multiple plants with Manufacturing, Quality, Purchasing
  and Design." [career-electrolux-scope]
- "At Volvo Group, I worked with teams in Sweden and Mexico." [career-volvo]
- "I build this site with Claude Code, an AI coding assistant, and I approve each plan before work
  starts." [skills-ai-assisted-workflow]
- "Non-obvious decisions are recorded as ADRs." [skills-ai-assisted-workflow]
- "Automated checks run before every commit." [skills-ai-assisted-workflow]
- "After the initial setup, changes to this site go through short-lived branches and pull
  requests." [skills-pr-workflow]
- "Every pull request runs a CI pipeline: lint, strict type checks, security scans, and tests with
  a coverage gate." [skills-ci-pipeline]
- Link: "How this site is built" → `/about#how-this-site-is-built` [ui]

## 5. Background

- `<h2>`: "Background" [ui]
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
- Availability line: same pattern as the hero. [profile.availability]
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
rules.

- Quiz title: "Geography warm-up (sample)"
- Game PIN shown on the host screen: "PIN 000 000" (an obviously fake PIN)
- Timer per question: 20 s
- Players: Ines, Tomas, Priya, Kofi, Lena

| # | Question | Options (correct in bold) |
| --- | --- | --- |
| 1 | "What is the capital of Canada?" | Toronto · **Ottawa** · Vancouver · Montreal |
| 2 | "Which river is the longest in South America?" | Paraná · Orinoco · **Amazon** · São Francisco |
| 3 | "Which ocean lies between Africa and Australia?" | Atlantic · **Indian** · Pacific · Arctic |

Answers (✓ correct, ✗ wrong, — no answer):

| Player | Q1 | Q2 | Q3 |
| --- | --- | --- | --- |
| Priya | ✓ | ✓ | ✓ |
| Tomas | ✓ | ✗ | ✓ |
| Ines | ✗ | ✓ | ✓ |
| Kofi | ✓ | ✗ | ✗ |
| Lena | — | ✓ | ✗ |

Leaderboard after each question (invented points):

| After | 1st | 2nd | 3rd | 4th | 5th |
| --- | --- | --- | --- | --- | --- |
| Q1 | Priya 900 | Tomas 850 | Kofi 700 | Ines 0 | Lena 0 |
| Q2 | Priya 1,750 | Tomas 850 | Ines 800 | Kofi 700 | Lena 650 |
| Q3 | Priya 2,600 | Tomas 1,650 | Ines 1,550 | Kofi 700 | Lena 650 |

"What the server sent" log, one cycle per question (shown on `/work/quizlive`; plain words, not
QuizLive's message format):

1. "Question 1 sent to 5 players — 4 options, no correct answer"
2. "Timer started on the server — 20 s"
3. "Answer from Priya received — scored on the server" (one line per player who answers)
4. "Time is up"
5. "Reveal sent — correct answer: Ottawa"
6. "Leaderboard sent"

Log caption: "A simplified log of the messages in this replay. The correct answer appears only at
the reveal." [quizlive-server-authority]
