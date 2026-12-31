"""Constants for the Mobile Antennas France integration."""

from typing import Final

DOMAIN: Final = "antennes_france"
VERSION: Final = "1.0.0"
CONF_LAT: Final = "latitude"
CONF_LON: Final = "longitude"
CONF_RADIUS_M: Final = "radius_m"
DEFAULT_RADIUS_M: Final = 1500
UPDATE_INTERVAL_HOURS: Final = 24
ANFR_API_URL: Final = "https://data.anfr.fr/api/records/1.0/search/"
