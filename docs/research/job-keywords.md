# Job-keyword analysis — Part B

Phase V.1 of `docs/visual-identity-plan.md`. Author: `research-analyst`.
All pages accessed on **2026-11-16**. N = **20** postings.

## How to read this file

- **Method.** Every row is a posting page opened with WebFetch on 2026-11-16. WebFetch returns a
  text extraction of the page, so counts are of what that text contained. Quoted wording is as
  returned by the tool; re-open the posting before reusing any phrase.
- **Selection.** Remote roles where Django is required or accepted. Part-time contract postings open
  to Brazil were scarce, so full-time postings are included and labelled, as the task allowed.
  "Django" is therefore 20 of 20 by construction, not a finding.
- **Types:** 5 `contract`, 4 `part-time` (2 are both), 13 `full-time`.
- **Status:** 17 showed no closed notice or a future apply-by date, 1 gave no status (J6), 1 had
  expired (J7), 1 was marked closed (J20). The last two are kept for vocabulary and labelled.
- **Observation vs opinion.** Sections 1–4 are observations. Section 5 (gap table) compares them
  with approved facts in `content/facts.yaml`; its last column is opinion.

## 1. Postings

R = required, N = nice-to-have. "Not stated" means the extracted text did not say.

| # | Company — title | Type | Region / time zone | Status | Required | Nice-to-have | Seniority signals | Notable wording |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| J1 | [Lemon.io — Django developer jobs](https://lemon.io/for-developers/django-developer-jobs/) (marketplace requirements page with five example listings) | `contract`, `part-time` or full-time; "20+ hours/week", FAQ cites 15–25 h/week as part-time | Listings cite GMT-3/-4, Eastern-hours overlap, South American overlap | Open | 3+ years commercial Django (4.2 LTS minimum, 5.x preferred); Python 3.11+ (type hints, async); DRF; Celery at scale; ORM tuning (N+1, EXPLAIN, indexes); production deployment (Heroku, Render, AWS, GCP or Docker); English upper-intermediate. Listing stacks: PostgreSQL, Docker, AWS, Redis, RabbitMQ, GraphQL, Tailwind, Pandas | Django Ninja ("a real differentiator"); React (bonus) | Mid 2–5 years, senior 5–8, strong senior 8+; rates $15–$95/h | "A named specialization rather than 'I have shipped Django apps'"; "async with US/EU teams"; avoids "routine CRUD maintenance" |
| J2 | [Tracklings — Full-Stack Django/React Developer](https://himalayas.app/companies/tracklings/jobs/remote-full-stack-django-react-developer-non-us-non-eu-position-fully-remote-512882290) | `contract`; contract, `part-time` and full-time offered | Worldwide except US and EU (the country list contradicts this) | Open, apply by 2026-11-22 | 2+ years of recent Django; React; Python; JavaScript; testing; code review; online coding test | Degree "advantageous", not required | Listed as senior; "Lead the development process" | Work "closely with founders"; follow "a process from start to finish"; the company says it does not have large budgets |
| J3 | [CareAcross — Python/Django Software Engineer](https://himalayas.app/companies/careacross/jobs/python-django-software-engineer-part-time-remote-with-flexible-schedule-7717934638) | `part-time`, about 15–25 h/week | Greece, UTC+2 | Open, apply by 2026-11-30 | 2 years Python/Django (or another MVC framework); 2 years relational databases and SQL (ideally PostgreSQL); HTTP and RESTful services; HTML, CSS, JavaScript, Django Templates | Cloud (Heroku, AWS, Azure, GCP, DigitalOcean); integration and deployment processes | Mid-level, "2 years minimum" | "prioritise tasks independently and efficiently"; flexible about which hours of the day or week |
| J4 | [5Blue Software — Full-Stack Developer (Django + Vue.js, AI)](https://himalayas.app/companies/5blue-software/jobs/full-stack-developer-django-vue-js-ai-part-time) | `part-time`, about 300 hours over about 12 weeks | Ukraine; overlap with Israel hours (UTC+2) required | Open, apply by 2027-01-03 | 5 years professional, 2–3+ years commercial Django; Vue.js; AI integrated into real products; English B2+ | Video processing / computer vision; earlier freelance or part-time work for international clients | Mid-level | "Own your tasks from implementation through testing"; "Communicate progress, risks and blockers proactively"; "Proven ability to work independently and deliver results" |
| J5 | [Jobs for Humanity — Senior Django Backend Developer](https://himalayas.app/companies/jobsforlebanon/jobs/senior-django-backend-developer) | `contract`; hours not stated | United States (UTC-10 to UTC-5) | Open, apply by 2026-11-30 | 5+ years web development, 2–3+ years Django; REST APIs; AWS; Stripe and SendGrid integrations; automated tests; code review; deployment scripts | None labelled | Senior | Automated tests to prevent regressions; debugging in production systems |
| J6 | [Binagora — Senior Python Developer](https://jobs.workable.com/jobs/049bfeaf-0aa2-4423-ae56-f142da5acaa6.md) | `contract`; hours not stated | Remote; team across LATAM and Europe; no overlap stated | Status not shown | 5+ years backend; Python; Django 4.2+ (ORM, REST Framework); PostgreSQL tuning; AWS (RDS, S3, EC2); Sentry; automated testing; fluent English | Docker and orchestration; SOC2; Celery; FastAPI or other async frameworks | Senior; "Lead the design and implementation" | "we highly value ownership"; "rigorous unit testing"; "Fluent in English with excellent communication skills" |
| J7 | [Data Meaning — Software Engineer (Python/Django)](https://www.workingnomads.com/jobs/software-engineer-pythondjango-data-meaning-1852027) | `contract` (temporary) | Brazil and LATAM | **Expired** | Python and Django; advanced or fluent English; Git with pull requests and code reviews; cloud deployment (Azure preferred, AWS or GCP accepted); Linux; GitHub Actions or other CI/CD; able to work independently | React, TypeScript; Kubernetes, Helm; owning deployments and monitoring; consulting or direct client experience | Mid-level | "fast-paced consulting environment" |
| J8 | [Search Atlas — Senior Full-Stack Engineer (Django / Next.js)](https://himalayas.app/companies/search-atlas/jobs/senior-full-stack-engineer-django-next-js-9755090924) | `full-time`, paid $25–$30/h | All countries; "Available in UTC or EST" | Open, apply by 2026-12-26 | 5+ years shipping production web apps; Python 3, DRF, Celery; React, Next.js, TypeScript; PostgreSQL; daily use of agentic coding tools; Sentry and Grafana stack; Docker Compose; GitLab CI/CD | None listed | Senior | "Own features end-to-end"; "You don't wait to be told what to do"; "Not 'open to it.' Actually using it." (about AI coding tools) |
| J9 | [Hivex — Full-Stack Developer (Angular/Django)](https://himalayas.app/companies/hivex/jobs/full-stack-developer-angular-django-1050171861) | `full-time` | All countries | Open, apply by 2026-12-10 | 4+ years; Angular and Django; PostgreSQL; TypeScript, JavaScript, Python; SQL; GitLab CI; Okta SSO; advanced English | None labelled (tags: Jira, refactoring, technical documentation) | Mid-level | "Advise on and execute code refactoring"; flexible schedule |
| J10 | [Hivex — Python developer](https://himalayas.app/companies/hivex/jobs/python-developer-1783009587) | `full-time` | All countries | Open, apply by 2026-12-11 | 3+ years commercial Python; Django or Flask; MySQL, PostgreSQL or MongoDB; Git; advanced English | None | Mid-level | "both independently and collaboratively"; "commercial experience" |
| J11 | [AccelOne — Full Stack Developer (Python/Django + React + Snowflake)](https://himalayas.app/companies/accelone/jobs/full-stack-developer-python-django-react-snowflake) | `full-time` | LATAM country list including Brazil | Open, apply by 2026-12-01 | 4+ years in production; React; Python and Django; SQL (Snowflake, MySQL); REST APIs; unit and integration tests; leading code reviews; Git; Agile; fluent English | CI/CD, infrastructure as code; monitoring; AWS | Mid-level; bachelor's degree in computer science "or equivalent" | "Strong communication skills and fluent in English" |
| J12 | [Bluelight Consulting — Fullstack Senior Engineer (Flask/Django, React)](https://himalayas.app/companies/bluelight-consulting/jobs/fullstack-senior-engineer-with-flask-django-and-react-latin-america-remote-po) | `full-time` | Latin America country list including Brazil | Open, apply by 2026-11-21 | 5+ years full-stack; Python; Flask, Django, SQLAlchemy; PostgreSQL; React, JavaScript; MongoDB, Redis; AWS, Docker, Jenkins, Git; CI/CD; testable code | SaaS; B2B financial services | Senior | Work with "direct and significant impact" on clients' business |
| J13 | [CreativeWorks (for Ravin) — Full-Stack Python Developer](https://www.getonbrd.com/jobs/programming/full-stack-python-developer-creativeworks-remote) | `full-time`, $1,500–2,000/month | Anywhere | Open (282 applications shown) | 4–7 years; Python 3.11+ with FastAPI or Django; async; task queues (Celery, RQ); PostgreSQL; REST APIs, webhooks, idempotency; OAuth; HTML, CSS, JavaScript or TypeScript; accessible mobile-first UI; LLM API with evals and human-review fallback | Docker, CI/CD, AWS or GCP | Listed senior | Own work from idea to production; ship a working version before hardening it; take-home must "Include tests" |
| J14 | [Tenvyro Tech — Senior Python Backend Engineer](https://arc.dev/remote-jobs/j/tenvyro-tech-llc-senior-python-backend-engineer-pz6v9wn8sz) | `full-time`, $5,000–6,000/month | "Remote restrictions apply"; schedule aligned with US Eastern Time | Open, posted 3 days before access | Python backend; FastAPI, Django or Flask; REST APIs; SQL and NoSQL; Docker, Git, CI/CD, cloud; testing, security, performance | None | Senior; years not stated | "take ownership of technical challenges"; "Comfortable communicating in English with international teams" |
| J15 | [Proxify — Senior Backend Developer (Python)](https://djangojobboard.com/4144/senior-backend-developer-python-proxify-ab/) | `full-time` | Within CET ± 3 hours | Open | 5+ years Python and Django product development; SQL and PostgreSQL; AWS or GCP; CI/CD; intermediate-to-advanced English | Docker or Kubernetes | Senior | "independent work"; communicate "with technical and non-technical stakeholders" |
| J16 | [Supersourcing — Python Django Developer](https://himalayas.app/companies/supersourcing/jobs/python-django-developer-4936899894) | `full-time` | United States | Open, apply by 2026-12-10 | 5 years; Python and Django; DRF; Celery; MySQL or other relational database; Git | None | Senior; degree, experience accepted instead | "preferably working on SaaS products"; "Self-motivated and able to work independently" |
| J17 | [k0deHut — Senior Python Developer (Django)](https://himalayas.app/companies/k0dehut/jobs/senior-python-developer-django) | `full-time` | South Africa, UTC+2 | Open, apply by 2027-01-11 | 4+ years, 2+ in production Python with Django or Rails; CI/CD and Git; HTML, CSS, JS; Linux server basics and one cloud (AWS or Azure); PostgreSQL and Redis | None labelled | Senior | "owning projects end to end"; "without having to be managed frequently"; product-minded |
| J18 | [Inspekt AI — Backend Developer (Python/Django)](https://himalayas.app/companies/inspekt-ai/jobs/backend-developer-python-django) | `full-time` | Philippines, UTC+8 | Open, apply by 2026-12-26 | Python and Django 4.2+; DRF, class-based views; Postgres; Git; REST and RPC; Agile/Scrum; English | Cloud; DevOps practices (monitoring, deploy automation); AI-assisted development tools | Mid-level; years not stated | "navigate large codebases"; "proactive problem solvers" |
| J19 | [Logical Media Group — AI-Assisted Software Engineer, Web Applications](https://djangojobboard.com/3273/ai-assisted-software-engineer-web-applications-lmg-staffing-solutions/) | `full-time` | Medellín, Colombia (remote OK) | No closed notice; posted about 3 months before access | Python and Django; JavaScript/TypeScript, React, Next.js; API design; automated tests; Docker, Git, cloud fundamentals; AI coding assistants | MCP or AI agents; GitHub Actions; Asana or Jira; GCP | Not stated | "commitment to clean architecture and modern QA"; "strong communication" |
| J20 | [Webbyfox — Senior Python Engineer](https://djangojobboard.com/3804/senior-python-engineer-webbyfox-consultancy/) | `full-time` | London (remote OK); company works across EU and US hours | **Closed** (posted 2026-10-24) | 5+ years; Python; Django, FastAPI or Flask; REST API design; PostgreSQL/MySQL and ORMs; asyncio and task queues; AWS/GCP/Azure, Docker, Kubernetes; pytest, unit and integration tests, TDD; CI/CD, Git, monitoring | GraphQL; Redis, MongoDB | Senior; mentor others | "You'll own services end to end"; "Strong testing discipline" |

Sources of the 20: Himalayas 12, Django Job Board 3, Lemon.io 1, Arc 1, Working Nomads 1,
Get on Board 1, a company page on Workable 1.

## 2. Keyword frequency

Count of postings out of 20 in which the term appears (required or nice-to-have; the split is given
where it matters).

| Rank | Keyword | Postings | Which |
| --- | --- | --- | --- |
| 1 | Django (selection criterion) | 20 — 15 name it specifically, 5 accept it among several frameworks | Alternatives accepted in J10, J13, J14, J17, J20 |
| 2 | Python (named explicitly) | 18 | all except J4, J5 |
| 3 | SQL / relational database | 15 | PostgreSQL in 12 (J1, J3, J6, J8, J9, J10, J12, J13, J15, J17, J18, J20); MySQL in 4 |
| 4 | Cloud platform | 14 — R in 10, N in 4 | AWS named in 12 |
| 4 | Communication (as a named skill) | 14 | J2, J4, J6, J7, J8, J10, J11, J13, J14, J15, J16, J18, J19, J20 |
| 6 | REST API design or DRF | 12 | DRF by name in 5 (J1, J6, J8, J16, J18) |
| 7 | CI/CD | 11 — R in 8, N in 3 | GitHub Actions by name in 2 (J7, J19); GitLab CI in 2 (J8, J9) |
| 7 | Testing (any mention) | 11 | Automated / unit / integration tests explicit in 6 (J5, J6, J11, J13, J19, J20); pytest by name in 1 (J20) |
| 9 | Git / version control | 10 | J7, J10, J11, J12, J14, J16, J17, J18, J19, J20 |
| 9 | English level stated | 10 | J1, J4, J6, J7, J9, J10, J11, J14, J15, J18 |
| 9 | A JavaScript front-end framework | 10 | React in 8; Next.js in 2; Vue in 1; Angular in 1 |
| 12 | Docker / containers | 9 — R in 6, N in 3 | J1, J6, J8, J12, J13, J14, J15, J19, J20 |
| 12 | Works independently / autonomy | 9 | J3, J4, J7, J8, J10, J14, J15, J16, J17 |
| 14 | Ownership ("own", "end to end") | 7 | J4, J6, J8, J13, J14, J17, J20 |
| 14 | JavaScript (plain) | 7 | J2, J3, J9, J12, J13, J17, J19 |
| 16 | Celery / task queues | 6 | J1, J6, J8, J13, J16, J20 |
| 16 | Code review | 6 | J2, J5, J7, J11, J19, J20 |
| 16 | AI (any form) | 6 | AI coding tools in 3 (R in J8, J19; N in J18); AI or LLM features in the product in 4 (J1, J4, J13, J19) |
| 16 | Monitoring / error tracking | 6 | Sentry by name in 2 (J6, J8) |
| 20 | TypeScript | 5 | J7, J8, J9, J13, J19 |
| 20 | Stated time-zone overlap or alignment | 5 | J1, J4, J8, J14, J15 — US Eastern time in 3 (J1, J8, J14) |
| 22 | Redis | 4 | J1, J12, J17, J20 |
| 22 | Async Python | 4 | J1, J6, J13, J20 |
| 22 | Agile / Scrum / Jira | 4 | J9, J11, J18, J19 |
| 25 | HTML and CSS | 3 | J3, J13, J17 |
| 25 | Kubernetes | 3 | J7, J15, J20 |
| 27 | Linux | 2 | J7, J17 |
| — | Django Templates | 1 | J3 |
| — | Tailwind CSS | 1 | J1 |
| — | Django Channels, WebSockets, HTMX, Alpine.js | **0** | — |

## 3. Seniority and engagement signals

| Signal | Postings | Which |
| --- | --- | --- |
| Years of experience stated | 16 | not stated in J7, J14, J18, J19 |
| — 5 or more years | 8 | J4, J5, J6, J8, J12, J15, J16, J20 |
| — 4 or more | 4 | J9, J11, J13, J17 |
| — 3 or more | 2 | J1 (commercial Django), J10 |
| — 2 or more | 2 | J2, J3 |
| "Senior" in the title or level | 10 | J2, J5, J8, J12, J13, J14, J15, J16, J17, J20 |
| "Commercial", "professional" or "production" experience wording | 10 | J1, J4, J6, J7, J8, J10, J11, J14, J17, J20 |
| Degree mentioned | 5 | J2 (optional), J12, J16, J20 (experience accepted instead), J11 (computer science "or equivalent") |
| Contract or part-time | 7 | J1–J7 |
| — part-time hours stated | 3 | J1 (20+ h/week; 15–25 in the FAQ), J3 (15–25 h/week), J4 (about 300 h over about 12 weeks) |
| Open to a Brazil-based candidate as written | 10 | J1, J2, J6, J7 (expired), J8, J9, J10, J11, J12, J13 |
| — of those, contract or part-time and not marked closed | 3 | J1 (3+ years commercial Django), J2 (2+ years recent Django), J6 (5+ years) |
| Pay stated | 4 | J1 ($15–$95/h; mid-level $15–$60), J8 ($25–$30/h), J13 ($1,500–2,000/month), J14 ($5,000–6,000/month) |

## 4. Wording recruiters use

Only phrases the tool returned inside quotation marks.

| Theme | Phrases |
| --- | --- |
| Experience | "3+ years commercial Django" (J1); "commercial experience" (J10); "shipping production web applications" (J8); "Strong professional experience" (J14) |
| Ownership | "Own features end-to-end" (J8); "own services end to end" (J20); "owning projects end to end" (J17); "take ownership of technical challenges" (J14); "we highly value ownership" (J6) |
| Autonomy | "work independently" (J4, J16); "independent work" (J15); "You don't wait to be told what to do" (J8); "without having to be managed frequently" (J17) |
| Communication | "Communicate progress, risks and blockers proactively" (J4); "technical and non-technical stakeholders" (J15); "You communicate clearly, especially when things are unclear" (J8) |
| English | "Fluent in English" (J6, J11); "Advanced English level" (J9, J10); "Advanced/fluent english" (J7); "Upper-Intermediate or higher" (J1) |
| Time zone | "async with US/EU teams" (J1); "Available in UTC or EST" (J8); "aligned with US Eastern Time" (J14) |
| Quality | "rigorous unit testing" (J6); "Strong testing discipline" (J20); "clean architecture and modern QA" (J19) |
| Specialisation | "A named specialization rather than 'I have shipped Django apps'" (J1) |
| AI tools | "Not 'open to it.' Actually using it." (J8); "AI-assisted development tools" (J18, nice-to-have); "AI coding assistants" (J19) |

One more posting was opened and is **not** in the count (closed, US-based only): the
[Fusionbox Python + TypeScript posting](https://djangojobboard.com/1908/python-typescript-engineers-fusionbox/)
states the opposite position on AI — "understanding comes from doing the work yourself, not from
handing it to a model" — and says engineers who ship code they do not understand are not a fit.

## 5. Gap table — top keywords against approved facts

Only facts with `status: approved` in `content/facts.yaml` count. nutriapp facts are `draft`, so the
Celery, Redis and OpenAI entries in nutriapp's stack list are **not** claimable today.

| Keyword (postings of 20) | Claimable now (fact id) | Gap | Smallest honest way to close it |
| --- | --- | --- | --- |
| Python (18) | Yes — `skills-backend`, `education-cs50p` | — | — |
| Django (20) | Yes — `skills-backend`, `education-cs50w`, `quizlive-rebuild` | Django version and depth (ORM, class-based views) are not in any fact | Name the Django version in the QuizLive and portfolio stack lines once the repositories are public (repo evidence) |
| Years of commercial / professional software experience (16 state years; 10 use "commercial", "professional" or "production") | **No.** No approved fact describes paid software work. "Since 2011" in `career-product-development-since-2011` is mechanical product development | **Gap — the largest one.** 14 of 20 ask for 3 or more years | Do not state years of software experience. State dates instead (CS50x 2022, CS50W 2023, QuizLive rebuild 2026 — all approved). The first paid contract becomes a new fact with evidence |
| PostgreSQL / SQL (15) | Yes — `skills-backend` | Performance tuning, EXPLAIN, index design (J1, J6) are not in any fact | One measured query improvement in QuizLive, written into the case study with the before and after as `measurement` evidence, then a draft fact |
| Cloud platform (14; AWS in 12) | **No** | **Gap.** Hosting is still an open decision (ADR-0005 proposed: one VPS) | After the F3 deploy, claim exactly what was done ("deployed on a VPS with Docker Compose and Caddy"). Do not claim AWS, GCP or Azure |
| Communication (14) | Indirectly — `career-electrolux-scope` (coordinating changes across plants and functions), `career-volvo` (teams in Sweden and Mexico) | "Communicates well" is an adjective, not a fact | Show it: the case-study writing, the ADRs, the PR descriptions. No new claim needed |
| REST API / DRF (12; DRF in 5) | **No** — no approved fact mentions an API | **Gap** | A small documented JSON API in the portfolio or QuizLive (for example the data behind `/engineering`), with tests; then a draft fact with repo evidence. Name DRF only if DRF is what was used |
| CI/CD (11) | **No** — `skills-tooling` lists Git, GitHub and pytest only | **Gap in the facts file, not in the work:** `PLANNING.md` F0 records a CI pipeline for this repository | Add a draft fact naming the CI that exists on this portfolio, with the repository as evidence, for Antony to approve |
| Testing (11; pytest by name in 1) | Yes — `skills-tooling` (pytest) | A coverage figure is a result number and needs `measurement` evidence | Publish the figure from the CI artifact, never typed by hand (plan rule 2) |
| Git (10) | Yes — `skills-tooling` | Pull-request and code-review workflow (6 postings) is not in any fact | Draft fact describing the PR workflow of this repository (`docs/workflow-git.md` as evidence). Reviews by other people cannot be claimed |
| English level (10) | Yes — `skills-language-english`, `education-bme-exchange` | — | — |
| JavaScript front-end framework (10; React in 8) / TypeScript (5) | **No.** `skills-frontend` has JavaScript, HTMX, Alpine.js, Tailwind CSS | **Gap.** ADR-0001 rules React out for this site | Do not claim React. TypeScript can become a draft fact once an isolated TypeScript island ships (allowed by ADR-0001). Say plainly that the front end is server-rendered Django with HTMX |
| Docker (9) | **No** | **Gap**, already planned in F3 (Dockerfile, Compose) | Draft fact after F3, with the repository as evidence |
| Works independently (9) / ownership (7) | **No** — no approved fact states sole authorship. `quizlive-rebuild` gives the date and the technology, not who did the work; `nutriapp-role` is `draft` | **Gap** | Decision D7 with the partner, or a draft fact on the authorship of the 2026 rebuild — Antony approves. Until then, authorship stated exactly as in `quizlive-origin` |
| Celery / task queues (6) | **No** (only in nutriapp's draft stack) | **Gap** | D7, or one background job with retries in QuizLive or the portfolio, then a draft fact |
| AI — coding tools (3) and AI features (4) | Partly — `skills-ai` (OpenAI API in a Django chatbot, CS50W 2023) | No fact describes an AI-assisted development workflow; `nutriapp-ai` is `draft` | Draft fact for the "How it was built" block: which tools, what Antony decided and reviewed. Antony approves the wording |
| Monitoring / error tracking (6) | **No** | **Gap**, planned in F3 (Sentry) | Draft fact after it runs in production |
| Time-zone overlap (5) | Yes — `profile.availability` (evenings BRT, UTC-3) | The fact gives no clock hours. Three postings cite US Eastern time (J1, J8, J14) | Add the hours to the fact for approval and print them with the US conversion. Arithmetic only, assuming a 19:00 BRT start, which is **not** in the facts: 19:00 BRT is 17:00 Eastern and 14:00 Pacific in US winter |
| Weekly hours (3 of the 4 part-time postings state 15–25 h or more) | **No** — no fact gives hours per week | **Gap.** J1 asks for 20+ h/week | Antony decides a realistic number; it becomes a fact and goes in the availability line |
| Redis (4) | **No** (only in nutriapp's draft stack) | **Gap**, planned in F4 (Channels with Redis) | Draft fact after the F4 demo |
| HTML, CSS (3), Tailwind (1), JavaScript (7) | Yes — `skills-frontend` | — | — |
| Django Channels, WebSockets, HTMX, Alpine.js (0) | Yes — `skills-backend`, `skills-frontend`, `quizlive-what`, `quizlive-rebuild` | No gap. No posting asks for them | Opinion: they are a way to show judgement, not search keywords. Keep them in the case study; lead the skills line with the terms postings do use |
| Degree (5) | Yes — `education-ufpr` (mechanical engineering) | It is not a computer-science degree | State it as it is, with the three CS50 certificates and their links |

## 6. Opened but not counted

| Posting | Why it is out |
| --- | --- |
| [UNICEF — Backend Software Engineering](https://www.python.org/jobs/8195/) (6-month consultancy, remote) | No Django; apply-by date 2026-11-12 had passed |
| [ActivePrime — Senior Back-End Python Engineer](https://www.python.org/jobs/8134/) | No Django; 7+ years; requires earlier US-company experience |
| [Fusionbox — Python + TypeScript Engineers](https://djangojobboard.com/1908/python-typescript-engineers-fusionbox/) | Closed; US-based only. Quoted in section 4 for its AI wording |
| [The Developer Society — Django Developer](https://djangojobboard.com/3576/django-developer-the-developer-society/) | Closed; UK |
| [Kanary — Full Stack Engineer](http://builtwithdjango.com/jobs/2413/full-stack-engineer) | US work authorisation; Django only a nice-to-have |
| [Devsu — Full-Stack Dev](https://www.getonbrd.com/jobs/programming/fullstack-dev-python-react-django-devsu-remote) | Closed; posted February 2024 |
| [Working Nomads listing tagged Django](https://www.workingnomads.com/jobs/senior-django-developer-proxify-1021302) | Expired; the body is a React Native role |

Index pages opened to find postings: [Himalayas Django jobs](https://himalayas.app/jobs/django)
(pages 1 and 2), [Django community jobs](https://www.djangoproject.com/community/jobs/),
[Django Job Board](https://djangojobboard.com/), [djangojobs.net](https://djangojobs.net/jobs/),
[python.org jobs](https://www.python.org/jobs/), [Arc Django jobs](https://arc.dev/remote-jobs/django),
[Get on Board Django jobs](https://www.getonbrd.com/jobs-django),
[Toptal freelance Django jobs](https://www.toptal.com/freelance-jobs/developers/django).

## 7. Could not open or could not use

| Source | What happened |
| --- | --- |
| We Work Remotely (search page) | HTTP 403. Two WWR postings were read through the Django Job Board mirror (J15, J19) |
| Remote OK, Working Nomads (Django index pages) | Opened, but the listings load with script and were not in the text |
| Arc `remote-jobs/details/...` links (five tried) | Each returned a generic listing page, not the posting. Only J14 is an Arc posting page |
| Himalayas (one Data Meaning posting), Lever (NTD Software), Trakstar (Cheesecake Labs), Greenhouse (Variacode), Remotive, WhyNotRemote | HTTP 404 |
| WeAreDevelopers, Jobgether | HTTP 403 |
| Toptal freelance Django page | Opened; it lists no individual postings and states no years or English requirement, only a screening of 2–5 weeks |

Limits of this analysis: 12 of the 20 postings come from one board (Himalayas); the sample is small
and was not drawn at random; status was read from the page on 2026-11-16 and not confirmed with the
employer.
