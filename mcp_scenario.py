"""Check a running Cloud Run entry point with an invented birth time."""
import http.client
import json
import sys
import time

HOST = "inner-atlas-test.a.run.app"
BIRTH = {"local": "2000-01-01T12:00", "zone": "UTC"}


def post(port, method, params, host=HOST):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
        connection.request("POST", "/mcp", body, {
            "Host": host, "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"})
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def wait(port):
    for _ in range(60):
        try:
            return post(port, "tools/list", {})
        except (OSError, http.client.HTTPException):
            time.sleep(.5)
    raise AssertionError("Server did not start")


def verify(port):
    def result(method, params):
        status, raw = post(port, method, params)
        assert status == 200, (method, status)
        return json.loads(raw)["result"]

    def call(tool, **arguments):
        answer = result("tools/call", {"name": tool, "arguments": arguments})
        assert not answer.get("isError"), tool
        return answer["structuredContent"]

    wait(port)
    result("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                          "clientInfo": {"name": "scenario", "version": "1"}})
    assert len(result("tools/list", {})["tools"]) == 5
    assert len(call("calculate_human_design_chart", birth=BIRTH)["graph"]["gates"]) == 64
    assert len(call("calculate_gene_keys_profile", birth=BIRTH)["spheres"]) == 11
    assert len(call("calculate_transit_chart", instant="2000-01-01T12:00Z")) == 13
    assert len(call("calculate_connection_chart", first=BIRTH, second=BIRTH)["channels"]) == 36
    assert call("get_gate_details", gate=10)["partners"] == [20, 34, 57]
    assert result("tools/call", {"name": "get_gate_details",
                                 "arguments": {"gate": 99}})["isError"]
    widget = result("resources/read", {"uri": "ui://widget/chart-v1.html"})
    assert "Chart explorer" in widget["contents"][0]["text"]
    for unknown in ("unknown.example.com", "other-service.a.run.app"):
        status, _ = post(port, "tools/list", {}, host=unknown)
        assert status == 421, (unknown, status)
    print("Startup, five tools, widget, bad input and unknown host checks passed")


if __name__ == "__main__":
    verify(int(sys.argv[1]))
