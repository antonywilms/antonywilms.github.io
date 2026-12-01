---
name: ui-checklist
description: "Visual-consistency checklist against the design tokens (colour and button hierarchy, type scale, spacing, component reuse, placement). Use while writing or changing templates or CSS, and when reviewing them."
user-invocable: false
paths:
  - "templates/**"
  - "assets/css/**"
---

# UI consistency checklist

Single source for this checklist: Claude applies it while writing the code, the `ui-consistency-reviewer` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## What you check

1. **Tokens only**: no hex/rgb/oklch literals, no `style=""` and no arbitrary values (`mt-[13px]`) outside `assets/css/input.css`. Grep for them and list every hit.
2. **Colour hierarchy**: neutrals dominate; the accent marks the single most important action or detail on a screen. Two accent elements competing on one screen is a blocking finding.
3. **Button hierarchy**: at most one primary action per section; secondary and tertiary actions are visibly quieter.
4. **Type scale and spacing**: the same level of information uses the same size and weight everywhere; spacing follows the scale.
5. **Component reuse**: repeated markup (card, chip, button, section header) comes from `templates/components/`; near-duplicate class strings across templates signal a missing component.
6. **Placement**: recurring elements (navigation, CTAs, back links) sit in the same place on every page.
7. **Employer logos (D17, ADR-0006)**: only on the career timeline, beside the company name in text; the official SVG with its drawing unchanged, single-colour through `currentColor` (no fill colours of its own, so it follows light and dark), as tall as the text beside it, with descriptive alt text, about 2 KB, and the page still under 200 KB. A recoloured or redrawn logo, a logo row or a logo without its name is blocking.

Separate **blocking** from **suggestions**; be concrete (file, line, what a visitor would experience).
