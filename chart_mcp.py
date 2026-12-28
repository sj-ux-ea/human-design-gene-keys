"""Standalone local chart tools. Do not expose this development endpoint publicly."""

from datetime import datetime
from pathlib import Path
from typing import Annotated, Any

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field

import cycles
import engine
import gene_keys
import human_design


class ChartServer(FastMCP):
    async def call_tool(self, name, arguments):
        # Pydantic's default diagnostics can include private input values.
        try:
            return await super().call_tool(name, arguments)
        except ToolError:
            raise ToolError(
                "Chart request failed. Check required inputs, UTC years 1900–2100, "
                "zone and clock gaps. Repeated times require fold 0 or 1. "
                "Gate numbers must be integers from 1 through 64."
            ) from None


mcp = ChartServer("Local chart tools", host="127.0.0.1", port=8001,
                  stateless_http=True, json_response=True, log_level="CRITICAL")
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                       idempotentHint=True, openWorldHint=False)
URI = "ui://widget/chart-v1.html"


@mcp.resource(URI, mime_type="text/html;profile=mcp-app",
              meta={"ui": {"csp": {"connectDomains": [], "resourceDomains": []}}})
def chart_widget() -> str:
    """Inspect chart centres and activated gates offline."""
    return Path(__file__).with_name("widget.html").read_text(encoding="utf-8")


class Birth(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    local: str = Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2})?$")
    zone: str = Field(min_length=1, max_length=100, description="IANA time zone ID")
    fold: int | None = Field(default=None, ge=0, le=1, description="Repeated times only, 0 earlier or 1 later")

    def chart(self):
        return human_design.calculate_chart(datetime.fromisoformat(self.local), self.zone, fold=self.fold)


@mcp.tool(annotations=READ, meta={"ui": {"resourceUri": URI}})
def calculate_human_design_chart(birth: Birth) -> dict[str, Any]:
    """Display a symbolic Human Design chart given a known local birth time and zone."""
    chart = birth.chart()
    sky = chart.pop("sky")
    chart["warnings"] = sky["metadata"]["warnings"]
    return chart


@mcp.tool(annotations=READ)
def calculate_gene_keys_profile(birth: Birth) -> dict[str, Any]:
    """Map a known birth time and zone to symbolic Gene Keys spheres and sequences."""
    return gene_keys.profile(birth.chart())


@mcp.tool(annotations=READ)
def calculate_transit_chart(
    instant: Annotated[str, Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2})?Z$")],
) -> dict[str, Any]:
    """Calculate gate and line activations at an explicit UTC instant ending in Z."""
    return cycles.transit(datetime.fromisoformat(instant))


@mcp.tool(annotations=READ)
def calculate_connection_chart(first: Birth, second: Birth) -> dict[str, Any]:
    """Overlay two charts only when authorized to use both birth records."""
    return human_design.connection(first.chart(), second.chart())


@mcp.tool(annotations=READ)
def get_gate_details(gate: Annotated[int, Field(strict=True, ge=1, le=64)]) -> dict[str, Any]:
    """Look up one gate's centre and channel partners."""
    return engine.gate_details(gate)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535.")
    mcp.settings.port = args.port
    mcp.run(transport="streamable-http")
