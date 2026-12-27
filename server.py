"""Run a local MCP endpoint at http://127.0.0.1:8000/mcp."""

from typing import Annotated, Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

import engine


mcp = FastMCP(
    "Human Design Gate Reference",
    host="127.0.0.1",
    port=8000,
    streamable_http_path="/mcp",
    stateless_http=True,
    json_response=True,
)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def get_gate_details(gate: Annotated[int, Field(strict=True, ge=1, le=64)]) -> dict[str, Any]:
    """Look up a Human Design gate's centre and channel partners by gate number."""
    return engine.gate_details(gate)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
