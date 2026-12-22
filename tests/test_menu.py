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
        "id": 2,
        "date": "2026-12-23",
        "slot": "dinner",
        "name": "Pizza",
        "url": RECIPE,
    }


async def test_card_changes_the_menu(hass, data, site, loaded, hass_ws_client) -> None:
    """Ajouter, modifier et retirer un plat depuis la carte."""
    client = await hass_ws_client(hass)
    site.post(f"{API}/meals", json={"meals": [meal(9, "2026-12-23", "dinner", "Soupe")]})
    site.patch(f"{API}/meals/9", json={"meals": [meal(9, "2026-12-24", "lunch", "Tarte")]})
    site.delete(f"{API}/meals/9", json={"meals": []})
    site.get(f"{API}/recipes", json={"recipes": [{"id": 4, "name": "Pizza"}]})

    async def call(command, **fields):
        await client.send_json_auto_id(
            {"type": f"the_foyer/{command}", "entity_id": CALENDAR, **fields}
        )
        response = await client.receive_json()
        await hass.async_block_till_done()
        return response

    soup = {"date": "2026-12-23", "slot": "dinner", "name": "Soupe"}
    assert (await call("save_meal", **{**soup, "name": " Soupe "}))["success"]
    assert site.mock_calls[-1][2] == soup
    assert hass.states.get(DINNER).state == "Soupe"

    tart = {"date": "2026-12-24", "slot": "lunch", "name": "Tarte"}
    assert (await call("save_meal", meal_id=9, **tart))["success"]
    assert (site.mock_calls[-1][0], site.mock_calls[-1][2]) == ("PATCH", tart)
    assert hass.states.get(CALENDAR).attributes["message"] == "Tarte"

    assert (await call("recipes"))["result"] == {"names": ["Pizza"]}
    assert (await call("delete_meal", meal_id=9))["success"]
    assert hass.states.get(DINNER).state == "unknown"

    calls = len(site.mock_calls)
    assert not (await call("save_meal", **{**soup, "name": "  "}))["success"]
    assert not (await call("save_meal", **{**soup, "slot": "goûter"}))["success"]
    assert len(site.mock_calls) == calls


async def test_refusal_is_explained(hass, site, loaded, hass_ws_client) -> None:
    """Le message du site arrive jusqu'à la carte."""
    site.post(f"{API}/meals", status=422, json={"message": "Ce repas a déjà 10 plats."})
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "the_foyer/save_meal",
            "entity_id": CALENDAR,
            "date": "2026-12-23",
            "slot": "dinner",
            "name": "Soupe",
        }
    )
    assert "10 plats" in (await client.receive_json())["error"]["message"]


async def test_read_only_user_cannot_change_the_menu(
    hass, site, loaded, hass_ws_client, hass_read_only_access_token
) -> None:
    """Quelqu'un en lecture seule ne modifie rien."""
    client = await hass_ws_client(hass, hass_read_only_access_token)
    calls = len(site.mock_calls)
    dish = {"date": "2026-12-23", "slot": "dinner", "name": "X"}
    for message in (
        {"type": "the_foyer/save_meal", **dish},
        {"type": "the_foyer/delete_meal", "meal_id": 2},
    ):
        await client.send_json_auto_id({**message, "entity_id": CALENDAR})
        assert (await client.receive_json())["error"]["code"] == "unauthorized"
    assert len(site.mock_calls) == calls
