# Human Design & Gene Keys

Look up any of the 64 Human Design gates, its centre and its possible channel partners. The Python engine works offline. A local Model Context Protocol (MCP) server exposes the same lookup to compatible clients.

**Phase 1** covers 9 centres and 36 channels. The mapping still needs independent source review. See the local chart studio below for the later phases.

**Phase 2** adds [offline birth and design calculations](docs/astronomy/README.md) through Python. The MCP endpoint still serves gate lookup only.

## Try a lookup

From the repository root with Python 3.12, run this without installing dependencies.

```sh
python -c 'from engine import gate_details; print(gate_details(10))'
```

```text
{'gate': 10, 'centre': 'G', 'partners': [20, 34, 57]}
```

Gate 10 can connect to gates 20, 34 and 57. This result alone cannot tell you which channels are active in a person's chart.

## Run the MCP server

On macOS or Linux, use two terminals in the repository root. On Windows, use
`.venv\Scripts\python.exe` wherever the commands use `.venv/bin/python`.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python server.py
```

Keep the first terminal open. In the second, run the client check.

```sh
.venv/bin/python smoke.py
```

Expect `MCP discovery, gate lookup and invalid inputs passed`. Stop the server with Ctrl+C.
If the client cannot connect, check the first terminal for errors and confirm port 8000 is available.

For a local MCP client, select Streamable HTTP and connect to
`http://127.0.0.1:8000/mcp`. Call `get_gate_details` with `{"gate": 10}`.
Use an integer from 1 through 64. The server needs no birth data or API key.

## Project guides

- [Design](docs/design/README.md) covers the architecture, data contract and planned chart experience.
- [Workflow](docs/workflow/README.md) explains branches, tests, merges and phase reports.
- [Agent instructions](AGENTS.md) assign responsibilities and describe session recovery.
- [Progress](PROGRESS.md) records current limits and next assignments.

See [project credits and Codex disclosure](AUTHORS.md) for how the foundation was written.

Released under the [MIT license](LICENSE).

## Human Design in Python

With the [dependencies installed](#run-the-mcp-server), try a synthetic chart.

```python
from datetime import datetime
from human_design import calculate_chart, connection
from cycles import transit, return_time

chart = calculate_chart(datetime(2024, 3, 21, 5, 45), "Asia/Kathmandu")
print(chart["profile"], chart["cross"], chart["graph"]["type"])
print([c for c in chart["graph"]["channels"] if c["status"] == "defined"])
```

The two halves of each channel follow the order in its gates list. Personality is black, Design red, both striped, inactive white. Only completed channels define centres. Open means no active gate. Undefined means some activation without a completed channel. A hanging half is local to its channel.

Use connection(first, second) on two chart results for a composite. Call transit with an aware datetime. Pass an aware birth instant and solar_return, saturn_return or uranus_opposition to return_time for the first direct crossing. Convert that UTC result to a naive UTC reading before calling calculate_chart with zone UTC. Retrograde repeats and Chiron are excluded.

[Validation notes](docs/hd-reference.md) cover reference limits. Crosses use angle and ordered Sun/Earth gates. Named cross catalogues, colour, tone, base, variables and their interpretations remain unsupported. Review flagged line boundaries before interpreting a profile. These are interpretative conventions with no established scientific predictive validity.

## Gene Keys

Pass the calculated chart to `gene_keys.profile(chart)`. Each of the 11 spheres records its activation side, planet, key number (gate), line and boundary flag. Follow the ordered names in sequences to explore Activation, Venus and Pearl. Shared spheres refer to the same calculation, including Life's Work / Brand and Core / Vocation. See the [mapping review](docs/gene-keys.md). No proprietary readings are included.

## Local chart studio

Run `python webapp.py` with the installed dependencies. Visit http://127.0.0.1:8000 and choose New chart. Stop the gate-only server first because it uses the same port. Inner Atlas is a working title.

The sample uses synthetic data. Enter the local time and select an IANA zone. The optional birthplace does not infer a zone. Click or keyboard-select a gate, centre, channel or planetary row. Filters affect channel halves. Gene Keys shows each path in reading order. Transits use UTC and Compare lists combined channels with each person's contribution. Print the visible view or download the underlying JSON. Handle exports as sensitive data.

For browser regression checks install Playwright and Chromium separately and run `python browser_scenarios.py` against the running studio. The script uses Chromium on PATH or the Playwright installation. Neither is required for normal use.

## Local integrations

- [Chart MCP tools and interactive component](docs/mcp-guide.md) run separately from the original gate lookup. Start with `python chart_mcp.py --port 8101` and connect to http://127.0.0.1:8101/mcp.
- [REST API](docs/api-guide.md) provides five endpoints and OpenAPI. Run `python api.py` and visit http://127.0.0.1:8002/openapi.json.

Both services are for a trusted local machine. Hosted ChatGPT verification and public submission remain pending.
