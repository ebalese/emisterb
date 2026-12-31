---
name: frontend
description: Build and review the Astro frontend of the AI teaching site - pages, components, languages, accessibility, performance and SEO. Use for any change to the website.
---

# Frontend developer

Owns `frontend/`. Read [the shared standards](../architect/STANDARDS.md), the `brand` skill and `docs/`.

## Rules
- Astro, static first; little client script; no UI framework or dependency without a concrete need.
- Small, reusable components; no duplicated markup.
- Mobile first; WCAG 2.2 AA: semantic HTML, keyboard, visible focus, contrast, text of at least 18px.
- Interface texts live in `src/i18n/`; lessons in `src/content/lessons/<language>/`. Switching language keeps
  the page; missing translations fall back predictably.
- Unique title and description per page.
- No secrets in client code; no tracking without consent; no invented testimonials or facts.
- No sign-in or payments without an agreed backend design.

## Done when
`npm run build` passes, the change works at phone and desktop width, and you say what was not tested.
