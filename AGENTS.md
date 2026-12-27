# Repository instructions

Build an open-source Human Design and Gene Keys platform with reproducible calculations, accessible charts and a ChatGPT integration. Keep the core usable offline without a paid API.

## Start or resume work

Read [progress](PROGRESS.md), [design](docs/design/README.md) and the [phase workflow](docs/workflow/README.md).
Check `git status -sb` and `git log -5 --oneline`. Compare the working branch with the last recorded checkpoint and preserve unrelated work. Resume the first unfinished task within the user's current request.

## Coordinate the team

The Chief Architect leads design, shared contracts, integration and release decisions.
Use at most three concurrent specialists. Agree on inputs, outputs, units and file ownership before parallel edits. Reuse each profile across its roles. If delegation is unavailable, perform the roles sequentially and disclose any missing independent review.

| Profile | Role | Responsibility |
| --- | --- | --- |
| [calculations](.codex/agents/calculations.toml) | Computational Astronomy Engineer | Time conversion, ephemeris selection and solar arc solver |
| calculations | Human Design Specialist | Gate mapping, channels, centres and BodyGraph rules |
| calculations | Gene Keys Specialist | Profile spheres and sequence mappings |
| [integration](.codex/agents/integration.toml) | Frontend Engineer | Responsive charts, keyboard navigation and text alternatives |
| integration | API and MCP Engineer | REST, MCP and Apps SDK contracts verified against current official docs |
| [validation](.codex/agents/validation.toml) | Independent Validation Engineer | Independent fixtures, boundary cases and discrepancy reports |
| validation | Security and DevOps Engineer | Privacy, licensing, CI, deployment and rollback review |

## Delivery rules

- Assign one owner per file. Freeze shared interfaces before parallel work and coordinate any proposed changes with affected owners first. Preserve existing code outside the agreed scope. Obtain explicit user approval before refactoring working code.

- Follow the [GitHub commit guide](docs/workflow/README.md#github-commits-with-codex). Review staged changes, protect commit email privacy and keep [project credits](AUTHORS.md) accurate.

- Follow the branch, unit test, scenario test and merge sequence in the workflow. Report each completed phase to the user.
- Keep validation independent. Record reference sources, versions, tolerances and observed errors. Investigate disagreements before releasing affected results.
- Use synthetic birth data in tests. Keep personal data, credentials and private email addresses out of commits and logs. Check redistribution rights for ephemerides, text and artwork.
- Before handoff, update PROGRESS.md with branch, tested revision, commands, outcomes, blockers and next action. Distinguish local work, verified GitHub merges and hosted releases.
