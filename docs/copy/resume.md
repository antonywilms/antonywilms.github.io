# Résumé (`/resume/` and `/resume.pdf`)

V.3 script for the résumé (plan section 7.1), revised for V.7 item 7b (2026-11-30). The HTML page and
the PDF (item 7b2) render from the same copy, `content/copy/resume.yaml`. Same conventions as
`home.md`. No photo (D3). Spanish and German appear here only (D9).

**Revision (item 7b).** Every statement about Antony is now a fact rendered word for word
(`verbatim`). The page writes only its headings and labels. Several facts changed after V.3:
`skills-backend` now lists Celery and Redis, and `skills-tooling` was reworded. Paraphrases would
drift from them again; verbatim text cannot. Two facts Antony approved after V.3 are added:
`career-electrolux-internal-tools` and `education-mba-fgv-focus`. Two entries cite
draft facts: nutriapp (D7) and the Lean Six Sigma Yellow Belt. They stay off the published page and
the preview shows them with their badges, so each appears on the site on its own once its facts are
approved.

## Head

- `<title>`: "Résumé · Antony Wilms" [profile.name]
- Meta description: "Résumé of Antony Wilms, Python/Django developer: skills, projects, career,
  education and languages." [profile.name, profile.headline]

## 0. Header

- Name: render verbatim `profile.name`. [profile.name]
  - When the profile may not be shown (a draft profile), the heading is "Résumé" [ui], so the
    page never has an empty `h1` (Codex review, item 7b).
- Render verbatim: `profile.headline`. [profile.headline]
- Contact line: render verbatim `profile.location`, then a link for each destination that exists:
  "Email" [ui] → `mailto:` (`SITE_LINKS.email`), "GitHub" [ui] → `SITE_LINKS.github`, "LinkedIn"
  [ui] → the evidence link of `career-product-development-since-2011`. A destination that does not
  exist yet is left out, not drawn dashed: a résumé holds no placeholder.
- Action: "Download PDF" [ui] → `/resume.pdf`, shown wherever the PDF route exists (the static
  build and the local preview, item 7b2); never inside the PDF itself.

## 1. Availability

- Heading: "Availability" [ui]
- Render verbatim: `profile.availability`. [profile.availability]
- No time-zone conversion on the résumé, HTML or PDF: the fact already states the hours, Saturday
  included, with the UTC offset (D11). The Contact page converts them to the reader's time zone.

## 2. Skills

- Heading: "Skills" [ui]
- Order follows what job postings ask for (plan 11.5). No years per skill, no ratings.
- Render verbatim: `skills-backend`. [skills-backend]
- Render verbatim: `skills-frontend`. [skills-frontend]
- Render verbatim: `skills-tooling`. [skills-tooling]
- Render verbatim: `skills-ai`. [skills-ai]

## 3. Projects

- Heading: "Projects" [ui]

### nutriapp

- Drawn first, as on Home, and only where every nutriapp fact may be shown (the same rule as the
  Home panel, `services.nutri_ready`): all eight are drafts until the business partner agrees (D7).
- Name and status: render verbatim `projects.nutriapp.name` and `projects.nutriapp.status`.
- Render verbatim: `nutriapp-what`. [nutriapp-what]
- Render verbatim: `nutriapp-ai`. [nutriapp-ai]
- Render verbatim: `nutriapp-role`. [nutriapp-role]
- "Stack:" [ui] then render `projects.nutriapp.stack`. [projects.nutriapp.stack]

### QuizLive

- Name and status: render verbatim `projects.quizlive.name` and `projects.quizlive.status`.
- Render verbatim: `quizlive-what`. [quizlive-what]
- Render verbatim: `quizlive-server-authority`. [quizlive-server-authority]
- Render verbatim: `quizlive-origin`. [quizlive-origin]
- Render verbatim: `quizlive-rebuild`. [quizlive-rebuild]
- Render verbatim: `quizlive-role`. [quizlive-role]
  - In order of time, then whose rebuild it is (fact-checker, item 7b; Antony, 2026-11-30): the
    2023 partner is credited in `quizlive-origin`, and the rebuild is his alone.
- "Stack:" [ui] then render `projects.quizlive.stack`. [projects.quizlive.stack]
- "Case study" [ui] → `/work/quizlive/`, shown only once that page exists (item 7c).

### This portfolio

- Name: "This portfolio" [ui]
- Render verbatim: `skills-ai-assisted-workflow`. [skills-ai-assisted-workflow]
- Render verbatim: `skills-pr-workflow`. [skills-pr-workflow]
- Render verbatim: `skills-ci-pipeline`. [skills-ci-pipeline]

### CS50 final projects

- Kept under Projects (Antony, 2026-11-30): the fact itself says they are CS50 coursework, and
  they are code a Python recruiter can read.
- Name: "CS50 final projects" [education-cs50-final-projects]
- Render verbatim: `education-cs50-final-projects`. [education-cs50-final-projects]
- The repository link waits until the repository is public (D8).

## 4. Career

- Heading: "Career" [ui]
  - Not "Experience": these are engineering roles, and beside the Python skills "Experience"
    could read as years of Python (fact-checker, item 7b; Antony, 2026-11-30).

### Electrolux Group

- Name: "Electrolux Group" [career-electrolux]
- Render verbatim: `career-electrolux`. [career-electrolux]
- Render verbatim: `career-electrolux-scope`. [career-electrolux-scope]
- Render verbatim: `career-electrolux-internal-tools`. [career-electrolux-internal-tools]
  - The one mention of internal work ADR-0010 allows, in Antony's wording (2026-11-22).

### Volvo Group

- Name: "Volvo Group" [career-volvo]
- Render verbatim: `career-volvo`. [career-volvo]

### X1 Tecnologias

- Name: "X1 Tecnologias" [career-x1-internship]
- Render verbatim: `career-x1-internship`. [career-x1-internship]

## 5. Education

- Heading: "Education" [ui]
- Render verbatim: `education-ufpr`. [education-ufpr]
- Render verbatim: `education-bme-exchange`. [education-bme-exchange]
- Render verbatim: `education-mba-fgv`. [education-mba-fgv]
- Render verbatim: `education-mba-fgv-focus`. [education-mba-fgv-focus]
- Render verbatim: `education-cs50x`, then "CS50x certificate" linked to its evidence.
  [education-cs50x]
- Render verbatim: `education-cs50p`, then "CS50P certificate" linked to its evidence.
  [education-cs50p]
- Render verbatim: `education-cs50w`, then "CS50W certificate" linked to its evidence.
  [education-cs50w]
- Render verbatim: `education-lean-six-sigma-yellow-belt`. [education-lean-six-sigma-yellow-belt]
  - A draft until Antony approves it; `career-electrolux-internal-tools` already names the Yellow
    Belt project.
- Each certificate link names its course, so a screen reader's list of links tells them apart
  (Codex review, item 7b).

## 6. Languages

- Heading: "Languages" [ui]
- Render verbatim: `skills-language-english`. [skills-language-english]
- Render verbatim: `skills-language-portuguese`. [skills-language-portuguese]
- Render verbatim: `skills-language-spanish`. [skills-language-spanish]
- Render verbatim: `skills-language-german`. [skills-language-german]

## 7. Print and PDF

- The page prints as the résumé: no site header, footer or "Download PDF", each link's address
  written after it, and pages that break between lines, never inside one; a project's or
  role's name stays with its first line (item 7b2: moving a whole entry left half a page blank).
- PDF footer (item 7b2): "Generated from content/facts.yaml on {build_date}." [ui]
  - The last line of the PDF only, after Languages; the date is the day of the build
    (`DEPLOY_DATE`, UTC), or today in the local preview. The PDF has no other text of its own:
    it is the résumé page printed by WeasyPrint, without the "Download PDF" button.
