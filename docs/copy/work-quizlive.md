# QuizLive case study (`/work/quizlive/`) — V.3 script, V.6 round 2, V.7 item 7c

V.3 script for the QuizLive case study (plan section 7.3), revised in V.6 copy round 2
(2026-11-18) and for the page's build in V.7 item 7c (2026-11-30). Same conventions as `home.md`:
fact ids in brackets, `[ui]` for interface text, "render verbatim" means the page reads the fact's
text. The copy is `content/copy/work-quizlive.yaml`; a test checks that every sentence there is
quoted here word for word.

Revisions in item 7c (Antony, 2026-11-30):

- D2: "This site is server-rendered Django too" predates the static build (ADR-0008).
- D3: "How this site is built" pointed to an About page that Home absorbed (ADR-0010); it now
  links to this site's repository, and only when the repository is public.
- D4: the architecture figure is the static drawing; the four-state interactive version is a
  future item.
- D6: the replay is Home's, with its numbered legend, as redesigned in V.7 item 6a; the "What the
  server sent" log it replaced is gone.
- Citations the copy layer can check: a project backs only its name and status
  (`projects.quizlive` for a sentence about the project as a whole).
- QuizLive's tests (Antony, 2026-12-01): the limits, how it was built and what is next follow
  the tests QuizLive gained in November (step 13d of its plan).
- Review of item 7c (Antony, 2026-12-01): the "No React" decision is withdrawn. No approved fact
  states what QuizLive's front end is built with, and the page does not need the claim. Each
  decision's heading now cites the fact it sums up, so withdrawing that fact withdraws the
  heading with it.

## Head

- `<title>`: "QuizLive case study · Antony Wilms" [profile.name]
- Meta description: "QuizLive is a real-time quiz app for sales-team training, rebuilt in 2026 on
  Django Channels and WebSockets." [quizlive-what, quizlive-rebuild], then the project's status,
  verbatim, and a full stop [projects.quizlive.status] ("In development."), so the description
  changes with the status.

## 0. Title and status line

- Breadcrumb: "Work" → "QuizLive" [ui]. "Work" goes to `/#work` when Home draws its Work section,
  else to `/`.
- `<h1>`: "QuizLive" [projects.quizlive.name, verbatim]
- Subtitle: "A real-time quiz app for sales-team training." [quizlive-what]
- Status line (first thing under the subtitle): "Status:" [ui], then the project's status, verbatim
  [projects.quizlive.status], then "The first version (2023) was a prototype built with a partner.
  It was never put into use." [quizlive-origin]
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
- "The 2026 rebuild is my own project, built without the 2023 partner. I build it in small steps. The project's planning file and commit messages
  record the steps and the reasons for the main decisions." [quizlive-role]

## 3. The replay

- `<h2>`: "A game, step by step" [ui]
- Then Home's QuizLive legend and replay, the same partial with the same copy (`home.md`,
  section 3, and "Synthetic replay content"): the stage caption, the "Replay" label, the numbered
  legend (join by PIN, every screen in sync, the server owns the game) with its markers on the
  stage, the host screen and Alex's phone, the controls and the screen-reader summary.
- No caption under the replay: the stage says it is a replay, and "Limits and status" says what
  the replay is and is not, once.
- Without JavaScript: the final state renders on the server.

## 4. Architecture

- `<h2>`: "Architecture" [ui]
- **Figure 1** (static SVG, no script): the five numbers and the connections between them. The
  five parts are an HTML list beside the drawing at every width, each a bold lead and the rest:
  1. "Host browser" — "shows each question, the countdown and the leaderboard" [quizlive-what]
  2. "Player browsers" — "join by PIN, no account; send answers" [quizlive-what]
  3. "WebSockets" — "carry every update in real time" [quizlive-what, quizlive-rebuild]
  4. "Django Channels server" — "runs the timer, scores each answer, holds the correct answer
     until the reveal" [quizlive-rebuild, quizlive-server-authority]
  5. "PostgreSQL" — "holds the state of a running game" [quizlive-state-in-postgres]
  - Each part reads as one sentence, the lead its subject (as Home's legend does).
- Figure caption: "Figure 1. How a QuizLive game moves between the browsers and the server."
  [ui]
- The drawing's name: "QuizLive architecture diagram" [ui]
- The drawing's description (its alt text): "Diagram with five numbered parts. 1, the host
  browser, and 2, the player browsers, connect over 3, WebSockets, to 4, a Django Channels server.
  The server runs the timer, scores each answer and holds the correct answer until the reveal. 5,
  a PostgreSQL database, sits behind the server." [quizlive-what, quizlive-rebuild,
  quizlive-server-authority, quizlive-state-in-postgres]

## 5. Decisions and trade-offs

- `<h2>`: "Decisions and trade-offs" [ui]

### The server owns the game

[quizlive-server-authority]

- "The server runs the timer and scores each answer." [quizlive-server-authority]
- "It never sends the correct answer to players' browsers before the reveal." [quizlive-server-authority]
- "The cost: the countdown in the browser is display only. The server measures each answer's time
  on its own clock. It sends the remaining time with the question, so a reloaded page shows the
  right countdown. It waits half a second after the limit before it closes the round."
  [quizlive-tradeoff-server-authority]

### WebSockets instead of polling

[quizlive-rebuild]

- "In the 2023 prototype, every browser asked the server for news once a second." [quizlive-origin]
- "The 2026 rebuild replaced polling with WebSockets on Django Channels. The connection stays open,
  and the server sends each change when it happens." [quizlive-rebuild, quizlive-what]
- "The cost: an ASGI server (Daphne), a channel layer between connections, and reconnection code
  in the browser. Development uses the in-memory channel layer. The Redis layer is configured for
  production and has not yet run in a deployment." [quizlive-tradeoff-websockets]

### Game state in PostgreSQL, not Redis

[quizlive-state-in-postgres]

- "The state of a running game lives in PostgreSQL, not in Redis. In the 2023 prototype, every
  browser polled the server once a second and each poll read the database, even when nothing had
  changed. With WebSockets, the server uses the database when something happens, mostly when an
  answer arrives, and there is no second copy of the state to keep in sync."
  [quizlive-state-in-postgres]
- "Redis is configured only as the production channel layer, which carries messages between
  connections." [quizlive-state-in-postgres]

## 6. Limits and status

- `<h2>`: "Limits and status" [ui]
- "QuizLive is not deployed yet, and its tests do not run in CI yet." [quizlive-how-built]
- "The replay on this page is scripted, with invented players, and it does not connect to a
  QuizLive server. It is not a live demo." [ui]
- "Its screens are redrawn for this page and are not QuizLive's own interface." [ui]

## 7. How it was built

- `<h2>`: "How it was built" [ui]
- "Stack:" [ui] then the project's `stack` as a plain list, from the visible project.
- "Rebuilt from scratch in 2026." [quizlive-rebuild]
- "99 automated tests cover scoring, game rules, server authority and the WebSocket consumer.
  Tests for the screens and permissions are still to come. The deployment configuration is
  written. It runs Django's deployment check locally with no errors and two warnings left on
  purpose." [quizlive-how-built] The count is a dated run of QuizLive's suite (the fact's
  evidence): re-measure it whenever QuizLive's tests change.
- "Writing the WebSocket tests found a bug: when time ran out, the server could cancel its own
  reveal, so with Redis no screen could get the round's result. The fix came with a regression
  test that reproduces Redis's timing." [quizlive-tests-timer-bug]
- AI assistance on QuizLive is stated in "My role" [quizlive-role]. The approved
  `skills-ai-assisted-workflow` fact covers this site only and must not be used here.
- Link: "How this site is built" (`shared.how_built`) → this site's repository, only when the
  repository is public (D3). [ui]

## 8. What's next

- `<h2>`: "What's next" [ui]
- "Next in the plan: tests for the screens and permissions and a CI run, then sign-in with a
  social account and email confirmation, then the first deployment." [quizlive-next]

## 9. Links

- "Email me" (`shared.email_me`) → `mailto:{contact_email}`, when the address is set [ui]
- "GitHub profile" (`shared.github_profile`) → the GitHub profile, when it is set [ui]
- "View the code" → the QuizLive repository (`SITE_LINKS["quizlive_repo"]`), only when that
  repository is public, independently of this site's repository. [ui]
- "Back to Work" → `/#work` when Home draws its Work section, else `/` [ui]
