# Human Design & Gene Keys

A friend and I both use Human Design, and we relied on a Human Design GPT inside ChatGPT. Then ChatGPT moved from GPTs to plugins in December 2026, and ours was gone. So we decided to make our own plugin and publish it.

This is that project. The charts already work on your own computer. The ChatGPT part is built and tested, but not published yet.

You give it a birth date, time and time zone. It works out the Human Design chart and the Gene Keys profile, and draws them on a page you can click through. Everything runs on your own computer, with no account or API key.

I set the scope and direction. OpenAI Codex wrote the code and tests, phase by phase. [Project credits](AUTHORS.md) has the details.

## What it does

| You want to | Use |
|---|---|
| See a chart and click through its gates, centres and channels | Chart website |
| Follow the three Gene Keys paths: Activation, Venus and Pearl | Chart website, Python, API or MCP |
| Compare two people's charts | Chart website, Python, API or MCP |
| See where the planets are at a given moment | Chart website, Python, API or MCP |
| Find a solar return, Saturn return or Uranus opposition | Python |
| Call it from another program | REST API |
| Use it from an AI assistant | MCP server |

**Not included:** Chiron, named crosses, colour, tone, base, variables, and any text from the Human Design or Gene Keys books.

**Still to do:** add access limits and a privacy notice, then publish it. The MCP server runs on a private Google Cloud test service, and the first test chart worked in the real ChatGPT.

## How it works

```mermaid
flowchart TD
    A[Birth date, time and time zone] --> B[Convert to UTC]
    B --> C[Planet positions at birth]
    B --> D[Planet positions when the Sun was 88 degrees earlier]
    C --> E[Personality gates and lines]
    D --> F[Design gates and lines]
    E --> G[Channels, centres, type and profile]
    F --> G
    E --> H[Gene Keys: 11 spheres, 3 paths]
    F --> H
    G --> I[Website, Python, REST API, MCP]
    H --> I
```

A few decisions behind it:

- **It asks when a time is unclear.** When clocks go back, the same time happens twice, so you say which one. A time the clocks skipped is refused.
- **It warns you near a line.** If a planet sits very close to the edge of a line, the result is marked for a second look.
- **It keeps nothing.** Charts are not stored, and request logs are off. If you export a chart, look after the file, because it holds birth details.

<a id="run-the-mcp-server"></a>

## Open the chart website

You need Python 3.12.

1. Get the code.

   ```sh
   git clone https://github.com/sj-ux-ea/human-design-gene-keys.git
   cd human-design-gene-keys
   ```

2. Install what it needs. On Windows, use `.venv\Scripts\python.exe` wherever you see `.venv/bin/python`.

   ```sh
   python -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   ```

3. Start it.

   ```sh
   .venv/bin/python webapp.py
   ```

4. Open http://127.0.0.1:8000. You will see a sample chart made from an invented birth time.
5. Click **New chart** and enter a date, time and time zone, such as `Asia/Kolkata`. The birthplace is optional and does not set the time zone.

Press Ctrl+C in the terminal to stop it.

## For developers

### Python

```python
from datetime import datetime
from human_design import calculate_chart
from gene_keys import profile

chart = calculate_chart(datetime(2024, 3, 21, 5, 45), "Asia/Kathmandu")
print(chart["profile"], chart["graph"]["type"])
print(profile(chart)["sequences"])
```

`human_design.connection(first, second)` compares two charts. `cycles.transit` and `cycles.return_time` cover transits and returns.

### Servers

| Start with | Address | What it gives |
|---|---|---|
| `python webapp.py` | http://127.0.0.1:8000 | Chart website |
| `python api.py` | http://127.0.0.1:8002 | [REST API](docs/api-guide.md) |
| `python chart_mcp.py` | http://127.0.0.1:8001/mcp | [MCP chart tools](docs/mcp-guide.md) |
| `python server.py` | http://127.0.0.1:8000/mcp | MCP lookup for a single gate |

`webapp.py` and `server.py` use the same port, so run one at a time. All of them are for your own computer. Do not put them on the internet as they are. [Google Cloud Run](docs/mcp-guide.md#google-cloud-run) has its own start file.

### Tests

```sh
.venv/bin/python -m unittest
```

Tests use invented birth times and one published example, never a real person's private details.

### Accuracy

Dates from 1900 to 2100 are supported. Planet positions were compared with Swiss Ephemeris on eight dates. The largest Moon difference was about 0.02 degrees, which can matter right at the edge of a line. Five charts were also compared with [Jovian Archive](docs/jovian-check.md), and every gate, line and type matches. See the [astronomy check](docs/reference.md), the [chart check](docs/hd-reference.md) and the [Gene Keys check](docs/gene-keys.md).

Human Design and Gene Keys are not scientifically proven. Use them for reflection.

### More

[Design](docs/design/README.md) · [Workflow](docs/workflow/README.md) · [Progress](PROGRESS.md) · [Agent instructions](AGENTS.md)

## Licence

[MIT](LICENSE)
