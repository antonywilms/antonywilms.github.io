# QuizLive case study (`/work/quizlive`) — V.3 script, V.6 round 2

V.3 script for the QuizLive case study (plan section 7.3), revised in V.6 copy round 2
(2026-11-18). Same conventions as `home.md`: fact ids in brackets, `[ui]` for interface text,
"render verbatim" means the page reads the fact's text.

## Head

- `<title>`: "QuizLive case study · Antony Wilms" [profile.name]
- Meta description: "QuizLive is a real-time quiz app for sales-team training, rebuilt in 2026 on
  Django Channels and WebSockets. In development." [quizlive-what, quizlive-rebuild,
  projects.quizlive.status]

## 0. Title and status line

- Breadcrumb: "Work" → "QuizLive" [ui]
- `<h1>`: "QuizLive" [projects.quizlive.name]
- Subtitle: "A real-time quiz app for sales-team training." [quizlive-what]
- Status line (first thing under the subtitle): "Status: in development. The first version (2023)
  was a prototype built with a partner. It was never put into use." [projects.quizlive.status,
  quizlive-origin]
  - This is the one place the page says "in development" and "never put into use". "Limits and
    status" does not repeat them.

## 1. The problem

- `<h2>`: "The problem" [ui]
- "Hosts build quizzes. Players join by PIN, without an account." [quizlive-what]
- "The questions, the remaining time and the leaderboard must reach every screen in real time."
  [quizlive-what]

## 2. My role

- `<h2>`: "My role" [ui]
- "The first version, in 2023, was a prototype for a construction company's sales team. I built it
  together with a partner, and we both worked across the whole app." [quizlive-origin]
- "The 2026 rebuild is my own project, built without the 2023 partner. I build it with Claude
  Code, an AI coding assistant, in small steps. The project's planning file and commit messages
  record the steps and the reasons for the main decisions." [quizlive-role]

## 3. The replay

- `<h2>`: "A game, step by step" [ui]
- State label: "Simulated replay · synthetic players" [ui]
- Two clients side by side, each with a visible label:
  - "Host · laptop" — question, timer, number of answers, leaderboard [ui]
  - "Player · Kofi's phone" — the four options, then his result [ui]
- Beside them, the log titled "What the server sent", in plain words (script in `home.md`,
  section "Synthetic replay content"). [ui]
- Log caption: "A simplified log of the messages in this replay." [ui]
- Controls: "Pause replay" / "Play replay" / "Step forward" [ui]
- No caption under the replay: the state label says it is simulated, and "Limits and status" says
  what the replay is and is not, once.
- Without JavaScript: the final state of all three panes renders on the server, with the full log.

## 4. Architecture

- `<h2>`: "Architecture" [ui]
- **Figure 1** (static SVG, renders first, no script needed). Numbered callouts:
  1. "Host browser — shows each question, the countdown and the leaderboard" [quizlive-what]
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
- "The cost: the countdown in the browser is display only. The server measures each answer's time
  on its own clock. It sends the remaining time with the question, so a reloaded page shows the
  right countdown. It waits half a second after the limit before it closes the round."
  [quizlive-tradeoff-server-authority]

### WebSockets instead of polling

- "In the 2023 prototype, every browser asked the server for news once a second." [quizlive-origin]
- "The 2026 rebuild replaced polling with WebSockets on Django Channels. The connection stays open,
  and the server sends each change when it happens." [quizlive-rebuild, quizlive-what]
- "The cost: an ASGI server (Daphne), a channel layer between connections, and reconnection code
  in the browser. Development uses the in-memory channel layer. The Redis layer is configured for
  production and has not yet run in a deployment." [quizlive-tradeoff-websockets]

### Game state in PostgreSQL, not Redis

- "The state of a running game lives in PostgreSQL, not in Redis. In the 2023 prototype, every
  browser polled the server once a second and each poll read the database, even when nothing had
  changed. With WebSockets, the server uses the database when something happens, mostly when an
  answer arrives, and there is no second copy of the state to keep in sync."
  [quizlive-state-in-postgres]
- "Redis is configured only as the production channel layer, which carries messages between
  connections." [quizlive-state-in-postgres]

### No React

- "QuizLive's front end is JavaScript, Tailwind CSS and DaisyUI on Django pages."
  [projects.quizlive.stack]
- "This site is server-rendered Django too." [ADR-0001, this repository] Once this site ships an interaction
  built with them, the sentence becomes "This site is server-rendered Django too, with HTMX and
  Alpine.js." [ADR-0001] QuizLive uses neither, and this site uses neither yet, so the longer
  sentence must not render before that.
- "The cost, recorded in ADR-0001: the quality of each interaction on this site depends on careful
  front-end work — progressive enhancement, keyboard support and designed states." [ADR-0001,
  "Consequences"]
  Link: "Read ADR-0001" → `docs/adr/0001-django-htmx-monolith.md` in this site's repository (only
  when the repository is public, D8). [ui]

## 6. Limits and status

- `<h2>`: "Limits and status" [ui]
- "QuizLive is not deployed, and it has no automated test suite yet." [quizlive-how-built]
- "The replay on this page is scripted, with invented players, and it does not connect to a
  QuizLive server. It is not a live demo." [ui]
- "Its screens are redrawn for this page and are not QuizLive's own interface."
  [projects.quizlive.stack]

## 7. How it was built

- `<h2>`: "How it was built" [ui]
- "Stack:" then render `projects.quizlive.stack` as a plain list. [projects.quizlive.stack]
- "Rebuilt from scratch in 2026." [quizlive-rebuild]
- "Most steps record, in the planning file or the commit message, the checks used to verify them.
  Those checks are not kept as a test suite. The deployment configuration is written. It runs
  Django's deployment check locally with no errors and two warnings left on purpose."
  [quizlive-how-built]
- AI assistance on QuizLive is stated in "My role" [quizlive-role]. The approved
  `skills-ai-assisted-workflow` fact covers this site only and must not be used here.
- Link: "How this site is built" → `/about#how-this-site-is-built` [ui]

## 8. What's next

- `<h2>`: "What's next" [ui]
- "Next in the plan: sign-in with a social account and email confirmation, then the first
  deployment." [quizlive-next]

## 9. Links

- "Email me" → `mailto:{contact_email}` [ui]
- "View the code" → `{quizlive_repo_url}` — renders only when the QuizLive repository is public
  (D8). [ui]
- "Back to Work" → `/#work` [ui]
