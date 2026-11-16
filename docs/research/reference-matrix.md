# Reference matrix — Part A (groups 1, 2 and 5)

Phase V.1 of `docs/visual-identity-plan.md` (section 4). Author: `research-analyst`.
All pages accessed on **2026-11-16**. Groups 3 (craft benchmarks) and 4 (pages with a working demo)
are covered by `portfolio-strategist` and are not in this file.

## How to read this file

- **Method.** Every row comes from a page opened with WebFetch on 2026-11-16. WebFetch returns the
  page *text*, not a rendering. So: "first screen" means the first content in document order, not a
  measured viewport; "visual type" is inferred from structure; colour, type, spacing and motion were
  **not observed**. Anything that depends on rendering is left for the Lighthouse / screenshot pass.
- **Observation vs opinion.** The columns *First-screen message* to *Contact path* are observations.
  *Audience*, *Pattern worth learning* and *Avoid* are opinion.
- **Page weight and mobile LCP** (first URL of each row). Measured by the main session on 2026-11-16 with Lighthouse 13.6: mobile emulation, simulated slow 4G, headless Chrome, median of 3 runs, total transfer size. Indicative only. The marketplace pages (R7–R9) were not measured.
- **Patterns only.** Nothing here is to be copied: no copy, layout, illustration or wordmark.
- **Group 5.** Rows R7–R9 describe the *structure* of a marketplace profile page; nothing about the
  individual is recorded.
- **URLs withheld.** Rows R5, R6, S4 and S5 are personal sites of private individuals, and rows R7–R9
  include individual freelancer profiles. They are studied for their patterns, so the repository
  does not link them; the URLs are kept in Antony's private notes.

## Matrix

| ID | URL(s) opened | Who / group | First-screen message | Audience (inferred) | Section order | Visual type | Signature interaction | Proof shown | Contact path | Page weight | Mobile LCP | Pattern worth learning | Avoid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | [brandur.org](https://brandur.org/) · [/about](https://brandur.org/about) | Backend engineer; the About page names Snowflake (current, Postgres), Stripe and Heroku. **Group 1** | Home: a short note that this is where he publishes writing and photos. No role or employer on the home page; the role is the first line of About | Other engineers and readers, not recruiters | Home: nav (8 items) → intro → one featured photo → three recent dated notes → pointer to the feed. About: portrait and bio with employers and tenure → "Technology" (how the site is built) → "Design" | Text-led editorial, one photo | None observed (a header control labelled "Auto"; its function was not visible in the text) | Employers and years of tenure in prose; dated writing; link to the open-source repository of the site's own generator; no metrics | No email and no social link on either page opened; the only route is a newsletter | 511 KB | 3.2 s | An About section that explains how the site itself is built and links its source | A home page with no role and no contact route — it only works for someone who already has inbound demand |
| R2 | [roguelynn.com](https://www.roguelynn.com/) · [/about](https://www.roguelynn.com/about/) · [/talks](https://www.roguelynn.com/talks/) | Staff Engineer at Spotify, Python community roles (About page). Also a career switcher: business degree, banking, programming since 2011. **Group 1** | Photo, name and one line saying she blogs, speaks and teaches; then a row of icons | Python community and conference organisers | Home: skip link → nav (Words, Talks, About) → photo and tagline → icon row → footer. About: bio with roles → speaking and community → note on GitHub projects → "Gratitude" → "About This Site" → footer. Talks: 14 dated cards, newest first | Minimal, text plus one photo | None | Role and organisations on About; 14 dated talks (2012–2022); one open-source library; university teaching; no numbers | Email is the first icon under the tagline (1 click from home), obfuscated. The icons have no visible text labels | 1,740 KB | 10.4 s | Three-item navigation; the earlier career told in one neutral sentence that links to a longer post | Icon-only contact row without labels; a home page that shows neither role nor proof |
| R3 | [arpitbhayani.me](https://arpitbhayani.me/) | Principal engineer; the home page names the current employer and previous roles at Google (staff engineer) and Amazon. **Group 1** | Greeting with his name, a lowercase tagline about engineering, databases and systems, photo, and a short bio naming current and previous roles | Engineers and learners (courses are sold from the site) | Hero and bio → follower counts → grid of eight cards with totals (blogs, notes, videos, projects, papers, books, courses, talks) → recent blogs → notes → videos → projects → papers → footer | Text-heavy index | None (links and cards) | Employers and roles in text; open-source projects with GitHub star counts; totals of posts and videos; follower counts | No email on the home page. Social links near the top (1 click to a social profile); a "Contact & Inquiries" link in the footer (not opened) | 816 KB | 2.1 s | The career told on the home page in three sentences: role now → what he works on → where he worked before | Audience-size counters as proof; five "recent" lists stacked on the home page |
| R4 | [swyx.io/about](https://www.swyx.io/about) | Developer and writer who came from finance (currency options trader, hedge-fund analyst); the page lists later employers in developer tooling. **Group 2** | Greeting, a pronunciation note, a one-paragraph introduction (it includes the phrase "Recovering finance geek") and a "what brings you here" menu that jumps to sections | Several at once (readers, founders, sponsors, press), routed by the menu | Intro and menu → featured essays → current work → career history under a "scenic route" heading → advising → sponsorship → copyable bios and photos → sign-off | Text-only editorial "notebook" with a few app-like touches | Search opened with ⌘K; copy buttons on the bios; theme toggle | Employers; talks; essays; an open-source handbook; audience numbers | No general contact address on the page: sponsorship emails sit in the sponsor section, social links at the end and in the footer, and the page says new advising inquiries are closed | 414 KB | 2.2 s | The earlier career gets its own named section and one sentence saying which habit carried over (thinking about incentives and risk) | One page serving five audiences; no direct contact action |
| R5 | A personal single-page portfolio (URL withheld) | Full-stack engineer (Django and React in the stack list) who worked in mechanical engineering and management consulting before a bootcamp. **Group 2** | Name, navigation and photo; the title "Software Engineer & Web Developer" appears under About | Recruiters and hiring managers | Single page: Home → About → Resume → Portfolio → Skills → Contact | Conventional single-page portfolio with project cards | "Details" buttons that reveal project descriptions; a contact form with loading and success states | Six projects with code links, two with live demos; four named former employers; a bootcamp certificate; quantified results from the earlier career; no case studies | Contact section at the end, 1 navigation click: email in text, a form, and a phone number in plain text. LinkedIn and code-host icons in the header | 5,618 KB | 26.0 s | The earlier career is tied to concrete responsibilities (leading teams, managing clients) instead of adjectives | A phone number in plain text; a skills list that mixes the web stack with office and analysis tools; projects without the reasoning behind them |
| R6 | A personal freelance site, home and About pages (URL withheld) | Mechanical engineer who now builds AI tools and sells freelance services. **Group 2** | A question asking whether one hire could both design CAD assemblies and build the AI that optimises them; a headline pairing both titles; two buttons (see work, start a conversation); two résumé downloads (mechanical and software) | Freelance clients and employers at once | Home: hero → stat row → "trusted by" logos → three capability cards → technical stack → five featured projects → a second, mechanical-only project section → about → closing call to action → footer. About: short version → longer story → facts → values → experience → skills → education → call to action | Card-based marketing page | Animated stat counters — all four read "0+" in the text capture, i.e. before any script runs | Code repositories and live demos on the software projects; a CAD project with specifications; named employers; counters; résumé files | "Work With Me" in the header leads to a Contact page (1 click; that page was not opened); a mailto link in the footer; no booking link | 299 KB | 3.2 s | The About page says what each mechanical skill taught (CAD, tolerancing, simulation → precision, standards, documentation) | Counters that show zero without JavaScript; skill percentages; different year counts on different pages ("5+" in the hero, "15+" in the CAD section); employer logos presented as "trusted by"; a two-title headline |
| R7 | Toptal: two public résumé pages (URLs withheld) | **Group 5** — marketplace profile (structure only) | Photo, an availability status line, name, a "Verified Expert" badge with category, job title, city and country, member-since date, a row of expertise chips | Clients hiring through the marketplace | Anchor navigation → header → chips → bio of 3–4 sentences in the third person → "Portfolio" (three client or project names with technology lists) → skills with years → work experience (date range, role, client, bullets, a "Technologies" line) → project history (narratives; on page 2 with links to code and a live site) → education → skills grouped in eight categories → a three-step "how to work with" explainer → call to action | Structured résumé template | None | Platform badge and member-since date; named clients; years per skill; on one page, open-source links with a star count | No direct contact. Primary action "Start hiring" enters the marketplace funnel. **Availability:** one status line (both pages said currently unavailable). **Hours, rate, time zone:** not shown (city and country only) | not measured | not measured | A bio of 3–4 sentences; every experience entry ends with an explicit technologies line | Eight-category skill taxonomy; third-person bio |
| R8 | Lemon.io: one shared profile page (URL withheld) | **Group 5** — marketplace profile (structure only) | Photo, first name only, country with flag, UTC offset, a "role \| seniority" label, platform statistics (projects completed, hours worked) and the date the marketplace verified skills and seniority | Startup clients of the marketplace | Header → identity line → role and seniority → platform statistics → vetting note → headline and a summary of about 280 characters → years of commercial experience and industries → main technologies with years → about 18 further skill tags → engagement type → call to action → experience highlights (dates, duration, overview, responsibility bullets, stack) → education → languages with an English level → closing call to action | Structured profile card | None | Marketplace verification date; hours worked on the platform; client names inside the experience text; no links to code or projects | No direct contact. Primary action "Hire developer". **Availability:** engagement type only ("Direct hire: possible"), no hours per week. **Time zone:** UTC offset next to the country. **Rate:** not shown | not measured | not measured | Country and UTC offset in the identity line; English level as a labelled field | A profile with nothing to click through to — no code, no demo |
| R9 | Arc: one profile page (URL withheld) · [Django hire page, profile cards](https://arc.dev/hire-developers/django) | **Group 5** — marketplace profile (structure only) | Profile: photo, first name and last initial, a headline, the time zone as a named zone plus UTC offset, and a "Hire now" button | Companies hiring through the marketplace | Profile: personal details → top three skills, then other skills, each with years → "About" as about five bullets → work experience (title, company, dates, stack tags, bullets; two entries shown, the rest behind a link) → projects (name, year, live URL, tags, description). Cards on the hire page: photo, vetted badge, name, vetting status with country and UTC offset, short bio, skill tags, years next to the main skill on some cards, availability (freelance, full-time or both), "Previously at" with an employer logo, "Hire now" | Structured profile card | None | Years per skill; employers; one live project URL; quantified bullets in the work history | No direct contact. Primary action "Hire now". **Availability:** on the cards as freelance / full-time; not on the profile page. **Time zone:** named zone plus UTC offset. **Rate:** not shown | not measured | not measured | "Top three skills" separated from the rest; the About written as bullets | A former-employer logo as the main trust signal |

## Opened but not selected

Opened on 2026-11-16 and left out of the matrix; cited below only where marked `S`.

| ID | URL | Why it is not a row | One observation |
| --- | --- | --- | --- |
| S1 | [aeracode.org](https://aeracode.org/) · [/projects](https://aeracode.org/projects/) | Author of Django Channels (listed on the projects page), but no employer is named on the pages opened, so the group 1 criterion could not be verified | The bio, a mailto link and a "want to get in touch?" prompt are in the first screen. Projects are a list by year, each a linked title and a one-line description |
| S2 | [taniarascia.com/me](https://www.taniarascia.com/me/) | Known as a career switcher, but this page does not describe the earlier career | The current role is in the introduction; a labelled "Contact" section with an email link sits mid-page |
| S3 | [jvns.ca/about](https://jvns.ca/about/) | No employer named on the page | No email; contact is by social links in the navigation |
| S4 | A personal blog (URL withheld) | The mechanical-engineering origin appears only as the title of one post | Home page is a blog index with no role or employer |
| S5 | A personal site, About page (URL withheld) | A student seeking internships, not a second career | Self-rated skill percentages with no explanation of how they were derived |

## Patterns observed

Each item is an observation with its rows; the last sentence, where present, is opinion.

1. **Role and current focus are stated in plain words, without superlatives, in the first lines of the
   page that carries the biography** (R1 About, R2 About, R3 home, R4). On three of the four the role
   is *not* on the home page first screen (R1, R2) or shares it with a menu (R4).
2. **Depth is shown with dated lists, not with adjectives:** dated notes (R1), 14 dated talks (R2),
   recent posts and projects with dates (R3), projects by year with one-line descriptions (S1).
3. **None of the three career switchers apologises for the earlier career, and each names what
   carried over in one concrete sentence** — a way of thinking (R4), responsibilities held (R5), what
   each tool taught (R6). R2 states it as a neutral fact in one sentence and links to a longer post.
4. **The site explains its own construction as a form of proof:** a "Technology" section with the
   generator's source linked (R1) and an "About This Site" section (R2).
5. **Marketplace profiles share one order:** identity line → platform verification → a short bio →
   skills with years → experience entries that end with a stack list (R7, R8, R9).
6. **Marketplace bios are short:** 3–4 sentences (R7), about 280 characters (R8), about five bullets
   (R9).
7. **Two of three marketplaces print the time zone as a UTC offset next to the location** (R8, R9);
   the third prints only city and country (R7).
8. **Code and live-demo link pairs on project cards are already standard on peer-level
   career-switcher portfolios** (R5, R6). Neither page opened shows the reasoning behind a project —
   no case study, no trade-off. Opinion: links alone will not set this portfolio apart from these
   peers; the case study with a decision and a limit will.
9. **Routing by audience near the top** — a "what brings you here" menu (R4), two résumés (R6).
   Opinion: useful only when the audiences really differ; this portfolio has one job.

## Traps observed

1. **No contact route, or a hidden one.** No email or social link on the pages opened (R1); no email
   on the home page and a contact link only in the footer (R3); no general contact address (R4);
   social links only (S3). All four authors have an existing audience.
2. **Icon-only contact rows without visible labels** (R2).
3. **A home page first screen with no role and no proof** (R1, R2, S4).
4. **Self-rated skill percentages** (R6 About, S5).
5. **Numbers that depend on JavaScript:** four stat counters read "0+" in the text returned for the
   page (R6).
6. **The same site giving two different year counts** for the same background (R6: "5+" and "15+").
7. **Employer logos presented as clients** ("trusted by", R6) and a former-employer logo as the main
   trust signal on marketplace cards (R9).
8. **Skill walls:** a list mixing the web stack with office and analysis tools (R5); six stack groups
   on the home page (R6); an eight-category taxonomy (R7).
9. **A two-title identity in the headline** (R6) and a second, separate project section for the old
   career on the home page (R6).
10. **A phone number and personal email in plain page text** (R5).
11. **Audience size as proof** — follower and subscriber counts (R3, R4).
12. **Marketplace profiles never show a rate or hours per week, and their only action leads into the
    marketplace** (R7, R8, R9). Years per skill are shown on all three.

## What could not be verified

- Rendering-dependent properties of every row: actual first-viewport content, colour, type, motion,
  theme behaviour, mobile layout. Not observed.
- R1: what the "Auto" header control does.
- R3 and R6: the contact pages linked from the footer and header were not opened.
- R9: the Arc hire page is about 250,000 characters of text; only the first 100,000 were read.
- S1: employers (not named on the pages opened).
- Whether any marketplace profile shows a rate or weekly hours to a logged-in client. Only the
  public, logged-out view was read.
