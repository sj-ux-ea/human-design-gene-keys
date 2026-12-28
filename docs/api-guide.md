# Local REST API

From the project root in a virtual environment, run

```sh
python -m pip install -r requirements.txt -r requirements-api.txt
python -m unittest test_api
python api.py
```

The single worker binds to `http://127.0.0.1:8002`. Fetch `GET /openapi.json`
for the OpenAPI document. It describes request models and generic JSON
success objects. The service has no interactive documentation or remote scripts.

```sh
curl http://127.0.0.1:8002/v1/gates/41
curl -H 'Content-Type: application/json' -d '{"local":"2000-01-01T12:00","zone":"UTC"}' http://127.0.0.1:8002/v1/profile
```

Send JSON with a local ISO date and time to minutes or seconds, without
an offset, and an IANA zone. For repeated times include numeric `fold`
(0 for the first occurrence, 1 for the second). Skipped times are invalid.
The supported range is 1900–2100 after conversion to UTC.

| Method and path | Input | Result |
| --- | --- | --- |
| GET /v1/gates/{gate} | 1–64 | Centre and possible channel partners |
| POST /v1/chart | One time object | Sky, activations, graph, profile and cross |
| POST /v1/profile | One time object | Gene Keys spheres and sequences |
| POST /v1/transit | One time object | Gate and line by body at that instant |
| POST /v1/connection | Object with first and second time objects | Combined channels, centres and connections |

Errors use a single `error` string without echoed fields. Check HTTP status
403 for origin or host rejection, 413 for bodies exceeding 4096 bytes,
415 for non-JSON submissions, 422 for invalid data and 429 for rate limiting.
All requests share 60 slots per rolling minute in memory. Wait a minute
after exhausting the quota.

Run only on a trusted device. The launcher disables access logs, responses
request no caching, and the application stores no profiles. Chart responses
contain UTC instants and the supplied zone. Keep sensitive inputs out of
URLs, command history and shell logs. Browser Origin headers are rejected.
Other local processes can call the API without authentication. Do not
expose this listener via a proxy, tunnel or public port. Public hosting
requires separate authentication, TLS, infrastructure limits and privacy review.
