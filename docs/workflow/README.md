# Phase workflow

[Project home](../../README.md) · [Design](../design/README.md) · [Agent roles](../../AGENTS.md)

## Branch and implement

Start each phase from current main on a separate branch. For example, when starting astronomy work from a clean checkout, run

```sh
git switch main
git pull --ff-only origin main
git switch -c phase-2-astronomy
```

Resume an existing phase branch if work has already started. Define acceptance scenarios, assign file ownership and commit implementation and tests in reviewable changes.

## Verify before merging

Follow the [local setup](../../README.md#run-the-mcp-server). Run the full unit suite and exercise the actual interface. Add new unit cases and end-to-end scenarios for each phase. Keep existing regression coverage.

| Foundation scenario | Expected outcome | Check |
| --- | --- | --- |
| Inspect all 64 gates | Nine centres and 36 reciprocal channels | [Unit tests](../../test_engine.py) |
| Connect an MCP client | Discover get_gate_details | [Live client](../../smoke.py) |
| Request gate 10 | Centre G and partners 20, 34, 57 | Live client |
| Send 0, 65, true, 1.5, "1" or null | Each request returns a tool error | Live client |

For astronomy, include an independently sourced position, a 360° wraparound and a repeated local time. Record input, reference version, expected result, tolerance, observed result and discrepancy. Do not derive expected values from the implementation under test.

## Merge and report

1. Review the diff and run `git diff --check`. Update [progress](../../PROGRESS.md) with test evidence, limitations and next steps.
2. Push the phase branch. Review its changes against main and satisfy any required pull request checks. Resolve failures and rerun tests on the integrated changes before merging.
3. Merge the passing branch into main and push main if merging locally. Never force-push shared history.
4. Fetch origin and verify the merge on GitHub. For a local merge, compare `git rev-parse main` with `git ls-remote origin refs/heads/main`.
5. Inform the user after every phase. Include the branch, merge link, delivered features, unit and scenario results, outstanding risks and next phase. If blocked, state what remains local and what prevented completion.

Treat deployment as a separate milestone. Verify the hosted endpoint, privacy controls and rollback procedure before reporting a launch.

## GitHub commits with Codex

These are project conventions based on [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) and [OpenAI guidance for repository instructions](https://developers.openai.com/codex/guides/agents-md/).

1. Read the applicable AGENTS.md files, check the current branch and inspect `git status -sb`. Preserve unrelated edits, including changes already staged by another contributor.
2. Verify the Git identity locally before committing. Use the contributor's own [GitHub noreply address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) for privacy. Set it with `git config --local user.email "YOUR_GITHUB_NOREPLY_ADDRESS"` after replacing the placeholder. Keep GitHub email protection enabled.
3. Stage explicit paths. Review `git diff --cached` for unintended files, secrets and personal data. Run `git diff --cached --check` before committing.
4. Keep each commit focused on one change. Use a short descriptive subject such as `Reject ambiguous local birth times`. Explain the reason and verification in the body when helpful. Record only tests actually run.
5. Keep [project credits](../../AUTHORS.md) accurate when the scope of AI contributions changes. Preserve real contributor attribution. Avoid invented identities, signatures or claims of human review.
6. Follow the phase checks above before merging. If GitHub rejects a push with GH007, check both author and committer addresses across all unpublished commits. Correct affected local commits using the verified alias, compare the resulting files and retry without rewriting shared history.
