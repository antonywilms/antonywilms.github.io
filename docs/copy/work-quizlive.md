# QuizLive case study (`/work/quizlive`) — V.3 script

V.3 script for the QuizLive case study (plan section 7.3). Same conventions as `home.md`: fact ids
in brackets, `[ui]` for interface text, "render verbatim" means the page reads the fact's text.
Blocks marked **Pending** render nothing until the named draft fact is approved.

## Head

- `<title>`: "QuizLive case study · Antony Wilms" [profile.name]
- Meta description: "QuizLive is a live quiz app for sales-team training, rebuilt in 2026 on Django
  Channels and WebSockets. In development." [quizlive-what, quizlive-rebuild,
  projects.quizlive.status]

## 0. Title and status line

- Breadcrumb: "Work" → "QuizLive" [ui]
- `<h1>`: "QuizLive" [projects.quizlive.name]
- Subtitle: "A live quiz app for sales-team training." [quizlive-what]
- Status line (first thing under the subtitle): "Status: in development. The first version (2023)
  was a prototype built with a partner. It was never put into use." [projects.quizlive.status,
  quizlive-origin]

## 1. The problem

- `<h2>`: "The problem" [ui]
- "Hosts build quizzes. Players join by PIN, without an account." [quizlive-what]
- "The questions, the timer and the leaderboard must update in real time for every player."
  [quizlive-what]

## 2. My role

- `<h2>`: "My role" [ui]
- "The first version, in 2023, was a prototype for a construction company's sales team. I built it
  together with a partner, and we both worked across the whole app." [quizlive-origin]
- **Pending `quizlive-role`:** one sentence on Antony's role in the 2026 rebuild. Nothing renders
  here about the rebuild until that fact is approved.

## 3. The replay

- `<h2>`: "A game, step by step" [ui]
- State label: "Simulated replay · synthetic players" [ui]
- Two clients side by side, each with a visible label:
  - "Host screen" — question, timer, number of answers, leaderboard [ui]
  - "Player screen · Priya" — the four options, then her result [ui]
- Beside them, the log titled "What the server sent", in plain words (script in `home.md`,
  section "Synthetic replay content"). [ui]
- Log caption: "A simplified log of the messages in this replay. The correct answer appears only at
  the reveal." [quizlive-server-authority]
- Controls: "Pause replay" / "Play replay" / "Step forward" [ui]
- Caption under the replay: "This replay is scripted. It does not connect to a QuizLive server. The
  players, questions and points are invented." [ui]
- Without JavaScript: the final state of all three panes renders on the server, with the full log.

## 4. Architecture

- `<h2>`: "Architecture" [ui]
- **Figure 1** (static SVG, renders first, no script needed). Numbered callouts:
  1. "Host browser — shows each question, the timer and the leaderboard" [quizlive-what]
  2. "Player browsers — join by PIN, no account; send answers" [quizlive-what]
  3. "WebSockets — carry every update in real time" [quizlive-what, quizlive-rebuild]
  4. "Django Channels server — runs the timer, scores each answer, holds the correct answer until
     the reveal" [quizlive-rebuild, quizlive-server-authority]
  5. "PostgreSQL — the database" [projects.quizlive.stack]
- Figure caption: "Figure 1. How a QuizLive game moves between the browsers and the server."
  [ui]
- Alt text: "Diagram with five numbered parts. 1, the host browser, and 2, the player browsers,
  connect over 3, WebSockets, to 4, a Django Channels server. The server runs the timer, scores
  each answer and holds the correct answer until the reveal. 5, a PostgreSQL database, sits behind
  the server." [quizlive-what, quizlive-rebuild, quizlive-server-authority,
  projects.quizlive.stack]
- Interactive enhancement (optional, after the static figure): four states, each with this text
  alternative:
  1. "Question sent. The server sends the question and its options to the players' browsers. The
     correct answer is not in that message." [quizlive-server-authority]
  2. "Answers arrive. Each player's answer goes to the server, which scores it." [quizlive-server-authority]
  3. "Time is up. The server's timer ends the question." [quizlive-server-authority]
  4. "Reveal. The server sends the correct answer and the new leaderboard." [quizlive-server-authority,
     quizlive-what]

## 5. Decisions and trade-offs

- `<h2>`: "Decisions and trade-offs" [ui]

### The server owns the game

- "The server runs the timer and scores each answer." [quizlive-server-authority]
- "It never sends the correct answer to players' browsers before the reveal." [quizlive-server-authority]
- "So nothing a player's browser receives contains the answer before the reveal." [quizlive-server-authority]
- **Pending `quizlive-tradeoff-server-authority`:** the trade-off, in one or two sentences.

### WebSockets instead of polling

- "In the 2023 prototype, every browser asked the server for news once a second." [quizlive-origin]
- "The 2026 rebuild replaced polling with WebSockets on Django Channels. The connection stays open,
  and the server sends each change when it happens." [quizlive-rebuild, quizlive-what]
- **Pending `quizlive-tradeoff-websockets`:** the trade-off, in one or two sentences.

### Server-rendered pages, no React

- "QuizLive's pages use HTMX, Alpine.js and JavaScript." [projects.quizlive.stack]
- "This site makes the same choice: server-rendered Django with HTMX and Alpine.js." [skills-frontend, ADR-0001]
  Link: "Read ADR-0001" → `docs/adr/0001-django-htmx-monolith.md` in this site's repository (only
  when the repository is public, D8). [ui]

## 6. Limits and status

- `<h2>`: "Limits and status" [ui]
- "QuizLive is in development." [projects.quizlive.status]
- "The 2023 prototype was never put into use." [quizlive-origin]
- "The replay on this page is scripted, with invented players. It is not a live demo." [ui]

## 7. How it was built

- `<h2>`: "How it was built" [ui]
- "Stack:" then render `projects.quizlive.stack` as a plain list. [projects.quizlive.stack]
- "Rebuilt from scratch in 2026." [quizlive-rebuild]
- **Pending `quizlive-how-built`:** tools, AI assistance and tests for QuizLive. The approved
  `skills-ai-assisted-workflow` fact covers this site only and must not be used here.
- Link: "How this site is built" → `/about#how-this-site-is-built` [ui]

## 8. What's next

- **Pending `quizlive-next`:** omit this block until a fact exists.

## 9. Links

- "Email me" → `mailto:{contact_email}` [ui]
- "View the code" → `{quizlive_repo_url}` — renders only when the QuizLive repository is public
  (D8). [ui]
- "Back to Work" → `/#work` [ui]
