# Shared standards (all skills)

The project's own conventions (CLAUDE.md, linters, existing code) override this file.

## Ownership

| Artifact | Owner | Others |
|---|---|---|
| `docs/requirements.md`, `architecture.md`, `adr/`, `api/`, `data-model.md` | architect | read; raise change requests |
| `docs/business/` | business | read; raise change requests |
| `frontend/` | frontend | read |
| `backend/`, migrations | backend | read |
| end-to-end tests, `docs/qa/` | testing | read |
| `docs/STATUS.md` | all, own rows only | |

Unit and component tests belong to whoever writes the code. An existing application keeps its own folder names.

## Naming

- Follow the language's usual style in code.
- API paths: plural kebab-case nouns (`/session-types`). JSON fields: camelCase. Database: snake_case.
- One term per concept, the same in data model, API, code and UI.
- Requirements `R1`, issues `Q1`, decisions `ADR-001`.

## Code

- Modular code (architect skill, "Modularity"): small modules with one responsibility and a clear interface;
  no dead code; comments explain why.
- Formatter and linter pass. Dependencies are pinned by a lock file and justified.
- Errors are handled or passed on, never swallowed.

## Security and privacy

- No secrets in the repository; configuration comes from the environment, with an `.env.example`.
- Validate all input on the server. Authorise every request, per object. Deny by default.
- Collect the minimum personal data. Keep it out of logs, URLs and analytics.
- Test data is invented. Never use real client data outside production.

## Documentation and delivery

- Update the docs in the same change as the code.
- Every handoff states: what changed, how to run it, what was tested, what was not.
- Never report a check as passed unless it was run.
- Work on a `feature_*` branch. The release path is not decided: ask before merging. Commit or push only when the user asks.
- Deploying, deleting data, spending money and messaging real people need the user's approval.
