# About (`/about`) — V.3 script

V.3 script for the About page (plan section 7.1). Same conventions as `home.md`: fact ids in
brackets, `[ui]` for interface text, "render verbatim" means the page reads the fact's text.

## Head

- `<title>`: "About · Antony Wilms" [profile.name]
- Meta description: "Python/Django developer. Career in mechanical product development since 2011,
  software courses and projects, how this site is built, education and languages."
  [profile.headline, career-product-development-since-2011]

## 0. Intro

- `<h1>`: "About" [ui]
- Portrait photo (the same photo as at the top of Home, at 640 px): alt text "Antony Wilms"
  [profile.name] if it stands apart from the name; empty alt text (`alt=""`) if the `<h1>` with the
  name sits right beside it, as on Home. [ui]
- "I am a Python/Django developer, and I build real-time web apps." [profile.headline]
- "I have worked in mechanical product development since 2011." [career-product-development-since-2011]
- "I live in Curitiba, Brazil, and I am available for remote contract work." [profile.location, profile.availability]

## 1. Career

- `<h2>`: "Career" [ui]

### Electrolux Group, Fabric Care · since 2016

- "I joined as an analyst and kept that role until I graduated in 2017." [career-electrolux]
- "Today I am a Senior Product Development Engineer and Global & Regional Domain Manager."
  [career-electrolux]
- "I manage the new-product development lifecycle." [career-electrolux-scope]
- "As Domain Manager, I lead scope and strategy for global modularization and standardization."
  [career-electrolux-scope]
- "I coordinate engineering changes across multiple plants with Manufacturing, Quality, Purchasing
  and Design." [career-electrolux-scope]

### Volvo Group · Analyst in Product Development · 2012–2014

- "I developed and validated repair methods and contributed to design reviews." [career-volvo]
- "I worked with teams in Sweden and Mexico." [career-volvo]

### X1 Tecnologias · Product development intern · 2011–2012

- "I made 3D models and technical drawings in Pro/ENGINEER and Creo for assembly fixtures and
  welded structures in the automotive and agricultural sectors." [career-x1-internship]

## 2. Software

- `<h2>`: "Software" [ui]
- Dated list; each year renders from its fact; each course links to its certificate (the fact's
  `evidence.ref` URL) with the link text "Certificate". [ui]
  - "2022 · Harvard CS50x — Introduction to Computer Science: ten problem sets, eight labs and a
    final project." [education-cs50x]
  - "2023 · Harvard CS50P — Introduction to Programming with Python: nine problem sets and a final
    project." [education-cs50p]
  - "2023 · Harvard CS50W — Web Programming with Python and JavaScript: six projects, ending with a
    Django capstone." [education-cs50w]
  - "2026 · QuizLive rebuilt from scratch on Django Channels, replacing polling with WebSockets."
    [quizlive-rebuild] Link: "Read the case study" → `/work/quizlive` [ui]
- "My CS50 final projects: a car marketplace in Flask, a Python command-line tool with tests and PDF
  export, and a Django chatbot on the OpenAI API." [education-cs50-final-projects] Link: "See the
  code" → `{cs50_repo_url}`, only when the repository is public (D8). [ui]
- "The chatbot was my first OpenAI API integration, in 2023." [skills-ai]

## 3. How this site is built

- `<h2 id="how-this-site-is-built">`: "How this site is built" [ui]
- "I build this site with Claude Code, an AI coding assistant." [skills-ai-assisted-workflow]
- "I approve each plan before work starts." [skills-ai-assisted-workflow]
- "Non-obvious decisions are recorded as ADRs." [skills-ai-assisted-workflow]
- "Automated checks run before every commit." [skills-ai-assisted-workflow]
- "After the initial setup, changes go through short-lived branches with Conventional Commits and
  are squash-merged through pull requests." [skills-pr-workflow]
- "Every pull request and every push to main runs a GitHub Actions pipeline." [skills-ci-pipeline]
  Then render the pipeline steps from `skills-ci-pipeline` as a list: CSS build; ruff lint and
  format; mypy in strict mode; bandit; pip-audit and npm audit; a migrations check; pytest with a
  minimum coverage gate; Django's production deployment check; a gitleaks secrets scan.
  [skills-ci-pipeline]
- "The site is server-rendered Django." [ADR-0001, this repository] Once the site ships an interaction built with
  them, the sentence becomes "The site is server-rendered Django with HTMX and Alpine.js."
  [ADR-0001]; it must not render before that. Link: "Read ADR-0001" (only when the repository is
  public, D8). [ui]
- Links: "Source code" → `{repo_url}`; "Decision records" → `{repo_url}/tree/main/docs/adr` — both
  only when the repository is public (D8). [ui]

## 4. Education

- `<h2>`: "Education" [ui]
- Render verbatim: `education-ufpr`. [education-ufpr]
- Render verbatim: `education-bme-exchange`. [education-bme-exchange]
- Render verbatim: `education-mba-fgv`. [education-mba-fgv]

## 5. Languages

- `<h2>`: "Languages" [ui]
- Render verbatim: `skills-language-english`. [skills-language-english]
- Render verbatim: `skills-language-portuguese`. [skills-language-portuguese]
- Spanish and German: résumé only (D9).

## 6. Contact

- "Email me" → `mailto:{contact_email}` · "Book a call" → `{booking_url}` [ui]
