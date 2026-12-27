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

## Next assignment

Phase 3 will map unrounded longitudes to Human Design gates and lines. Establish the wheel origin, ordering and boundary rules with independent examples before deriving chart properties. Flag near-boundary results where model uncertainty could change the assignment. Do not treat model agreement as proof of interpretative claims.

Gene Keys, visualizations, chart API and ChatGPT integration, then release verification remain ahead. No hosted app has been deployed.
