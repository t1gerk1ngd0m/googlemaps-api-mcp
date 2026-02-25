from typing import Any


def polygons_to_geojson(polygons: list[list[dict[str, float]]]) -> dict[str, Any]:
    """ブラウザからのポリゴン座標データを GeoJSON FeatureCollection に変換する。

    Args:
        polygons: ポリゴンのリスト。各ポリゴンは {"lat": float, "lng": float} の辞書リスト。

    Returns:
        GeoJSON FeatureCollection (RFC 7946 準拠)。
        座標は [longitude, latitude] 順、リングは閉じている。
    """
    features = []

    if len(polygons) == 1:
        ring = _to_geojson_ring(polygons[0])
        features.append(
            {
                "type": "Feature",
                "properties": {},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [ring],
                },
            }
        )
    elif len(polygons) > 1:
        coords = []
        for polygon in polygons:
            ring = _to_geojson_ring(polygon)
            coords.append([ring])
        features.append(
            {
                "type": "Feature",
                "properties": {},
                "geometry": {
                    "type": "MultiPolygon",
                    "coordinates": coords,
                },
            }
        )

    return {
        "type": "FeatureCollection",
        "features": features,
    }


def _to_geojson_ring(vertices: list[dict[str, float]]) -> list[list[float]]:
    """頂点リストを GeoJSON リング ([lng, lat] 順、閉じたリング) に変換する。"""
    ring = [[v["lng"], v["lat"]] for v in vertices]
    if ring and ring[0] != ring[-1]:
        ring.append(ring[0])
    return ring
