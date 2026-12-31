# Workflow

| # | Step | Skill | Output | Done when |
|---|---|---|---|---|
| 1 | Analyse requirements | architect | requirements.md | criteria are testable |
| 2 | Architecture | architect | architecture.md, ADRs | choices are justified |
| 3 | Data and API contracts | architect | data-model.md, api/ | contract validates. **User approves** |
| 4 | Frontend | frontend | UI against mocks made from the contract | builds, component tests pass |
| 5 | Backend | backend | API, migrations | contract and unit tests pass |
| 6 | Integrate | frontend + backend | mocks replaced | main journeys work end to end |
| 7 | Test | testing | qa/report.md | every requirement has a result |
| 8 | Fix and review | owners, then testing | fixes | no open high-severity issue |
| 9 | Document | all; architect assembles | docs/README.md | a newcomer can run it. **User approves release** |

- Steps 4 and 5 may run in parallel once the contract is approved.
- The release path is not decided. Work on a `feature_*` branch and ask before merging.
- A failure goes back to the owner of the artifact, not to whoever found it.
- Small change to an existing app: update the affected requirement and contract, then go straight to the owner and testing.
