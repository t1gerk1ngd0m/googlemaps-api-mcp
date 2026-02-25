import asyncio
import os

from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

from src.tools.draw_polygon import handle_draw_polygon
from src.utils.logging_config import logger

load_dotenv()

server = Server("googlemaps-polygon-mcp")


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="draw_polygon",
            description=(
                "Opens Google Maps in the browser where the user can draw "
                "polygon(s). Returns the drawn area(s) as GeoJSON "
                "(Polygon or MultiPolygon)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "center_lat": {
                        "type": "number",
                        "description": "Initial map center latitude (default: 35.6812 = Tokyo)",
                    },
                    "center_lng": {
                        "type": "number",
                        "description": "Initial map center longitude (default: 139.7671 = Tokyo)",
                    },
                    "zoom": {
                        "type": "integer",
                        "description": "Initial map zoom level (default: 13)",
                    },
                    "timeout_seconds": {
                        "type": "integer",
                        "description": "Timeout in seconds waiting for user input (default: 300)",
                    },
                },
                "required": [],
            },
        )
    ]


@server.call_tool()
async def call_tool(
    name: str, arguments: dict[str, object] | None
) -> list[types.TextContent]:
    if name == "draw_polygon":
        return await handle_draw_polygon(arguments or {})
    raise ValueError(f"Unknown tool: {name}")


async def main():
    logger.info("Starting Google Maps Polygon MCP Server")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
