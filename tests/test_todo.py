"""Listes affichées et modifications envoyées."""

from copy import deepcopy
from datetime import timedelta

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.the_foyer.const import CONF_DEFAULT_LIST
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er

from .conftest import API, KEY, SHOPPING, TASKS, item

LIST = "todo.the_foyer_semaine"
HOUSE = "todo.the_foyer_maison"
SAM = "todo.the_foyer_tasks_sam"


async def items(hass, entity_id):
    """Éléments que voit une automatisation."""
    result = await hass.services.async_call(
        "todo",
        "get_items",
        {"entity_id": entity_id, "status": ["needs_action", "completed"]},
        blocking=True,
        return_response=True,
    )
    return result[entity_id]["items"]


async def call(hass, action, entity_id, **fields):
    """Action faite par une personne ou une automatisation."""
    await hass.services.async_call(
        "todo", action, {"entity_id": entity_id, **fields}, blocking=True
    )


async def later(hass, freezer):
    """Lecture suivante."""
    freezer.tick(timedelta(seconds=31))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


def sent(site):
    """Dernière demande : méthode, adresse, contenu."""
    method, url, body, headers = site.mock_calls[-1]
    assert headers["Authorization"] == f"Bearer {KEY}"
    return method, str(url).removeprefix(API), body


async def test_lists_and_people(hass, loaded) -> None:
    """Une liste à cocher par liste et par personne."""
    states = {state.entity_id: state.state for state in hass.states.async_all("todo")}
    assert states == {LIST: "1", HOUSE: "2", SAM: "1", "todo.the_foyer_tasks_camille": "0"}

    [milk] = await items(hass, LIST)
    assert (milk["summary"], milk["description"]) == ("Lait", "Quantité : 1,5 L\nEntier")
    mow, tidy = await items(hass, HOUSE)
    assert (mow["summary"], mow["due"], mow["description"]) == (
        "Tondre",
        "2026-12-24",
        "Pour : Sam",
    )
    assert "description" not in tidy
    [mow] = await items(hass, SAM)
    assert mow["description"] == "Liste : Maison"


async def test_adding(hass, loaded, site) -> None:
    """L'ajout montre aussitôt la liste renvoyée par le site."""
    updated = deepcopy(SHOPPING)
    updated["items"].append(item(2, "Pain", quantity=""))
    site.post(f"{API}/shopping/1/items", json=updated)
    await call(hass, "add_item", LIST, item="Pain", description="Complet")
    assert sent(site) == ("POST", "/shopping/1/items", {"name": "Pain", "description": "Complet"})
    assert hass.states.get(LIST).state == "2"


async def test_adding_to_a_person_assigns_the_task(hass, loaded, site) -> None:
    """Une seule liste de tâches : c'est là que l'ajout est rangé."""
    site.post(f"{API}/tasks/1/items", json=TASKS)
    await call(hass, "add_item", SAM, item="Vaisselle", due_date="2026-12-25")
    assert sent(site) == (
        "POST",
        "/tasks/1/items",
        {"name": "Vaisselle", "description": None, "due_on": "2026-12-25", "assignee_id": 2},
    )


async def test_several_task_lists_need_a_choice(hass, site, data, entry) -> None:
    """Sans choix, pas d'ajout ; avec un choix, ou une liste non partagée."""
    other = {**deepcopy(TASKS), "id": 2, "name": "Jardin", "items": []}
    private = {**deepcopy(other), "id": 3, "name": "Secret", "people": [data["user"]]}
    data["lists"] += [other, private]
    site.clear_requests()
    site.get(f"{API}/lists", json=data)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    with pytest.raises(HomeAssistantError):
        await call(hass, "add_item", SAM, item="Vaisselle")

    for chosen, works in (("tasks_2", True), ("tasks_3", False), ("tasks_9", False)):
        hass.config_entries.async_update_entry(entry, options={CONF_DEFAULT_LIST: chosen})
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        site.post(f"{API}/tasks/2/items", json=other)
        if works:
            await call(hass, "add_item", SAM, item="Vaisselle")
            assert sent(site)[1] == "/tasks/2/items"
        else:
            with pytest.raises(HomeAssistantError):
                await call(hass, "add_item", SAM, item="Vaisselle")


async def test_updating_sends_only_what_changed(hass, loaded, site) -> None:
    """Quantité et personne ne s'enregistrent jamais dans la description."""
    site.patch(f"{API}/shopping/1/items/1", json=SHOPPING)
    site.patch(f"{API}/tasks/1/items/2", json=TASKS)
    await call(hass, "update_item", LIST, item="Lait", status="completed")
    assert sent(site) == ("PATCH", "/shopping/1/items/1", {"completed": True})
    await call(hass, "update_item", LIST, item="Lait", rename="Lait entier")
    assert sent(site)[2] == {"name": "Lait entier"}
    await call(hass, "update_item", LIST, item="Lait", description="Quantité : 1,5 L\nBio")
    assert sent(site)[2] == {"description": "Bio"}
    await call(hass, "update_item", LIST, item="Lait", description="Quantité : 1,5 L")
    assert sent(site)[2] == {"description": None}
    await call(hass, "update_item", SAM, item="Tondre", due_date="2026-12-26")
    assert sent(site) == ("PATCH", "/tasks/1/items/2", {"due_on": "2026-12-26"})

    count = site.call_count
    await call(hass, "update_item", LIST, item="Lait", rename="Lait")
    assert site.call_count == count


async def test_deleting(hass, loaded, site) -> None:
    """Suppression dans la liste d'origine."""
    updated = {**deepcopy(TASKS), "items": TASKS["items"][:1]}
    site.post(f"{API}/tasks/1/items/delete", json=updated)
    await call(hass, "remove_item", SAM, item=["Tondre"])
    assert sent(site) == ("POST", "/tasks/1/items/delete", {"ids": [2]})
    assert (hass.states.get(SAM).state, hass.states.get(HOUSE).state) == ("0", "1")


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (422, ServiceValidationError),
        (403, HomeAssistantError),
        (404, HomeAssistantError),
        (500, HomeAssistantError),
        (302, HomeAssistantError),
    ],
)
async def test_refused_changes_are_explained(hass, loaded, site, status, error) -> None:
    """Le refus arrive jusqu'à la personne, et la liste reste affichée."""
    site.post(f"{API}/shopping/1/items", status=status, json={"message": "Cette liste est pleine."})
    with pytest.raises(error) as caught:
        await call(hass, "add_item", LIST, item="Pain")
    if status == 422:
        assert caught.value.translation_placeholders == {"reason": "Cette liste est pleine."}
    assert hass.states.get(LIST).state == "1"


async def test_a_revoked_key_asks_for_a_new_one(hass, loaded, site) -> None:
    """Dès la première modification refusée."""
    site.post(f"{API}/shopping/1/items", status=401, json={"message": "x"})
    with pytest.raises(HomeAssistantError):
        await call(hass, "add_item", LIST, item="Pain")
    await hass.async_block_till_done()
    assert [flow["step_id"] for flow in hass.config_entries.flow.async_progress()] == [
        "reauth_confirm"
    ]


async def test_lists_come_go_and_change_name(
    hass, loaded, site, data, freezer: FrozenDateTimeFactory
) -> None:
    """Partages et départs suivis sans redémarrer."""
    data["lists"] = [
        {**deepcopy(TASKS), "name": "La maison"},
        {**deepcopy(SHOPPING), "id": 5, "name": "Bricolage"},
    ]
    data["members"] = data["members"][:1]
    site.clear_requests()
    site.get(f"{API}/lists", json=data)
    await later(hass, freezer)
    assert {state.entity_id for state in hass.states.async_all("todo")} == {
        HOUSE,
        "todo.the_foyer_bricolage",
        "todo.the_foyer_tasks_camille",
    }
    assert hass.states.get(HOUSE).name == "The Foyer La maison"
    assert er.async_get(hass).async_get(LIST) is None

    # Partagée à nouveau : elle revient.
    data["lists"].append(SHOPPING)
    site.clear_requests()
    site.get(f"{API}/lists", json=data)
    await later(hass, freezer)
    assert hass.states.get(LIST).state == "1"


async def test_an_outage_keeps_the_lists(hass, loaded, site, freezer) -> None:
    """Indisponibles pendant la panne, jamais supprimées."""
    for answer in (
        {"status": 503},
        {"exc": TimeoutError},
        {"json": {"lists": 1}},
        {"text": "<html>"},
    ):
        site.clear_requests()
        site.get(f"{API}/lists", **answer)
        await later(hass, freezer)
        assert hass.states.get(LIST).state == "unavailable"
    site.clear_requests()
    site.get(
        f"{API}/lists",
        json={"user": {"id": 1, "name": "Camille"}, "members": [], "lists": [SHOPPING]},
    )
    await later(hass, freezer)
    assert hass.states.get(LIST).state == "1"


async def test_unloading(hass, loaded) -> None:
    """Arrêt propre."""
    assert await hass.config_entries.async_unload(loaded.entry_id)
    assert loaded.state is ConfigEntryState.NOT_LOADED
