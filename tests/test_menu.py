"""Menu des repas : calendrier, capteurs et carte."""

from datetime import datetime

import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.the_foyer.const import UPDATE_INTERVAL
from homeassistant.util import dt as dt_util

from .conftest import API

CALENDAR = "calendar.the_foyer_meals"
LUNCH = "sensor.the_foyer_lunch"
DINNER = "sensor.the_foyer_dinner"
RECIPE = "https://the-foyer.eu/repas/recettes/4"


def meal(meal_id, day, slot, name, recipe_url=None):
    """Un plat tel que le site le renvoie."""
    return {"id": meal_id, "date": day, "slot": slot, "name": name, "recipe_url": recipe_url}


@pytest.fixture
def data(data):
    """Ajoute un menu au site."""
    data["meals"] = [
        meal(1, "2026-12-23", "lunch", "Restes"),
        meal(2, "2026-12-23", "dinner", "Pizza", RECIPE),
        meal(3, "2026-12-23", "dinner", "Salade"),
        meal(4, "2026-12-24", "dinner", "Dinde"),
    ]
    return data


@pytest.fixture(autouse=True)
async def _paris(hass, freezer):
    """Mercredi 23 décembre, 14 h à Paris."""
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-12-23 13:00:00+00:00")


async def test_calendar(hass, loaded) -> None:
    """Un événement par repas ; l'état montre le prochain."""
    state = hass.states.get(CALENDAR)
    assert state.state == "off"
    assert state.attributes["message"] == "Pizza, Salade"
    assert state.attributes["start_time"] == "2026-12-23 19:00:00"
    assert state.attributes["description"] == RECIPE

    response = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": CALENDAR,
            "start_date_time": "2026-12-23 12:30:00",
            "end_date_time": "2026-12-24 19:00:00",
        },
        blocking=True,
        return_response=True,
    )
    events = response[CALENDAR]["events"]
    assert [event["summary"] for event in events] == ["Restes", "Pizza, Salade"]
    assert events[0]["start"] == "2026-12-23T12:00:00+01:00"
    assert events[0]["end"] == "2026-12-23T13:00:00+01:00"


async def test_sensors_follow_the_day(hass, freezer, loaded) -> None:
    """Les plats du jour, et ceux du lendemain après minuit."""
    assert hass.states.get(LUNCH).state == "Restes"
    assert hass.states.get(DINNER).state == "Pizza, Salade"

    freezer.move_to("2026-12-23 23:01:00+00:00")
    async_fire_time_changed(hass, dt_util.utcnow() + UPDATE_INTERVAL)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(LUNCH).state == "unknown"
    assert hass.states.get(DINNER).state == "Dinde"


async def test_calendar_is_on_during_the_meal(hass, freezer, site, entry) -> None:
    """Le calendrier déclenche les automatisations à l'heure du repas."""
    freezer.move_to(datetime(2026, 12, 23, 18, 30, tzinfo=dt_util.UTC))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(CALENDAR).state == "on"


async def test_site_without_menu(hass, data, aioclient_mock, entry) -> None:
    """Un site d'avant les menus : listes intactes, menu indisponible."""
    del data["meals"]
    aioclient_mock.get(f"{API}/lists", json=data)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(CALENDAR).state == "unavailable"
    assert hass.states.get(DINNER).state == "unavailable"
    assert hass.states.get("todo.the_foyer_maison").state == "2"


async def test_card(hass, loaded, hass_ws_client) -> None:
    """La carte reçoit les plats et leurs recettes."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "the_foyer/subscribe"})
    assert (await client.receive_json())["success"]
    menu = (await client.receive_json())["event"]["entities"][CALENDAR]
    assert menu["kind"] == "menu"
    assert menu["url"] == "https://the-foyer.eu/repas"
    assert menu["meals"][1] == {
        "date": "2026-12-23",
        "slot": "dinner",
        "name": "Pizza",
        "url": RECIPE,
    }
