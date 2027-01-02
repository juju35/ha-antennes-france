"""Constants of the Mobile Antennas France integration."""

from typing import Final

DOMAIN: Final = "antennes_france"
VERSION: Final = "1.0.2"

API_URL: Final = "https://data.anfr.fr/d4c/api/records/1.0/search/"
ATTRIBUTION: Final = "ANFR, mobile networks open data"
PAGE: Final = 1000
MAX_PAGES: Final = 10
MAX_BYTES: Final = 20 * 1024 * 1024
TIMEOUT: Final = 60

DEFAULT_RADIUS_M: Final = 1500
MAX_RADIUS_M: Final = 10_000
