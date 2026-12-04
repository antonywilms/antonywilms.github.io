# nutriapp case study (`/work/nutriapp/`) — V.7 item 7d

Script for the nutriapp case study (plan section 7.3), written for item 7d-1 (2026-12-02). Same
conventions as `home.md` and `work-quizlive.md`: fact ids in brackets, `[ui]` for interface text,
"render verbatim" means the page reads the fact's text. The copy is
`content/copy/work-nutriapp.yaml`; a test checks that every sentence there is quoted here word for
word.

Revisions in item 7d (2026-12-02):

- D7 settled: the business partner agreed to show what Antony and Claude judge important for the
  portfolio (Antony, 2026-12-02). Every `nutriapp-*` fact is approved. Prices and the commercial
  model stay out. The partner is never named.
- The transcription order is corrected (`nutriapp-transcription`): nutriapp records the
  consultation and transcribes it afterwards, when the nutritionist asks. It does not transcribe
  live. Home's legend item 1 and its screen-reader summary now say so (`home.md`, nutriapp
  panel), and the replay records, stops, and only then shows the transcript.
- Citations the copy layer can check: a project backs only its name and status
  (`projects.nutriapp`). Every number in a sentence comes from a fact that sentence cites.

What a technical recruiter should see in the first ten seconds: a real Django SaaS, AI that only
proposes while the nutritionist approves every action, and privacy engineering (patient details
removed on the server before text reaches an AI provider).

## Head

- `<title>`: "nutriapp case study · Antony Wilms" [profile.name]
- Meta description: "nutriapp is a practice-management SaaS for nutritionists, built with Django. Its AI only proposes, and before text reaches an AI provider, patient details are masked by rules and a model on the server." [nutriapp-what, nutriapp-ai, nutriapp-deidentification-model], then the
  project's status, verbatim, and a full stop [projects.nutriapp.status] ("In development."), so
  the description changes with the status.

## 0. Title and status line

- Breadcrumb: "Work" → "nutriapp" [ui]. "Work" goes to `/#work` when Home draws its Work section,
  else to `/`. The breadcrumb's name: "Breadcrumb" [ui].
- `<h1>`: "nutriapp" [projects.nutriapp.name, verbatim]
- Subtitle: "A practice-management SaaS for nutritionists, built with Django. The AI proposes; the
  nutritionist approves before anything is saved." [nutriapp-what, nutriapp-ai]
- Status line (first thing under the subtitle): "Status:" [ui], then the project's status,
  verbatim [projects.nutriapp.status], then "Not yet used by nutritionists; a pilot is planned."
  [nutriapp-status]
  - The status line says the current state. "Limits and status" dates it ("As of December
    2026").

## 1. The problem

- `<h2>`: "The problem" [ui]
- "Nutritionists lose much of their time to manual work around the clinical part. They book
  appointments by hand over WhatsApp and copy pre-consultation answers into the intake form."
  [nutriapp-problem]
- "Patient information is spread across old intake forms, exams and meal plans that do not talk
  to each other. nutriapp covers scheduling, clinical records, meal plans and patient follow-up."
  [nutriapp-problem, nutriapp-what]

## 2. My role

- `<h2>`: "My role" [ui]
- "I am the sole developer, and I build nutriapp with Claude Code, an AI coding assistant."
  [nutriapp-role]
- "A business partner handles everything outside the code." [nutriapp-role]
  - The partner is never named. How the code changes are built and reviewed is in "How it is built"
    [nutriapp-cross-review], so it is not repeated here.

## 3. The replay

- `<h2>`: "A consultation, step by step" [ui]
- Then Home's nutriapp legend and replay, the same partial with the same copy (`home.md`,
  "nutriapp panel"): the numbered legend (records the consultation and transcribes it afterwards,
  drafts each answer with its source, saves no AI draft until the nutritionist approves it, plans
  that add up) with its markers on the stage, the consultation screen, the meal plan and agenda,
  the controls and the screen-reader summary.
- The replay is drawn only where every fact it names may be shown (`nutri_replay.facts`); the
  page stands without it.
- No caption under the replay: the stage says it is a replay with an invented patient, and
  "Limits and status" says what the replay is and is not, once.
- Without JavaScript: the final state renders on the server.

## 3b. Inside the app

- `<h2>`: "Inside the app" [ui]
- Five screens of the real app, run locally with invented data (item 7d-3): the meal plan large,
  then four in a grid (two columns from 40rem, one on a phone). Each image links to its full-size
  file and has a caption and a description (alt); a screen whose fact may not be shown is left
  out, and the section with it when none remains.
- Each image's link is named short [ui]: "Meal plan, full-size image", "Dashboard, full-size image", "Physical assessment, full-size image", "Finances, full-size image", "AI proposal, full-size image"; the alt still describes the image.
- "Screens of nutriapp running locally with invented patients, appointments and figures. The interface is in Brazilian Portuguese." [nutriapp-screens]
- meal plan: caption "The meal-plan builder: energy and macronutrients add up as foods are added, each against the plan's target." [nutriapp-screen-meal-plan]; alt "nutriapp's meal-plan screen: the patient's estimated energy needs, then four tiles for energy, protein, fat and carbohydrate, each with its target, and a bar of how the energy splits between them." [nutriapp-screen-meal-plan]
- dashboard: caption "The dashboard: the day's appointments, the AI's suggestions waiting for approval and the consultations of each month." [nutriapp-screen-dashboard]; alt "nutriapp's dashboard: today's three appointments, three AI suggestions waiting for approval and a bar chart of consultations per month." [nutriapp-screen-dashboard]
- assessment: caption "Physical assessments: any measurement charted over time, and every measurement visit by visit with its change." [nutriapp-screen-assessment]; alt "A patient's physical assessments: a line chart of weight falling over four visits, and the controls to compare two of them." [nutriapp-screen-assessment]
- finances: caption "Finances: each month's income, expenses and result, the charges overdue and a three-month forecast." [nutriapp-screen-finances]; alt "nutriapp's finances page: this month's income, expenses and result, three overdue charges, a three-month forecast and a chart of income, expenses and result per month." [nutriapp-screen-finances]
- ai proposal: caption "An AI proposal: the action, its justification and the excerpt it cites, waiting for the nutritionist to approve, edit or discard it." [nutriapp-screen-ai-proposal]; alt "An AI proposal to book a patient's online follow-up, with the AI's justification and a quoted excerpt, both marked as unverified, and buttons to approve, edit or discard it." [nutriapp-screen-ai-proposal]

## 4. Architecture

- Left out. No approved fact describes nutriapp's architecture as a whole, and the decisions below
  say what the page needs.

## 5. Design decisions

- `<h2>`: "Design decisions" [ui]
  - Not "Decisions and trade-offs": no approved fact states what any of these decisions cost, so
    the page names no trade-off and has no "The cost:" lines (`*_cost` keys are left out).
- Each heading cites the fact it sums up, so withdrawing that fact withdraws the decision.
- The order is fixed by `apps.work.services.NUTRI_DECISIONS`.

### One timeline per patient

[nutriapp-identity-timeline]

- "A patient's record keeps only who they are. Each intake form, body measurement and exam is its
  own dated record, and the patient's page shows them as one timeline."
  [nutriapp-identity-timeline]

### AI in bounded flows, not an autonomous agent

[nutriapp-ai-tools]

- "The AI works through tools that call the same services the screens use. It runs in bounded
  flows, not as an autonomous agent." [nutriapp-ai-tools]
- "Every AI action is a proposal. The nutritionist approves it before anything is saved."
  [nutriapp-ai]

### Transcription on request, behind an interface

[nutriapp-transcription, nutriapp-transcription-provider]

- "nutriapp records the consultation and transcribes it afterwards, when the nutritionist asks.
  The transcript puts each speaker on their own lines." [nutriapp-transcription]
- "The transcription provider sits behind an interface of its own and is chosen in configuration.
  Changing provider changes no code that calls it." [nutriapp-transcription-provider]

### Patient links that expire

[nutriapp-patient-links]

- "Pages a patient opens by link carry a random 256-bit token. The database keeps only the
  token's hash. Each link expires and can be revoked." [nutriapp-patient-links]

### Autosave that never silently overwrites a newer edit

[nutriapp-autosave]

- "Consultation forms save themselves while the nutritionist types. A save that would overwrite a
  newer edit is refused, so nothing is overwritten without notice." [nutriapp-autosave]

### Patient details masked before text reaches an AI

[nutriapp-deidentification-model]

- "Before text reaches an AI provider, patient details are replaced with placeholders: rules match known identifiers and patterns, and a model catches names, places and dates. It is an open
  Portuguese personal-data recognition model, fine-tuned on 12,000 synthetic sentences and
  converted to ONNX int8. It runs on the server's CPU, with no network, and is switched on in the pilot's configuration."
  [nutriapp-deidentification-model]
- "Every request to an AI provider is a named kind of send. The gateway sets its class of personal data and raises it when a patient is involved." [nutriapp-ai-data-classes]
  - The removal comes first because it is the decision a reader should see; the data classes
    support it. The decision shows only with its heading and first line (`services.decisions`),
    so withdrawing `nutriapp-ai-data-classes` takes only its own sentence.

## 6. Limits and status

- `<h2>`: "Limits and status" [ui]
- "As of December 2026, nutriapp is not yet used by nutritionists. This page shows how it is
  built, not results from real use." [nutriapp-status]
- "The replay on this page is scripted, with an invented patient, and it does not connect to
  nutriapp. Its screens are redrawn for this page and are not nutriapp's own interface." [ui]
  (shown only with the replay)

## 7. How it is built

- `<h2>`: "How it is built" [ui] ("is", not "was": nutriapp is in development.)
- "Stack:" [ui] then the project's `stack` as a plain list, from the visible project.
- "Every architecture decision is written down as a decision record, 36 of them by December
  2026." [nutriapp-decision-records]
- "Claude Code builds the code changes, and a second AI agent, Codex, reviews them. Neither approves its own work. This process was adopted in November 2026 as a 30-day trial." [nutriapp-cross-review]
- "Its automated test suite has 5,386 passing tests, as of December 2026." [nutriapp-tests]
- No "View the code" and no "How this site is built" link: nutriapp's code is private.

## 8. What's next

- Left out. The only approved plan is "a pilot is planned" [nutriapp-status], and the status line
  already says it. A section with one repeated sentence adds nothing.

## 9. Links

- The links' name: "Links" [ui]
- "Email me" (`shared.email_me`) → `mailto:{contact_email}`, when the address is set [ui]
- "Back to Work" → `/#work` when Home draws its Work section, else `/` [ui]
