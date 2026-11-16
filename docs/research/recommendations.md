# Recommendations from the V.1 research (groups 1, 2, 5 and job keywords)

Author: `research-analyst`, 2026-11-16. Evidence ids: `R`/`S` rows are in
[`reference-matrix.md`](reference-matrix.md), `J` rows in [`job-keywords.md`](job-keywords.md).
Every recommendation is **opinion** built on the observations cited. None asks for a claim that is
not an approved fact; where a new fact is needed it is marked **draft fact — Antony approves**.

| # | Recommendation | Evidence (observation) | Phase in `PLANNING.md` | Touches plan section |
| --- | --- | --- | --- | --- |
| 1 | Treat the direct buyer — a founder, a small agency, a startup hiring one contractor — as the first reader. Keep vetted marketplaces as a later channel, after a first paid contract exists as a fact | J1 asks for 3+ years of commercial Django and 20+ h/week; 14 of 20 postings ask for 3 or more years; all three marketplace profiles lead with years per skill (R7, R8, R9). No approved fact describes paid software work | F1 (content) | 1 (note on the target), 6.1 |
| 2 | Never show years per skill. Show a dated evidence line instead: CS50x 2022 → CS50W 2023 → QuizLive rebuilt 2026, each linked to its certificate or repository | Years per skill are the currency of marketplace profiles (R7, R8, R9) and 16 of 20 postings state years. Self-rated percentages are the weak substitute peers reach for (R6, S5) | F1 (content), F2 (prototype) | 6.4, 7.2 section 5 |
| 3 | Put location, UTC offset, working hours with their US conversion, and hours per week in the availability line. Hours and weekly capacity are a **draft fact — Antony approves** | Time zone as a UTC offset sits in the identity line of two marketplaces (R8, R9). Three postings cite US Eastern time (J1, J8, J14). Part-time postings state 15–25 h/week or more (J1, J3, J4). No marketplace profile shows hours (R7–R9), so the site is the only place that can | F1 (content) | 6.3 support 3, 6.5 objection 2, 7.2 hero |
| 4 | Order every stack line by what postings ask for: Python, Django, PostgreSQL first; then tests and Git; real-time (Channels, WebSockets) and HTMX as the differentiator, not the category | Python 18, SQL 15 (PostgreSQL 12), testing 11, Git 10 of 20. Channels, WebSockets, HTMX and Alpine.js: 0 of 20 | F1 (content) | 6.2, 7.2 section 3, 7.4 |
| 5 | Close the keyword gaps with work already planned, and turn each into a fact only after it ships: CI (exists — needs only a fact), Docker and deployment (F3), a small documented JSON API with tests, error tracking (F3), Redis (F4). Do not claim AWS, React or Celery | Cloud 14, REST/DRF 12, CI/CD 11, Docker 9, monitoring 6, Celery 6 of 20; none is in an approved fact (gap table, section 5 of `job-keywords.md`) | F3 (core build), F4 (demos) | 6.4 |
| 6 | Say plainly that the front end is server-rendered Django with HTMX and no React. Do not hide it and do not list React | A JavaScript framework appears in 10 of 20 postings (React in 8); Django Templates in 1 (J3). `skills-frontend` has no framework and ADR-0001 rules React out | F1 (content) | 6.5 (new objection), 7.2 section 3 |
| 7 | Keep the "How it was built" block and make it answer both camps: which AI tools were used, and what Antony decided, reviewed and can explain. **Draft fact — Antony approves** | AI coding tools are required in J8 and J19 and a nice-to-have in J18; the Fusionbox posting (opened, not counted) rejects engineers who ship code they do not understand | F1 (content) | 6.5 objection 3, 7.3 |
| 8 | One labelled contact action in the first screen and again at the end, as text ("Email me"), never icon-only, never a phone number. Plan decision D6 (email and booking link, no form) stands | No contact route on R1, R3, R4, S3; icon-only row on R2; phone number in plain text on R5. S1 puts a bio, a mailto link and a contact prompt in the first screen. Marketplace actions lead into the marketplace (R7–R9) | F2 (prototype), F3 (build) | 7.2 sections 0, 1, 6 |
| 9 | Frame the mechanical career as one habit per sentence, each from an approved fact (lifecycle, cross-plant change coordination, validation), in a single place. One title in the headline, not two | R4, R5 and R6 each name what carried over and none apologises; R6's two-title headline and second project section split the first-screen answer | F1 (content) | 6.2, 7.2 section 4, 7.4 (favours headline A or B over C) |
| 10 | Render every number on the server and from one source; no animated counters. Keep the "How this site is built" link | Counters read "0+" before script runs and two pages give different year counts on R6. R1 and R2 explain their own construction as proof | F2 (design), F3 (build) | 5 rule 2, 7.2 section 7, 8 item 5 |

## Gaps flagged (keywords Antony cannot honestly claim today)

Full table with fact ids: section 5 of [`job-keywords.md`](job-keywords.md).

| Gap | Postings of 20 | Smallest honest way to close it |
| --- | --- | --- |
| Years of commercial software experience | 16 state years | Cannot be closed by wording. State dates; the first paid contract becomes a fact |
| Cloud platform (AWS in 12) | 14 | Claim only the deployment that is actually done in F3 |
| REST API / DRF | 12 | A small documented API with tests, then a draft fact |
| CI/CD | 11 | Draft fact for the pipeline that already exists in this repository |
| React or another JavaScript framework | 10 | Not closed. Stated plainly as a choice (ADR-0001) |
| Docker | 9 | Draft fact after F3 |
| Celery / task queues | 6 | nutriapp decision D7, or one background job, then a draft fact |
| Monitoring / error tracking | 6 | Draft fact after F3 |
| Weekly hours and clock hours | 3 of 4 part-time postings | Antony decides; draft fact |
