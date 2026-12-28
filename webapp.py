"""Loopback-only chart UI. Launch with python webapp.py."""
import json
import re
from datetime import datetime
from pathlib import Path

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route

from cycles import transit
from gene_keys import profile
from human_design import calculate_chart, connection


_WEB = Path(__file__).resolve().parent / "web"
_LIMIT = 8192
_HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
}
_CLOCK = r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]{1,6})?)?"
_OFFSET = r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
_PUBLIC_ERRORS = {
    "Ambiguous local time. Specify fold=0 or fold=1.",
    "This local time does not exist in the selected zone.",
    "fold=1 requires a repeated local time.",
    "Provide a valid IANA time zone identifier.",
    "Supported UTC birth years are 1900 through 2100.",
}


def _datetime(text, aware=False):
    if not isinstance(text, str) or not re.fullmatch(_CLOCK + (_OFFSET if aware else ""), text):
        raise ValueError
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _chart(data):
    if not isinstance(data, dict) or data.keys() - {"local", "zone", "fold", "birthplace"}:
        raise ValueError
    if "fold" in data and type(data["fold"]) is not int:
        raise ValueError
    if "birthplace" in data and not isinstance(data["birthplace"], str):
        raise ValueError
    return calculate_chart(_datetime(data.get("local")), data.get("zone"),
                           fold=data.get("fold"), birthplace=data.get("birthplace"))


def _calculate(path, data):
    if not isinstance(data, dict):
        raise ValueError
    if path == "/chart":
        chart = _chart(data)
        return {"chart": chart, "keys": profile(chart)}
    if path == "/compare" and data.keys() == {"first", "second"}:
        return connection(_chart(data["first"]), _chart(data["second"]))
    if path == "/transit" and data.keys() == {"instant"}:
        return transit(_datetime(data["instant"], aware=True))
    raise ValueError


def _error(message, status=400):
    return JSONResponse({"error": message}, status_code=status, headers=_HEADERS)


async def calculate(request):
    if request.headers.get("content-type", "").partition(";")[0].strip().lower() != "application/json":
        return _error("Expected application/json.", 415)
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > _LIMIT:
            return _error("Request too large.", 413)
        raw.extend(chunk)
    try:
        data = json.loads(raw.decode("utf-8"))
        result = await run_in_threadpool(_calculate, request.url.path, data)
    except (ValueError, RecursionError, OverflowError) as exc:
        message = str(exc)
        return _error(message if message in _PUBLIC_ERRORS else "Check the input fields and date format.")
    return JSONResponse(result, headers=_HEADERS)


def _asset_route(path):
    filename = path[1:] or "index.html"

    async def serve(request):
        return FileResponse(_WEB / filename, headers=_HEADERS)

    return Route(path, serve)


app = Starlette(
    routes=[
        *(_asset_route(p) for p in ("/", "/index.html", "/graph.js", "/style.css", "/app.js")),
        *(Route(p, calculate, methods=["POST"]) for p in ("/chart", "/compare", "/transit")),
    ],
    middleware=[Middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])],
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False, proxy_headers=False)
