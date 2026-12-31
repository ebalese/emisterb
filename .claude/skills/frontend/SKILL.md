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

## Imagery
- The home page shows a photorealistic object, not a flat drawn graphic (owner, 2026-12-31). Today it is a render:
  `frontend/scripts/render_hero.py` writes `src/assets/hero-sphere.webp`.
- Standard for every generated or rendered image, in the owner's words: "indistinguishable from a genuine
  high-resolution photograph taken in the real world. Photorealistic, natural, lifelike."
  - Keep the original subject, composition, pose and important details.
  - Natural light and shadows; real materials, textures and imperfections; skin with pores, where there are people.
  - Accurate anatomy, proportions and perspective; realistic depth of field and colour grading; subtle details
    of a real environment.
  - Avoid plastic-looking surfaces, excessive smoothness, artificial sharpness, unrealistic reflections,
    distorted details and a CGI look.
- Never present a generated image as evidence of a real person, event or result.
- Keep images light: WebP, sized for the page.

## Done when
`npm run build` passes, the change works at phone and desktop width, and you say what was not tested.
