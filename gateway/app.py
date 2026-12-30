"""Staging OAuth resource server for the private, stateless chart service."""
import os
import re
import time

import httpx
import jwt
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

SCOPE = "charts:read"
IDENTITY = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/identity"


def origin(name, suffix):
    host = os.environ[name]
    if not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*", host) or not host.endswith(suffix):
        raise ValueError(f"Invalid hostname in {name}")
    return "https://" + host


class Verifier:
    def __init__(self, issuer, audience, client, testers):
        self.issuer = issuer
        self.audience = audience
        self.client = client
        self.testers = testers
        self.keys = {}
        self.refresh_at = 0

    def verify(self, token):
        # Refresh on a timer so arbitrary key IDs cannot trigger repeated downloads.
        if time.monotonic() >= self.refresh_at:
            response = httpx.get(self.issuer + ".well-known/jwks.json", timeout=5)
            response.raise_for_status()
            keys = jwt.PyJWKSet.from_dict(response.json())
            self.keys = {key.key_id: key.key for key in keys.keys
                         if key.key_type == "RSA" and key.public_key_use in (None, "sig")}
            self.refresh_at = time.monotonic() + 300
        kid = jwt.get_unverified_header(token).get("kid")
        if not isinstance(kid, str) or kid not in self.keys:
            raise jwt.InvalidTokenError()
        claims = jwt.decode(token, self.keys[kid], algorithms=["RS256"],
                            issuer=self.issuer, audience=self.audience,
                            options={"require": ["exp", "iat", "sub", "azp"]})
        return (claims["azp"] == self.client and claims["sub"] in self.testers
                and SCOPE in claims.get("scope", "").split())


def create_app():
    gateway = origin("GATEWAY_HOST", ".run.app")
    resource = gateway + "/mcp"
    backend = origin("BACKEND_HOST", ".run.app")
    issuer = origin("AUTH0_HOST", ".auth0.com") + "/"
    testers = set(os.environ["TESTER_SUBJECTS"].split(","))
    client = os.environ["CHATGPT_CLIENT_ID"]
    if not client or not all(re.fullmatch(r"google-oauth2\|[0-9]+", s) for s in testers):
        raise ValueError("Configure the client and approved Google subjects")
    verifier = Verifier(issuer, resource, client, testers)
    discovery = "/.well-known/oauth-protected-resource"
    challenge = f'Bearer resource_metadata="{gateway}{discovery}/mcp", scope="{SCOPE}"'

    async def metadata(request):
        return JSONResponse({"resource": resource, "authorization_servers": [issuer],
                             "scopes_supported": [SCOPE], "bearer_methods_supported": ["header"]})

    async def proxy(request: Request):
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        denied = Response(status_code=401, headers={"WWW-Authenticate": challenge})
        if scheme.lower() != "bearer" or not token or len(token) > 8192:
            return denied
        try:
            allowed = await run_in_threadpool(verifier.verify, token)
        except (jwt.InvalidTokenError, TypeError, ValueError):
            return denied
        except (httpx.HTTPError, jwt.PyJWKSetError):
            return Response(status_code=503)
        if not allowed:
            return Response(status_code=403)
        if request.method != "POST":
            return Response(status_code=405, headers={"Allow": "POST"})
        if request.headers.get("content-type", "").split(";")[0].lower() != "application/json":
            return Response(status_code=415)
        body = bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body) > 65536:
                return Response(status_code=413)
        try:
            async with httpx.AsyncClient(timeout=30, trust_env=False) as http:
                identity = await http.get(IDENTITY, params={"audience": backend},
                                          headers={"Metadata-Flavor": "Google"})
                identity.raise_for_status()
                headers = {"Authorization": "Bearer " + identity.text.strip(),
                           "Content-Type": "application/json",
                           "Accept": "application/json, text/event-stream"}
                if "mcp-protocol-version" in request.headers:
                    headers["MCP-Protocol-Version"] = request.headers["mcp-protocol-version"]
                result = await http.post(backend + "/mcp", headers=headers, content=bytes(body))
        except httpx.HTTPError:
            return Response(status_code=502)
        if result.status_code in (401, 403):
            return Response(status_code=502)
        return Response(result.content, status_code=result.status_code,
                        headers={"Cache-Control": "no-store", "Content-Type":
                                 result.headers.get("content-type", "application/json")})

    return Starlette(routes=[Route(discovery, metadata), Route(discovery + "/mcp", metadata),
                             Route("/mcp", proxy, methods=["GET", "POST", "DELETE"])])
