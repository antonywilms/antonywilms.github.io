# Résumé (`/resume` and `/resume.pdf`) — V.3 script

V.3 script for the résumé (plan section 7.1). The HTML page and the PDF render from the same facts.
Same conventions as `home.md`. No photo (D3). Spanish and German appear here only (D9).

## Head (HTML page)

- `<title>`: "Résumé · Antony Wilms" [profile.name]
- Meta description: "Résumé of Antony Wilms, Python/Django developer. Skills, projects, career,
  education and languages." [profile.name, profile.headline]
- Action at the top of the HTML page: "Download PDF" → `/resume.pdf` [ui]

## 0. Header

- "Antony Wilms" [profile.name]
- Render verbatim: `profile.headline`. [profile.headline]
- "Curitiba, Brazil · {contact_email} · {site_url} · {github_url} · {linkedin_url}"
  [profile.location; the rest ui]

## 1. Availability

- Render verbatim: `profile.availability`. [profile.availability]
- HTML page: "Today: {us_eastern_hours} ET / {us_pacific_hours} PT." — server-rendered for the
  current date. [profile.availability]
- PDF (static, both US seasons): "In US time: 4–10 pm EST / 1–7 pm PST in US winter; 5–11 pm EDT /
  2–8 pm PDT in US summer." [profile.availability]

## 2. Skills

Order follows what job postings ask for (plan 11.5). No years per skill, no ratings.

- "Back end: Python, Django, PostgreSQL, SQLite, Django Channels (WebSockets); Flask (CS50
  coursework)." [skills-backend]
- "Testing and tooling: pytest, Git, GitHub, GitHub Actions (CI on this portfolio)." [skills-tooling,
  skills-ci-pipeline]
- "Front end: HTML, CSS, JavaScript, Tailwind CSS, Alpine.js." [skills-frontend] HTMX is added
  only when `skills-frontend` names it again.
- "AI: OpenAI API integration, first in a Django chatbot (CS50W, 2023). Builds this portfolio with
  Claude Code, an AI coding assistant." [skills-ai, skills-ai-assisted-workflow]

## 3. Projects

### QuizLive · in development

[projects.quizlive.status]

- Render verbatim: `quizlive-what`. [quizlive-what]
- Render verbatim: `quizlive-server-authority`. [quizlive-server-authority]
- Render verbatim: `quizlive-rebuild`. [quizlive-rebuild]
- "First version (2023): a prototype built with a partner, both working across the whole app; it
  was never put into use. Browsers polled the server every second." [quizlive-origin]
- "Stack:" render `projects.quizlive.stack`. [projects.quizlive.stack]
- HTML: link "Case study" → `/work/quizlive`. PDF: "{site_url}/work/quizlive". [ui]

### This portfolio · {site_url}

- "Server-rendered Django with Tailwind CSS." [skills-frontend, ADR-0001] HTMX and Alpine.js are
  added only once this site ships an interaction built with them.
- Render verbatim: `skills-ci-pipeline`. [skills-ci-pipeline]
- Render verbatim: `skills-pr-workflow`. [skills-pr-workflow]
- Render verbatim: `skills-ai-assisted-workflow`. [skills-ai-assisted-workflow]

### CS50 final projects

- "A car marketplace in Flask, a Python command-line tool with tests and PDF export, and a Django
  chatbot on the OpenAI API." [education-cs50-final-projects]
- Link `{cs50_repo_url}` only when the repository is public (D8). [ui]

## 4. Experience

### Electrolux Group (Fabric Care) · since 2016

- "Senior Product Development Engineer and Global & Regional Domain Manager; analyst until
  graduating in 2017." [career-electrolux]
- "Manages the new-product development lifecycle." [career-electrolux-scope]
- "As Domain Manager, leads scope and strategy definition for global modularization and
  standardization." [career-electrolux-scope]
- "Coordinates engineering changes across multiple plants with Manufacturing, Quality, Purchasing
  and Design." [career-electrolux-scope]

### Volvo Group · Analyst in Product Development · 2012–2014

- "Developed and validated repair methods and contributed to design reviews, working with teams in
  Sweden and Mexico." [career-volvo]

### X1 Tecnologias · Product development intern · 2011–2012

- "3D models and technical drawings in Pro/ENGINEER and Creo for assembly fixtures and welded
  structures in the automotive and agricultural sectors." [career-x1-internship]

## 5. Education

- Render verbatim: `education-ufpr`. [education-ufpr]
- Render verbatim: `education-bme-exchange`. [education-bme-exchange]
- Render verbatim: `education-mba-fgv`. [education-mba-fgv]
- Render verbatim: `education-cs50x`, with its certificate URL. [education-cs50x]
- Render verbatim: `education-cs50p`, with its certificate URL. [education-cs50p]
- Render verbatim: `education-cs50w`, with its certificate URL. [education-cs50w]

## 6. Languages

- Render verbatim: `skills-language-english`. [skills-language-english]
- Render verbatim: `skills-language-portuguese`. [skills-language-portuguese]
- Render verbatim: `skills-language-spanish`. [skills-language-spanish]
- Render verbatim: `skills-language-german`. [skills-language-german]

## 7. PDF footer

- "Generated from content/facts.yaml on {build_date}." [ui]
