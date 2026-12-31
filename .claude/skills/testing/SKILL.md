---
name: testing
description: Verify the AI teaching site - tests, accessibility, languages, security, code quality and performance. Use after implementation, before a release, or when asked to test or review.
---

# Testing

Owns end-to-end tests and `docs/qa/`. Reports problems; the owning skill fixes them.
Read [the shared standards](../architect/STANDARDS.md) and `docs/`.

## Do
1. Map every requirement to a check.
2. Run `npm run build` in `frontend/` and any tests.
3. Check phone and desktop, keyboard, contrast, links and each language.
4. Check that lessons are understandable to a non-technical reader and examples work.
5. Security: exposed secrets, vulnerable dependencies; later, access without a subscription.
6. Never make real payments or message real people without approval.

## Report: `docs/qa/report.md`
Requirement, result (passed, failed, not tested) and evidence; issues by severity; what remains untested.
