"""Setup, sensors, config flow and diagnostics, with the service mocked."""

import json

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME, CONF_RADIUS
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.antennes_france.client import summarize
from custom_components.antennes_france.const import API_URL, DOMAIN, MAX_RADIUS_M
from custom_components.antennes_france.diagnostics import async_get_config_entry_diagnostics

LAT, LON = 45.0, 3.0
AREA = {CONF_LATITUDE: LAT, CONF_LONGITUDE: LON, CONF_RADIUS: 1500}


def _system(site, operator, generation, place):
    fields = {"sup_id": site, "adm_lb_nom": operator, "generation": generation, "coordonnees": place}
    return {"fields": {key: value for key, value in fields.items() if value is not None}}


ANSWER = {
    "json": {
        "records": [
            _system(1, "ORANGE", "4G", "45.001,3.0"),
            _system(1, "ORANGE", "5G", "45.001,3.0"),
            _system(1, "SFR", "4G", [45.001, 3.0]),
            {**_system(2, "SFR", "2G", None), "geometry": {"coordinates": [3.0, 45.01]}},
        ]
    }
}


async def _setup(hass, state=ConfigEntryState.LOADED) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Mobile antennas", data=AREA)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is state
    return entry


async def test_sensors(hass, aioclient_mock) -> None:
    """The systems of a mast are one site, and every shape of coordinates is read."""
    aioclient_mock.get(API_URL, **ANSWER)
    await _setup(hass)
    assert hass.states.get("sensor.mobile_antennas_antenna_sites").state == "2"
    assert hass.states.get("sensor.mobile_antennas_5g_antenna_sites").state == "1"
    assert hass.states.get("sensor.mobile_antennas_operators").state == "2"
    assert hass.states.get("sensor.mobile_antennas_nearest_antenna").state == "111"
    query = aioclient_mock.mock_calls[0][1].query
    assert query["geofilter.distance"] == "45.0,3.0,1500"
    assert query.getall("refine.statut") == ["En service", "Techniquement opérationnel"]


async def test_every_page_is_read(hass, aioclient_mock, monkeypatch) -> None:
    monkeypatch.setattr("custom_components.antennes_france.client.PAGE", 4)
    monkeypatch.setattr("custom_components.antennes_france.client.MAX_PAGES", 3)
    aioclient_mock.get(API_URL, **ANSWER)
    await _setup(hass)
    assert [call[1].query["start"] for call in aioclient_mock.mock_calls] == ["0", "4", "8"]


async def test_flow(hass, aioclient_mock) -> None:
    aioclient_mock.get(API_URL, status=500)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    default = result["data_schema"]({})[CONF_LOCATION]
    assert (default[CONF_LATITUDE], default[CONF_LONGITUDE]) == (hass.config.latitude, hass.config.longitude)

    async def submit(area):
        return await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_NAME: "Home", CONF_LOCATION: area}
        )

    assert (await submit(AREA))["errors"] == {"base": "cannot_connect"}
    assert (await submit(AREA | {CONF_RADIUS: MAX_RADIUS_M + 1}))["errors"] == {"base": "radius_too_large"}
    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, **ANSWER)
    created = await submit(AREA)
    assert created["type"] is FlowResultType.CREATE_ENTRY
    assert (created["title"], created["data"]) == ("Home", AREA)

    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    again = await hass.config_entries.flow.async_configure(again["flow_id"], {CONF_NAME: "Again", CONF_LOCATION: AREA})
    assert again["reason"] == "already_configured"


@pytest.mark.parametrize("answer", [{"status": 503}, {"text": "<html>"}, {"json": ["?"]}])
async def test_a_bad_answer_is_retried(hass, aioclient_mock, answer) -> None:
    aioclient_mock.get(API_URL, **answer)
    await _setup(hass, ConfigEntryState.SETUP_RETRY)


async def test_diagnostics_do_not_tell_the_place(hass, aioclient_mock) -> None:
    aioclient_mock.get(API_URL, **ANSWER)
    entry = await _setup(hass)
    found = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
    assert '"last_update_success": true' in found
    for secret in ("latitude", "longitude", str(LAT), "ORANGE"):
        assert secret not in found


async def test_areas_are_told_apart(hass) -> None:
    MockConfigEntry(domain=DOMAIN, title="Mobile antennas").add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["data_schema"]({})[CONF_NAME] == "Mobile antennas 2"


@pytest.mark.parametrize("place", ["nan,3", "45,inf", "91,3", "45,181"])
def test_bad_location_does_not_hide_other_sites(place) -> None:
    records = [_system(1, "A", "5G", place), _system(2, "B", "4G", "45,3")]
    result = summarize(records, 45, 3)
    assert result["nearest_distance_m"] == 0
    assert result["antennas_count"] == 2
