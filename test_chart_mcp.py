"""Run a real local MCP server on a temporary loopback port."""

import asyncio
import socket
import unittest

import uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from chart_mcp import URI, mcp


class ChartMCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_live_session(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            url = f"http://127.0.0.1:{sock.getsockname()[1]}/mcp"
            config = uvicorn.Config(mcp.streamable_http_app(), log_level="critical", access_log=False)
            server = uvicorn.Server(config)
            task = asyncio.create_task(server.serve(sockets=[sock]))
            try:
                async with asyncio.timeout(30):
                    while not server.started:
                        if task.done():
                            await task
                            self.fail("Server did not start")
                        await asyncio.sleep(.01)
                    async with streamable_http_client(url) as (read, write, _):
                        async with ClientSession(read, write) as session:
                            await self.check_tools(session)
            finally:
                server.should_exit = True
                await task

    async def check_tools(self, client):
        await client.initialize()
        tools = {t.name: t for t in (await client.list_tools()).tools}
        self.assertEqual(len(tools), 5)
        for tool in tools.values():
            self.assertTrue(tool.annotations.readOnlyHint)
            self.assertFalse(tool.annotations.openWorldHint)
        hd = "calculate_human_design_chart"
        self.assertEqual(tools[hd].meta["ui"]["resourceUri"], URI)
        resource = (await client.read_resource(URI)).contents[0]
        self.assertEqual(resource.mimeType, "text/html;profile=mcp-app")
        self.assertIn("ui/notifications/tool-result", resource.text)

        async def call(tool, **kwargs):
            result = await client.call_tool(tool, kwargs)
            self.assertFalse(result.isError, tool)
            return result.structuredContent

        birth = {"local": "2000-01-01T12:00", "zone": "UTC"}
        chart = await call(hd, birth=birth)
        self.assertNotIn("sky", chart)
        self.assertEqual(len(chart["graph"]["gates"]), 64)
        profile = await call("calculate_gene_keys_profile", birth=birth)
        self.assertIn("spheres", profile)
        transit = await call("calculate_transit_chart", instant=birth["local"] + "Z")
        self.assertEqual(transit, chart["activations"]["personality"])
        overlay = await call("calculate_connection_chart", first=birth, second=birth)
        self.assertEqual(overlay["centres"], chart["graph"]["centres"])
        self.assertEqual((await call("get_gate_details", gate=10))["partners"], [20, 34, 57])
        for tool, inputs in [
            (hd, {"birth": dict(birth, local="private-invalid")}),
            (hd, {"birth": dict(birth, zone="private-invalid")}),
            (hd, {"birth": dict(birth, fold=True)}),
            (hd, {"birth": {"zone": "America/New_York", "local": "2021-11-07T01:30"}}),
            ("calculate_transit_chart", {"instant": birth["local"]}),
            ("get_gate_details", {"gate": True}),
        ]:
            result = await client.call_tool(tool, inputs)
            self.assertTrue(result.isError, tool)
            self.assertNotIn("private-invalid", str(result.content))


if __name__ == "__main__":
    unittest.main()
