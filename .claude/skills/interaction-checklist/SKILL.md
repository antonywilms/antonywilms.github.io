---
name: interaction-checklist
description: "Interactive-component checklist (every state designed, mouse, keyboard, touch and no-JS paths, edge cases, feedback, console). Use while writing or changing interactive behaviour (Alpine, HTMX, TypeScript islands, dialogs, tabs, demos), and when reviewing it."
user-invocable: false
paths:
  - "assets/**/*.ts"
  - "assets/**/*.js"
---

# Interaction checklist

Single source for this checklist: Claude applies it while writing the code, the `interaction-qa` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## For each interactive component

1. **States**: default, hover, focus, active, disabled, loading, empty, error, success — all designed, none accidental.
2. **Paths**: mouse, keyboard only, touch (Playwright mobile emulation), and with JavaScript disabled (progressive enhancement must still deliver the content).
3. **Edge cases**: double-click and rapid repeat, network failure mid-request (Playwright route abort), slow network (3G throttling), back/forward navigation after an HTMX swap, deep links to a specific tab, browser zoom.
4. **Feedback**: every action gives feedback within 100 ms; nothing silently fails; errors explain what to do next.
5. **Console**: no errors or warnings in the browser console; no CSP violations.

Write or extend the Playwright test that reproduces each bug you find, then report it with steps, expected and actual behaviour.
