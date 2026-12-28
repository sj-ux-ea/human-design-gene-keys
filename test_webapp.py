"""Loopback HTTP scenarios with synthetic inputs."""
import unittest

from starlette.testclient import TestClient

from webapp import app


_BIRTH = {"local": "2000-01-01T12:00", "zone": "UTC"}


class WebTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, base_url="http://127.0.0.1")
        self.addCleanup(self.client.close)

    def test_assets(self):
        for path in ("/", "/index.html", "/graph.js", "/style.css", "/app.js"):
            self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.client.get("/webapp.py").status_code, 404)
        self.assertEqual(self.client.get("/", headers={"Host": "example.com"}).status_code, 400)

    def test_chart(self):
        response = self.client.post("/chart", json={**_BIRTH, "birthplace": "Private Town"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertNotIn("Private Town", response.text)
        self.assertEqual(len(response.json()["keys"]["spheres"]), 11)
        self.assertEqual(len(response.json()["chart"]["graph"]["gates"]), 64)

    def test_compare_and_transit(self):
        result = self.client.post("/compare", json={"first": _BIRTH, "second": _BIRTH})
        self.assertEqual(len(result.json()["channels"]), 36)
        self.assertTrue(all(c["kind"] == "companionship" for c in result.json()["connections"]))
        for suffix in ("Z", "+05:30"):
            response = self.client.post("/transit", json={"instant": "2021-06-01T01:30" + suffix})
            self.assertIn("sun", response.json())

    def test_dst(self):
        birth = {"local": "2021-11-07T01:30", "zone": "America/New_York"}
        self.assertIn("Ambiguous", self.client.post("/chart", json=birth).json()["error"])
        for fold, hour in enumerate(("05", "06")):
            result = self.client.post("/chart", json={**birth, "fold": fold})
            self.assertEqual(result.json()["chart"]["sky"]["personality"]["utc"],
                             f"2021-11-07T{hour}:30:00+00:00")

    def test_bad_inputs(self):
        for path, value in (
            ("/chart", {**_BIRTH, "local": "2000-01-01"}),
            ("/chart", {**_BIRTH, "zone": "Private Town"}),
            ("/chart", {**_BIRTH, "fold": True}),
            ("/chart", {**_BIRTH, "extra": "Private Town"}),
            ("/compare", {"first": _BIRTH}),
            ("/transit", {"instant": "2024-01-01T12:00"}),
            ("/transit", []),
        ):
            response = self.client.post(path, json=value)
            self.assertEqual(response.status_code, 400)
            self.assertNotIn("Private Town", response.text)
        self.assertEqual(self.client.post("/chart", content=b"{}").status_code, 415)
        self.assertEqual(self.client.post("/chart", json={"x": "x" * 8200}).status_code, 413)
        self.assertEqual(self.client.post("/chart", content=b"{",
                         headers={"Content-Type": "application/json"}).status_code, 400)
