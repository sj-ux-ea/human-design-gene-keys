"""Verify a running local studio with synthetic data and no browser."""
import json
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def verify(port: int):
    root = f"http://127.0.0.1:{port}"
    for attempt in range(30):
        try:
            with urlopen(root, timeout=3) as response:
                assert b"Inner Atlas" in response.read()
            break
        except HTTPError:
            raise
        except (URLError, ConnectionError, TimeoutError):
            if attempt == 29:
                raise
            time.sleep(1)

    def post(local):
        body = json.dumps({"local": local, "zone": "UTC", "birthplace": "test-marker"})
        request = Request(root + "/chart", data=body.encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=60) as response:
            assert response.headers["Cache-Control"] == "no-store"
            raw = response.read()
            assert b"test-marker" not in raw
            return json.loads(raw)

    chart = post("2024-03-21T00:00")
    assert len(chart["chart"]["graph"]["channels"]) == 36
    assert len(chart["keys"]["spheres"]) == 11
    assert chart["chart"]["activations"]["personality"]["sun"]["gate"] == 25
    try:
        post("invalid")
    except HTTPError as error:
        assert error.code == 400 and b"test-marker" not in error.read()
    else:
        raise AssertionError("Accepted invalid local time")
    print("Local chart, profile, cache and invalid request checks passed")


if __name__ == "__main__":
    verify(int(sys.argv[1]) if len(sys.argv) == 2 else 8000)
