# Local chart tools

From the repository root with the project environment active, run

```sh
python -m unittest test_chart_mcp
python chart_mcp.py
```

Use a Streamable HTTP client with `http://127.0.0.1:8001/mcp`. If the port is busy, run `python chart_mcp.py --port 8101` and update the client URL. The gate-only server remains separate. The test starts its own temporary loopback service and exercises discovery, resource reads, calculations and invalid requests.

## Inputs and results

Call `tools/list` for JSON schemas. A synthetic birth object is `{"local":"2000-01-01T12:00","zone":"UTC"}`. Use the actual IANA zone and a known local clock time with optional seconds. For repeated times add integer `fold` equal to 0 for the earlier occurrence or 1 for the later one. Skipped times fail. UTC dates must be in 1900–2100. Do not guess missing inputs.

| Tool | Arguments | Structured result |
| --- | --- | --- |
| calculate_human_design_chart | birth object under `birth` | Activations, graph, profile, cross and warnings |
| calculate_gene_keys_profile | birth object under `birth` | Spheres and sequence paths |
| calculate_transit_chart | `{"instant":"2000-01-01T12:00Z"}` | Body activations at a UTC time |
| calculate_connection_chart | Birth objects under `first` and `second` | Combined channels, centres and links |
| get_gate_details | `{"gate":10}` | Centre and partner gates |

Only use authorized birth records. This process uses no remote calculations or data store. It suppresses normal request logs and masks tool validation errors. Clients may retain requests and results, including sensitive derived data. Treat symbolic interpretations as reflective material. Near-boundary assignments and historical clock rules need extra review.

## Component and release checks

The chart tool links `_meta.ui.resourceUri` to `ui://widget/chart-v1.html` with MIME type `text/html;profile=mcp-app`. The embedded component uses the MCP Apps initialization handshake and renders `ui/notifications/tool-result` structured content. It offers keyboard-accessible buttons for centre status and both activation lists. No external scripts or resource requests are needed.

The live test reads the template. Before release, test rendering and focus in a compatible host, verify both activation views against the result, and inspect narrow screens and updates. A local loopback server cannot be reached by hosted ChatGPT. A public release still requires a reviewed HTTPS deployment, origin and host controls, access policy, rate limits, privacy disclosures, widget domain configuration, host verification and submission approval. Do not expose this development process directly.

See the [Apps SDK reference](https://developers.openai.com/apps-sdk/reference/), [ChatGPT UI guide](https://developers.openai.com/apps-sdk/build/chatgpt-ui/) and [MCP Apps specification](https://github.com/modelcontextprotocol/ext-apps/blob/main/specification/2026-01-26/apps.mdx).

For a local synthetic host check, run this from the repository root. The first interpreter uses the project dependencies. The second needs Playwright and Chromium.

```sh
.venv/bin/python -c 'import json,chart_mcp as m; print(json.dumps(m.calculate_human_design_chart(m.Birth(local="2000-01-01T12:00",zone="UTC"))))' | python widget_scenario.py
```

## Google Cloud Run

`serve.py` starts the same five tools for Cloud Run. It listens on the port in `PORT` and accepts requests only for the host name in `ATLAS_SERVICE_HOST`. Give the host name alone, without `https://` or `/mcp`. Any other host name gets HTTP 421.

Build and check the container from the repository root:

```sh
docker build -f cloudrun/Dockerfile -t mcp:test .
docker run -d --rm --name mcp -e PORT=8080 -e ATLAS_SERVICE_HOST=inner-atlas-test.a.run.app -p 127.0.0.1:18080:8080 mcp:test
python3 mcp_scenario.py 18080
docker stop mcp
```

Tag the image for your own registry, push it, then deploy it as a private service. Replace the three values in capitals. `HOST` is the service address without `https://`. On a first deployment you learn it only afterwards, so deploy once and then set it.

```sh
gcloud run deploy SERVICE --image IMAGE --no-allow-unauthenticated --set-env-vars ATLAS_SERVICE_HOST=HOST --min-instances 0 --max-instances 1 --memory 512Mi
```

The server has no login of its own. If the service is made public, anyone with the address can use it.
