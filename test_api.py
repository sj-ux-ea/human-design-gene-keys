import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app


BIRTH = {"local": "2000-01-01T12:00:00", "zone": "UTC"}


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, base_url="http://127.0.0.1:8002")
        self.addCleanup(self.client.close)

    def test_routes(self):
        schema = self.client.get("/openapi.json").json()
        self.assertEqual(set(schema["paths"]), {
            "/v1/chart", "/v1/profile", "/v1/transit", "/v1/connection", "/v1/gates/{gate}"})
        self.assertEqual(self.client.get("/v1/gates/1").json()["partners"], [8])
        self.assertEqual(self.client.get("/v1/gates/65").status_code, 422)
        for route, key in (("chart", "graph"), ("profile", "spheres"), ("transit", "sun"),
                           ("connection", "connections")):
            payload = {"first": BIRTH, "second": BIRTH} if route == "connection" else BIRTH
            response = self.client.post("/v1/" + route, json=payload)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertIn(key, response.json())

    def test_privacy_and_validation(self):
        for invalid in ({"local": "2000-01-01T12:00Z"}, {"zone": "private"},
                        {"local": "2000-02-31T03:00"}, {"fold": False}, {"name": "private"},
                        {"local": "2023-03-12T02:30", "zone": "America/New_York"},
                        {"local": "2023-11-05T01:30", "zone": "America/New_York"}):
            response = self.client.post("/v1/chart", json=BIRTH | invalid)
            self.assertEqual(response.status_code, 422)
            self.assertEqual(set(response.json()), {"error"})
            self.assertNotIn("private", response.text)
        payload = {"local": "2023-11-05T01:30", "zone": "America/New_York", "fold": 1}
        self.assertEqual(self.client.post("/v1/transit", json=payload).status_code, 200)

    def test_limits(self):
        for h in ({"Origin": "https://example.org"}, {"Host": "other"}):
            self.assertEqual(self.client.get("/v1/gates/1", headers=h).status_code, 403)
        self.assertEqual(self.client.post("/v1/chart", content=b"x").status_code, 415)
        response = self.client.post("/v1/chart", json={"data": "x" * 4097})
        self.assertEqual(response.status_code, 413)

    def test_quota(self):
        with patch("api.monotonic", return_value=10**10) as clock:
            try:
                for _ in range(60):
                    self.assertEqual(self.client.get("/v1/gates/1").status_code, 200)
                self.assertEqual(self.client.get("/v1/gates/1").status_code, 429)
                clock.return_value += 60
                self.assertEqual(self.client.get("/v1/gates/1").status_code, 200)
            finally:
                app.middleware_stack = None
