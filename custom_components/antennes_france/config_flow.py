"""Config flow for Mobile Antennas France."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_LAT, CONF_LON, CONF_RADIUS_M, DEFAULT_RADIUS_M, DOMAIN


class AntennesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle config flow for Mobile Antennas France."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            lat = float(user_input[CONF_LAT])
            lon = float(user_input[CONF_LON])
            await self.async_set_unique_id(f"{DOMAIN}_{lat:.4f}_{lon:.4f}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"Antennas ({lat:.2f}, {lon:.2f})",
                data={CONF_LAT: lat, CONF_LON: lon, CONF_RADIUS_M: int(user_input[CONF_RADIUS_M])},
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_LAT, default=48.1173): vol.Coerce(float),
                vol.Required(CONF_LON, default=-1.6778): vol.Coerce(float),
                vol.Optional(CONF_RADIUS_M, default=DEFAULT_RADIUS_M): vol.All(int, vol.Range(min=200, max=10000)),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)
