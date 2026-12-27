# human-design-gene-keys
Human Design and Gene Keys chart calculations, visualisations, and ChatGPT app integration.

## Local gate lookup

Use Python 3.12. From the repository root run

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest
.venv/bin/python server.py
```

In a second terminal run `.venv/bin/python smoke.py` from the same folder.
The local Streamable HTTP endpoint is http://127.0.0.1:8000/mcp.
For example, get_gate_details with {"gate": 10} returns centre G and possible partners 20, 34 and 57.
See [launch progress](PROGRESS.md) for limitations and agent responsibilities.
