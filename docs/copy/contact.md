# Contact (`/contact`) — V.3 script

V.3 script for the Contact page (plan section 7.1, decision D6: email and a booking link, no form).
Same conventions as `home.md`.

## Head

- `<title>`: "Contact · Antony Wilms" [profile.name]
- Meta description: "Email or book a call. Remote contract work, up to {weekly_hours} hours a
  week." [profile.availability]

## 0. Page

- `<h1>`: "Contact" [ui]
- "I am available for remote contract work in Python and Django." [profile.availability, profile.headline]
- Render verbatim: `profile.availability`. [profile.availability]
- The site is static (ADR-0008), so the HTML shows the hours in Brasília time only, as the fact
  states them. A later enhancement adds, with a small script, one line with the same hours in the
  reader's own time zone (browser `Intl`), for weekdays and Saturday; without the script the
  page is complete. Its wording is written and fact-checked with the Contact page item.
  [profile.availability]
- "I live in Curitiba, Brazil." [profile.location]

## 1. Email

- `<h2>`: "Email" [ui]
- Primary action: "Email me" → `mailto:{contact_email}` [ui]
- The address as plain, selectable text: "{contact_email}" [ui]
- "A first email helps most when it says what the project is, the stack, the hours a week you need,
  and your time zone." [ui]

## 2. Book a call

- `<h2>`: "Book a call" [ui]
- Action: "Book a call" → `{booking_url}` [ui]
- "Pick a time in my calendar." [ui]

## 3. More

- "Download my résumé (PDF)" → `/resume.pdf` · "GitHub" → `{github_url}` · "LinkedIn" →
  `{linkedin_url}` [ui]
