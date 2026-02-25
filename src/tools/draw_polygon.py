import asyncio
import json
import os
import webbrowser
from pathlib import Path

from aiohttp import web
import mcp.types as types

from src.models.geojson import polygons_to_geojson
from src.utils.logging_config import logger
from src.utils.error_tracker import error_tracker

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "map.html"


async def handle_draw_polygon(
    arguments: dict[str, object],
) -> list[types.TextContent]:
    """Google Maps をブラウザで開き、ユーザーが描画したポリゴンを GeoJSON で返す。"""
    api_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
    if not api_key:
        return [
            types.TextContent(
                type="text",
                text=json.dumps(
                    {
                        "error": "GOOGLE_MAPS_API_KEY is not set. "
                        "Please add it to your .env file."
                    }
                ),
            )
        ]

    center_lat = float(arguments.get("center_lat", 35.6812))
    center_lng = float(arguments.get("center_lng", 139.7671))
    zoom = int(arguments.get("zoom", 13))
    timeout_seconds = int(arguments.get("timeout_seconds", 300))

    result_event = asyncio.Event()
    result_data: dict[str, object] = {}
    cancelled = False

    async def handle_index(request: web.Request) -> web.Response:
        template = TEMPLATE_PATH.read_text(encoding="utf-8")
        html = template.replace("{{API_KEY}}", api_key)
        html = html.replace("{{CENTER_LAT}}", str(center_lat))
        html = html.replace("{{CENTER_LNG}}", str(center_lng))
        html = html.replace("{{ZOOM}}", str(zoom))
        return web.Response(text=html, content_type="text/html")

    async def handle_submit(request: web.Request) -> web.Response:
        nonlocal result_data
        try:
            data = await request.json()
            result_data["polygons"] = data.get("polygons", [])
            logger.info(
                f"Received {len(result_data['polygons'])} polygon(s) from browser"
            )
            result_event.set()
            return web.json_response({"status": "ok"})
        except Exception as e:
            logger.error(f"Error receiving polygon data: {e}")
            error_tracker.log_error(e, {"context": "handle_submit"})
            return web.json_response(
                {"status": "error", "message": str(e)}, status=400
            )

    async def handle_cancel(request: web.Request) -> web.Response:
        nonlocal cancelled
        cancelled = True
        result_event.set()
        return web.json_response({"status": "cancelled"})

    app = web.Application()
    app.router.add_get("/", handle_index)
    app.router.add_post("/submit", handle_submit)
    app.router.add_post("/cancel", handle_cancel)

    runner = web.AppRunner(app)
    await runner.setup()

    site = web.TCPSite(runner, "localhost", 0)
    await site.start()

    port = site._server.sockets[0].getsockname()[1]
    url = f"http://localhost:{port}"
    logger.info(f"Map server started at {url}")

    try:
        webbrowser.open(url)
        logger.info("Browser opened. Waiting for user to draw polygons...")

        try:
            await asyncio.wait_for(result_event.wait(), timeout=timeout_seconds)
        except asyncio.TimeoutError:
            logger.warning(
                f"Timed out after {timeout_seconds}s waiting for user input"
            )
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps(
                        {
                            "error": f"Timed out after {timeout_seconds} seconds. "
                            "The user did not complete the polygon drawing."
                        }
                    ),
                )
            ]

        if cancelled:
            logger.info("User cancelled the polygon drawing")
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps({"error": "User cancelled the operation."}),
                )
            ]

        polygons = result_data.get("polygons", [])
        if not polygons:
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps({"error": "No polygons were drawn."}),
                )
            ]

        geojson = polygons_to_geojson(polygons)
        return [
            types.TextContent(
                type="text",
                text=json.dumps(geojson, ensure_ascii=False, indent=2),
            )
        ]

    except Exception as e:
        logger.error(f"Unexpected error in draw_polygon: {e}")
        error_tracker.log_error(e, {"context": "draw_polygon"})
        return [
            types.TextContent(
                type="text",
                text=json.dumps({"error": f"Unexpected error: {str(e)}"}),
            )
        ]

    finally:
        await runner.cleanup()
        logger.info("Map server stopped")
