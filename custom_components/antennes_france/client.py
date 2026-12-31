"""ANFR Cartoradio open-data client and antenna summary."""

from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from typing import Any

from .const import ANFR_API_URL


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters between two WGS84 coordinates."""
    r = 6371000.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


def summarize_antennas(records: list[dict[str, Any]], lat: float, lon: float) -> dict[str, Any]:
    """Aggregate 4G/5G antennas, nearest distance, and distinct operators."""
    if not records:
        return {"antennas_count": 0, "five_g_count": 0, "nearest_distance_m": None, "operators_count": 0}
    five_g = 0
    operators: set[str] = set()
    distances: list[float] = []
    for rec in records:
        fields = rec.get("fields", rec)
        gen = str(fields.get("generation", "")).upper()
        if "5G" in gen:
            five_g += 1
        if op := fields.get("adm_lb_nom") or fields.get("operator"):
            operators.add(str(op))
        coords = fields.get("coordonnees")
        if isinstance(coords, (list, tuple)) and len(coords) == 2:
            distances.append(haversine_m(lat, lon, float(coords[0]), float(coords[1])))
    return {
        "antennas_count": len(records),
        "five_g_count": five_g,
        "nearest_distance_m": round(min(distances)) if distances else None,
        "operators_count": len(operators),
    }


async def fetch_antennas(session: Any, lat: float, lon: float, radius_m: int = 1500) -> dict[str, Any]:
    """Query ANFR open data around coordinates."""
    import aiohttp

    params = {"dataset": "observatoire_2g_3g_4g", "geofilter.distance": f"{lat},{lon},{radius_m}", "rows": 100}
    async with session.get(ANFR_API_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
        resp.raise_for_status()
        payload = await resp.json()
    return summarize_antennas(payload.get("records", []), lat, lon)
