# ChatGPT app launch

## Phase 1 · Gate lookup

The local MCP server exposes get_gate_details. Its manual table still needs independent source verification. A partner indicates a possible connection. No chart activation is inferred.

## Phase 2 · Offline astronomy

Branch `phase-2-astronomy`. The [Python interface](docs/astronomy/README.md) returns birth and design positions. The original gate lookup, server and client check are unchanged. No birth information is exposed through MCP.

| Owner | Files |
| --- | --- |
| Calculations | solar_system.py and its unit tests |
| Integration | birth_time.py and its unit tests |
| Validation | test_ephemeris_reference.py and docs/reference.md |
| Lead | birth_sky.py, end-to-end tests, dependencies and project guides |

Verified revision `48fbed8` with `python -m unittest` in two Python 3.12 environments (23 passing tests each) and `python smoke.py` against the live local server. The [independent comparison](docs/reference.md) passed for eight dates. The largest sampled Moon discrepancy was 0.018803° in 2100. This can affect boundary assignments.

## Phase 3 · Human Design

Branch phase-3-human-design. Calculations owns bodygraph.py, integration owns cycles.py, validation owns test_hd_reference.py and the lead owns activations.py and human_design.py. Run python -m unittest (39 passing) and python smoke.py against server.py (passed). See [independent validation](docs/hd-reference.md) for the 0.041667° wheel discrepancy. No named cross catalogue, advanced variables or Chiron support. Next is the Gene Keys profile.

## Phase 4 · Gene Keys

Branch phase-4-gene-keys. Calculations owns gene_keys.py and its tests. Validation reviewed the [sources](docs/gene-keys.md). The lead tested a synthetic Kathmandu birth across all three paths. All 43 tests and the live MCP check passed. Next is the interactive chart interface.

## Phase 5 · Local chart studio

Branch phase-5-visualizations. Integration owns web/graph.js, calculations owns webapp.py and the lead owns the UI and browser scenarios. Desktop (1366 px) and mobile (390 px) scenarios passed, including keyboard gate selection, all filters, sequence counts, a repeated hour, comparison and export. No geocoding or public hosting. Next is REST and MCP.

## Phase 6 · Local integration

Branch phase-6-chatgpt-integration. Integration owns chart_mcp.py and widget.html, validation owns api.py and the lead tested a simulated host. All 53 tests and the original MCP smoke test passed. The Playwright widget scenario verified initialization, nine centres and both sets of 13 activations. REST success schemas are generic JSON objects. Real ChatGPT rendering, HTTPS and public review remain unverified. Next is release preparation.

## Phase 7 · Packaging and hosting (not finished)

To continue in a new chat, say "Continue Inner Atlas from PROGRESS.md. Resume at the first unverified step."

Merged into main in pull request 4. There are two containers: the chart website (`Dockerfile`) and the MCP server for Google Cloud Run (`cloudrun/Dockerfile`, started by `serve.py`).

Tested commit `59bd7b2`, 29 December 2026. All 55 unit tests, the live MCP check and both container checks passed on GitHub. The MCP container check covers startup on port 8080, all five tools, the widget file, a bad gate number and two unknown host names, which are refused with HTTP 421.

An earlier Cloud Run start failed because the source files could be read only by their owner and the container does not run as root. The container now gives those files to the user it runs as. The check removes the read permission first, so the same fault would fail the build.

The staging service on Cloud Run is private. All five tools and the widget file answered there. It now runs commit `6b1b05e` from the match-jovian-nodes branch, deployed on 29 December 2026.

First chart in the real ChatGPT, 29 December 2026: passed. India's Independence (15 August 1947, 00:00, Asia/Kolkata) gave Manifesting Generator, Sacral authority, profile 3/5, single definition and channels 7-31, 20-34 and 23-43. The Centres, Personality and Design tabs all worked and matched the server's own answer. ChatGPT's written summary first called the Root centre defined and then corrected itself, so read the widget, not the summary. Its node lines used the mean node and have since been corrected. The service was public only for this test and is private again.

Moon's nodes corrected, 29 December 2026, in pull request 5 (branch match-jovian-nodes). The first comparison with Jovian Archive showed we used the mean node, which gave one of five charts the wrong type. The true node matches all 130 gates and lines. See [the check](docs/jovian-check.md). The same five charts were then run on the staging service, and all 130 matched there too. The widget has not been opened in ChatGPT since this change.

Left to do, in order:

1. Merge pull request 5 if it is still open. Staging already runs its calculation code.
2. Add access limits and a privacy notice before any public launch.
3. Make the chart reply smaller. It is about 20 KB because the same data is sent twice.

## ChatGPT answer checks

Branch `chatgpt-evals`, commit `7642837`, based on `match-jovian-nodes` at `c2e030e` while PR #5 was open.
`python -m unittest` passed all 57 tests, including the four chart answer keys.
`python3 .github/scripts/check_personal_details.py c2e030e HEAD` passed locally with the private word list unavailable.
Check CI for the private list. The 24 manual ChatGPT attempts and independent review are pending.
Follow [the instructions](evals/README.md) and record actual scores in the empty results table.

On `chatgpt-evals` at `5ce2976`, `python -m unittest test_evals test_jovian` passed all three tests. Four chart cases match the saved Jovian data using our graph rules for channels and centres. The other four check behavior. Fresh chart generation and manual ChatGPT scoring remain unverified.
