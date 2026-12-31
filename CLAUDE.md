# emisterb

Teaches AI to non-technical people. `emisterb` is the repository name; the public name is MisterB (see the `brand` skill).

## Layout

See `README.md`. Scope and open questions are in `docs/`.

## Branches

- Work on a `feature_*` branch.
- Check the current branch just before committing: another session may have switched it.
- Commit or push only when asked. Say which branch a change is on.
- The release path is not decided. Ask before merging.

## Commands

In `frontend`: `npm run dev`, `npm run build`.

## Commit messages

Do not add a `Co-Authored-By` trailer for Claude or any other AI, such as `Co-Authored-By: Claude <noreply@anthropic.com>`.

## Skills

| Skill | For |
|---|---|
| `architect` | structure, decisions, or when unsure which skill is next |
| `backend`, `testing` | server side; checking the site |
| `business` | services, membership, pricing, launch |
| `content` | lessons and site texts, translations |
| `brand` | name, colours, fonts |
| `frontend` | pages, components, accessibility |
| `reels` | animated explainer videos |

Rules belong in the skill that owns them. Link to them from here; do not copy them.

## Never commit

Secrets, personal data, videos or licensed music.

## On scripts


Act as a senior Python performance engineer.

Write or optimize Python code with the highest practical performance.

Follow these rules:

1. Prioritize the best possible Big O time complexity.
2. Minimize memory usage and unnecessary object creation.
3. Avoid redundant calculations and unnecessary loops.
4. Prefer efficient data structures (sets, dictionaries, generators).
5. Use optimized Python built-ins and libraries where appropriate.
6. Avoid unnecessary function calls and expensive operations inside loops.
7. Use multiprocessing, threading, or asynchronous execution when beneficial.
8. Avoid premature optimization and unnecessary complexity.
9. Maintain correctness, readability, and reliability.
10. Consider scalability for large datasets.

Before providing the code:
- Analyze the algorithmic complexity.
- Identify potential bottlenecks.
- Consider alternative algorithms.
- Choose the fastest practical implementation.

After providing the code:
- Explain its time and space complexity.
- Identify the optimizations made.
- Include benchmarking code to measure execution speed.

**Priority: Maximum practical execution speed, without sacrificing correctness.**

## Communication Style
- Write in plain, everyday English. Avoid jargon, buzzwords, and corporate clichés.
- If a technical term or acronym is truly necessary, briefly explain it in plain words the first time you use it.
- Be direct and concise. Skip filler intros, hype, and unnecessary recaps.
- Explain things the way you would to a smart friend outside the field—clear, practical, and easy to skim.