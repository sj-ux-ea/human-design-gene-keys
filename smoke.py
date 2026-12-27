"""Exercise a running local MCP server via the official client."""
import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def check():
    async with streamable_http_client("http://127.0.0.1:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            assert [tool.name for tool in tools] == ["get_gate_details"]
            result = await client.call_tool("get_gate_details", {"gate": 10})
            assert result.structuredContent == {"gate": 10, "centre": "G", "partners": [20, 34, 57]}, result
            for bad in [0, 65, True, 1.5, "1", None]:
                result = await client.call_tool("get_gate_details", {"gate": bad})
                assert result.isError, (bad, result)
            print("MCP discovery, gate lookup and invalid inputs passed")


if __name__ == "__main__":
    asyncio.run(check())
