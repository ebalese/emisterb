# QA report, 2026-12-31 (branch `feature_site`)

| Requirement | Result | Evidence |
|---|---|---|
| R1 sample lesson without sign-up | passed | static page built at `/lessons/first-question/`; home links to it |
| R2 plain language, one task per lesson | not tested | needs review by non-technical readers |
| R3 other languages | not built | English only |
| R4 lessons in chosen language after subscribing | not built | needs a backend |
| R5 MisterB name, only built things presented | passed | page titles and text of the build; old name absent |

Also run: `npm run build` passed; no broken internal links; text, muted and accent colours have 9:1 or higher contrast on the page background.

Not tested: visual layout at phone and desktop width, keyboard use in a browser, screen reader, the example prompts in an AI tool.

Dependency audit (`npm audit`): open. It reports vulnerabilities in Astro 5, rated up to critical; the fix is a major upgrade.
