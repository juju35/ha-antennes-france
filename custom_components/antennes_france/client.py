"""Client of the open data of the ANFR: the mobile networks in service."""

from __future__ import annotations

import json
from math import asin, cos, radians, sin, sqrt
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant

from .const import API_URL, MAX_BYTES, MAX_PAGES, PAGE, TIMEOUT


class ApiError(Exception):
    """The service did not answer, or not with what was expected."""


async def _read(session: aiohttp.ClientSession, url: str, params: Any = None) -> bytes:
    """Read an answer, up to MAX_BYTES."""
    try:
        async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as resp:
            resp.raise_for_status()
            body = bytearray()
            async for chunk in resp.content.iter_chunked(65536):
                body += chunk
                if len(body) > MAX_BYTES:
                    raise ApiError("The answer is too large")
            return bytes(body)
    except (aiohttp.ClientError, TimeoutError) as err:
        raise ApiError(f"{type(err).__name__} from the service") from err


async def _read_json(
    hass: HomeAssistant, session: aiohttp.ClientSession, url: str, params: Any = None
) -> dict[str, Any]:
    """An answer weighs several MB: it is read outside the event loop."""
    try:
        payload = await hass.async_add_executor_job(json.loads, await _read(session, url, params))
    except ValueError as err:
        raise ApiError("The answer is not JSON") from err
    if not isinstance(payload, dict):
        raise ApiError("Unexpected answer")
    return payload


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6371000.0 * asin(sqrt(a))


def _place(record: dict[str, Any]) -> tuple[float, float] | None:
    """Latitude and longitude: the service gives them as a list, as text, or as a GeoJSON point."""
    fields = record.get("fields") or {}
    given = fields.get("coordonnees") or fields.get("coord")
    if isinstance(given, str):
        given = given.split(",")
    if not given:
        given = list(reversed((record.get("geometry") or {}).get("coordinates") or []))
    try:
        lat, lon = (float(v) for v in given)
    except (TypeError, ValueError):
        return None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    return lat, lon


def summarize(records: list[dict[str, Any]], lat: float, lon: float) -> dict[str, Any]:
    """A record is a system of an operator on a site: the sites are counted once."""
    sites: dict[Any, bool] = {}
    operators: set[str] = set()
    distances: list[float] = []
    for record in records:
        fields = record.get("fields") or {}
        place = _place(record)
        site = fields.get("sup_id") or place
        if site is None:
            continue
        sites[site] = sites.get(site, False) or "5G" in str(fields.get("generation") or "").upper()
        if operator := fields.get("adm_lb_nom"):
            operators.add(str(operator).upper())
        if place:
            distances.append(distance_m(lat, lon, *place))
    return {
        "antennas_count": len(sites),
        "five_g_count": sum(sites.values()),
        "nearest_distance_m": round(min(distances)) if distances else None,
        "operators_count": len(operators),
    }


async def fetch_antennas(
    hass: HomeAssistant, session: aiohttp.ClientSession, lat: float, lon: float, radius: float
) -> dict[str, Any]:
    """The systems in service around a point, page after page."""
    records: list[dict[str, Any]] = []
    for page in range(MAX_PAGES):
        payload = await _read_json(
            hass,
            session,
            API_URL,
            [
                ("dataset", "observatoire_2g_3g_4g"),
                ("geofilter.distance", f"{lat},{lon},{round(radius)}"),
                # The status of 2G to 4G, then the one of 5G.
                ("refine.statut", "En service"),
                ("refine.statut", "Techniquement opérationnel"),
                ("rows", str(PAGE)),
                ("start", str(page * PAGE)),
            ],
        )
        found = payload.get("records")
        if not isinstance(found, list):
            raise ApiError("Unexpected answer")
        records += found
        if len(found) < PAGE:
            break
    return await hass.async_add_executor_job(summarize, records, lat, lon)
