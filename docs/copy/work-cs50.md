# CS50 courses (`/work/cs50`) — V.6 round 2 script

Written in V.6 copy round 2 (2026-11-18). Same conventions as `home.md`: fact ids in brackets,
`[ui]` for interface text, "render verbatim" means the page reads the fact's text. A short page,
linked from the second Work row on Home.

Rules for this page:

- Only the approved CS50 facts. The counts (problem sets, labs, projects) are the ones the facts
  state.
- No problem-set solution is published, described or linked, here or in any repository the page
  links to.
- Each course links to its certificate: the `evidence.ref` URL of its fact, with the link text
  "Certificate". Years render from the facts.
- The page says "coursework" and "course"; never "client", "commercial", "production" or
  "shipped".

## Head

- `<title>`: "CS50 courses · Antony Wilms" [profile.name]
- Meta description: "Three Harvard CS50 courses, from 2022 to 2023, with their certificates and
  final projects." [education-cs50x, education-cs50p, education-cs50w,
  education-cs50-final-projects]

## 0. Title and status line

- Breadcrumb: "Work" → "CS50 courses" [ui]
- `<h1>`: "CS50 courses" [ui]
- Status line: "Coursework: three Harvard CS50 courses, from 2022 to 2023, each with a
  certificate." [education-cs50x, education-cs50p, education-cs50w]

## 1. The courses

- `<h2>`: "The courses" [ui]
- Dated list, one course per item, each followed by its "Certificate" link [ui]:
  - "2022 · Harvard CS50x — Introduction to Computer Science: ten problem sets, eight labs and a
    final project." [education-cs50x]
  - "2023 · Harvard CS50P — Introduction to Programming with Python: nine problem sets and a final
    project." [education-cs50p]
  - "2023 · Harvard CS50W — Web Programming with Python and JavaScript: six projects, ending with a
    Django capstone." [education-cs50w]

## 2. Final projects

- `<h2>`: "Final projects" [ui]
- One item per course, in course order [education-cs50-final-projects]:
  - "CS50x: a car marketplace in Flask."
  - "CS50P: a Python command-line tool with tests and PDF export."
  - "CS50W: a Django chatbot on the OpenAI API. It was my first OpenAI API integration, in 2023."
    [education-cs50-final-projects, skills-ai]
- Not written until a fact backs it: what any project does beyond the words of
  `education-cs50-final-projects`.
- Link: "See the code" → `{cs50_repo_url}`, only when the repository is public (D8). [ui]

## 3. Links

- "Read the QuizLive case study" → `/work/quizlive` [ui]
- "Email me" → `mailto:{contact_email}` [ui]
- "Back to Work" → `/#work` [ui]
