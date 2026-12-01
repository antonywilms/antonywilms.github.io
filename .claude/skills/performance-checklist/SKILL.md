---
name: performance-checklist
description: "Performance budget and checks (Lighthouse targets, Core Web Vitals, JS and CSS size, images, fonts, N+1 queries, caching, HTMX partials). Use when adding assets, images, fonts or scripts, when a page or component is finished, and when reviewing performance."
user-invocable: false
---

# Performance checklist

Single source for this checklist: Claude applies it while writing the code, the `performance-reviewer` agent preloads this skill, and Codex reads this file in the first review pass (`AGENTS.md`). While building, apply each item to the code you are writing; do not wait for the review to find it.

## Budget (blocking)

- Lighthouse ≥ 95 in Performance, Accessibility, Best Practices and SEO, mobile profile, on every page.
- LCP < 2.0 s, CLS < 0.05, INP < 200 ms.
- Initial JavaScript ≤ 100 KB compressed; CSS ≤ 50 KB compressed.
- Images in AVIF/WebP with explicit dimensions and `loading="lazy"` below the fold; fonts subset and preloaded.

## Also check

- Server: no N+1 queries (use `django-debug-toolbar` or `assertNumQueries` in tests); response time of the home page < 100 ms server-side.
- Caching: hashed static files with far-future cache headers (WhiteNoise manifest); HTML not cached when it contains drafts.
- HTMX requests return small partials, not full pages.

Run Lighthouse for real (`npx @lhci/cli autorun` once configured) and report the numbers, then the fixes in order of impact.
