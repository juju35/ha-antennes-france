"""DataUpdateCoordinator for Mobile Antennas France."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import fetch_antennas
from .const import CONF_LAT, CONF_LON, CONF_RADIUS_M, DEFAULT_RADIUS_M, DOMAIN, UPDATE_INTERVAL_HOURS

_LOGGER = logging.getLogger(__name__)


class AntennesCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls ANFR antennas around home coordinates."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=timedelta(hours=UPDATE_INTERVAL_HOURS))
        self.lat = float(config[CONF_LAT])
        self.lon = float(config[CONF_LON])
        self.radius_m = int(config.get(CONF_RADIUS_M, DEFAULT_RADIUS_M))

    async def _async_update_data(self) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        try:
            return await fetch_antennas(session, self.lat, self.lon, self.radius_m)
        except Exception as err:
            raise UpdateFailed(f"Error fetching ANFR data: {err}") from err
