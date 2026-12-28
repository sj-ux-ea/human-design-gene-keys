"""Local HTTP interface. Run python api.py to disable access logging."""

from collections import deque
from datetime import datetime
from time import monotonic

from fastapi import FastAPI, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException

from birth_time import resolve_birth
from cycles import transit
from engine import gate_details
from gene_keys import profile
from human_design import calculate_chart, connection


class Birth(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    local: str = Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2})?$")
    zone: str = Field(min_length=1, max_length=80, description="IANA time zone")
    fold: int | None = Field(None, ge=0, le=1, description="Repeated hour occurrence")

    def chart(self):
        return calculate_chart(datetime.fromisoformat(self.local), self.zone, fold=self.fold)


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first: Birth
    second: Birth


class Error(BaseModel):
    error: str


def failure(status):
    return JSONResponse({"error": {
        403: "Local access only", 404: "Unknown route", 405: "Method not allowed",
        413: "Body exceeds 4096 bytes", 415: "Expected application/json",
        422: "Check fields, local date, zone, fold and supported UTC years (1900–2100)",
        429: "Request limit reached", 500: "Calculation unavailable",
    }.get(status, "Invalid request")}, status, headers={"Cache-Control": "no-store"})


class LocalLimits:
    """Single-worker rolling quota. Retain timestamps only."""

    def __init__(self, app):
        self.app = app
        self.times = deque()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        request = Request(scope, receive)
        now = monotonic()
        while self.times and now - self.times[0] >= 60:
            self.times.popleft()
        if len(self.times) >= 60:
            return await failure(429)(scope, receive, send)
        self.times.append(now)
        if (request.headers.get("host") not in {"127.0.0.1:8002", "localhost:8002"}
                or "origin" in request.headers):
            return await failure(403)(scope, receive, send)
        if request.method == "POST" and request.headers.get(
                "content-type", "").split(";")[0].strip().lower() != "application/json":
            return await failure(415)(scope, receive, send)
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > 4096:
                return await failure(413)(scope, receive, send)
            data.extend(chunk)

        async def replay():
            return {"type": "http.request", "body": bytes(data), "more_body": False}

        async def private_send(message):
            if message["type"] == "http.response.start":
                if not any(k == b"cache-control" for k, _ in message["headers"]):
                    message["headers"].append((b"cache-control", b"no-store"))
            await send(message)

        await self.app(scope, replay, private_send)


app = FastAPI(
    title="Human Design and Gene Keys", version="1.0.0",
    docs_url=None, redoc_url=None, redirect_slashes=False,
    responses={n: {"model": Error} for n in (400, 403, 413, 415, 422, 429, 500)},
)
app.add_middleware(LocalLimits)


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return failure(exc.status_code)


@app.exception_handler(RequestValidationError)
@app.exception_handler(ValueError)
async def invalid(request, exc):
    return failure(422)


@app.exception_handler(Exception)
async def unexpected(request, exc):
    return failure(500)


@app.post("/v1/chart")
def chart(birth: Birth) -> dict:
    """Return the full chart including UTC instants and time zone."""
    return birth.chart()


@app.post("/v1/profile")
def golden_path(birth: Birth) -> dict:
    return profile(birth.chart())


@app.post("/v1/transit")
def sky_at_time(instant: Birth) -> dict:
    return transit(resolve_birth(datetime.fromisoformat(instant.local), instant.zone, fold=instant.fold))


@app.post("/v1/connection")
def overlay(pair: Pair) -> dict:
    return connection(pair.first.chart(), pair.second.chart())


@app.get("/v1/gates/{gate}")
def gate_lookup(gate: int = Path(ge=1, le=64)) -> dict:
    return gate_details(gate)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8002, access_log=False,
                log_config=None, log_level="critical", proxy_headers=False)
