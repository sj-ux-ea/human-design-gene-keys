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

## Phase 7 · Packaging (not finished)

Branch phase-7-deployment, not merged. It adds a Dockerfile for the chart website and a test that runs it with invented birth times. The latest container test on GitHub passed. Left to do: merge the branch, check the widget in the real ChatGPT, and decide whether to host anything. Hosting needs HTTPS, access limits and a privacy notice first.
