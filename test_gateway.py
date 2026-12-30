import os
import time
import unittest
from unittest.mock import patch

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from starlette.testclient import TestClient

from gateway.app import IDENTITY, create_app

ENV = {"GATEWAY_HOST": "gateway-example.run.app", "BACKEND_HOST": "private-example.run.app",
       "AUTH0_HOST": "tenant-example.auth0.com", "TESTER_SUBJECTS": "google-oauth2|123",
       "CHATGPT_CLIENT_ID": "example"}
RESOURCE = "https://" + ENV["GATEWAY_HOST"] + "/mcp"


class GatewayTests(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, ENV):
            self.client = TestClient(create_app())
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        jwk = jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key(), as_dict=True)
        response = httpx.Response(200, request=httpx.Request("GET", RESOURCE),
                                  json={"keys": [dict(jwk, kid="example")]})
        self.enterContext(patch("gateway.app.httpx.get", return_value=response))
        self.http = self.enterContext(patch("gateway.app.httpx.AsyncClient"))
        self.upstream = self.http.return_value.__aenter__.return_value

    def headers(self, **changes):
        now = int(time.time())
        claims = dict(iss="https://" + ENV["AUTH0_HOST"] + "/", aud=RESOURCE,
                      sub=ENV["TESTER_SUBJECTS"], azp="example", scope="charts:read",
                      iat=now, exp=now + 300)
        claims.update(changes)
        token = jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": "example"})
        return {"Authorization": "Bearer " + token}

    def test_discovery_and_denials(self):
        denied = self.client.post("/mcp")
        self.assertEqual(denied.status_code, 401)
        path = "/.well-known/oauth-protected-resource/mcp"
        self.assertIn(path, denied.headers["www-authenticate"])
        self.assertEqual(self.client.get(path).json()["resource"], RESOURCE)
        for field, value, status in [("exp", 1, 401), ("aud", "other", 401),
                                     ("iss", "other", 401), ("azp", "other", 403),
                                     ("scope", "", 403), ("sub", "google-oauth2|456", 403)]:
            with self.subTest(field=field):
                reply = self.client.post("/mcp", headers=self.headers(**{field: value}), json={})
                self.assertEqual(reply.status_code, status)
        self.http.assert_not_called()

    def test_private_invocation(self):
        self.upstream.get.return_value = httpx.Response(
            200, text="backend-identity", request=httpx.Request("GET", IDENTITY))
        self.upstream.post.return_value = httpx.Response(200, json={"result": {"tools": []}})
        reply = self.client.post("/mcp", headers=self.headers(), json={"method": "tools/list"})
        self.assertEqual(reply.json()["result"]["tools"], [])
        call = self.upstream.post.call_args
        self.assertEqual(call.args[0], "https://" + ENV["BACKEND_HOST"] + "/mcp")
        self.assertEqual(call.kwargs["headers"]["Authorization"], "Bearer backend-identity")
