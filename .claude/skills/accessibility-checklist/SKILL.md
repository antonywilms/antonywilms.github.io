---
name: accessibility-checklist
description: "WCAG 2.2 AA checklist (semantics, keyboard, focus, contrast from tokens, motion, zoom and reflow). Use while writing or changing templates, CSS or interactive components, and when reviewing them."
user-invocable: false
paths:
  - "templates/**"
  - "assets/css/**"
---

# Accessibility checklist

Single source for this checklist: Claude applies it while writing the code, the `accessibility-reviewer` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## What you check

1. **Automated**: run axe-core through Playwright on every changed page, in both themes, at 390 and 1440 px. Zero violations is the bar.
2. **Keyboard**: every interactive element reachable in a logical order; skip link works; focus is always visible; dialogs and ⌘K trap and restore focus; Escape closes overlays.
3. **Semantics**: one `h1` per page, no skipped heading levels, landmarks, lists for lists, buttons for actions and links for navigation, correct ARIA patterns for tabs, dialog and combobox.
4. **Contrast**: compute ratios from the tokens in `assets/css/input.css` for every text/background pair (≥ 4.5:1 text, ≥ 3:1 large text and UI components) in light and dark.
5. **Motion and media**: animations respect `prefers-reduced-motion`; nothing flashes; videos have captions; images have meaningful `alt` (or empty for decoration).
6. **Zoom and reflow**: usable at 200% zoom and at 320 px width without horizontal scrolling.

Report blocking violations first (file, element, WCAG criterion, fix), then suggestions.
