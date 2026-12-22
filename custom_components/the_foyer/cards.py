"""Cartes des tableaux de bord, et ce qu'elles affichent de plus qu'une liste à cocher."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.loader import async_get_integration

from .api import SHOPPING, TASKS, FoyerList, Item, Person
from .const import BASE_URL, CONF_DEFAULT_LIST, DOMAIN, MENU
from .coordinator import FoyerConfigEntry, FoyerCoordinator

SIGNAL = f"{DOMAIN}_cards"
CARDS_URL = f"/{DOMAIN}/cards.js"


async def async_setup_cards(hass: HomeAssistant) -> None:
    """Sert le fichier des cartes et ouvre leurs commandes."""
    hass.data[DOMAIN] = {}
    path = Path(__file__).parent / "frontend" / "cards.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARDS_URL, str(path), False)])
    # Le numéro de version fait charger le nouveau fichier après une mise à jour.
    version = (await async_get_integration(hass, DOMAIN)).version
    add_extra_js_url(hass, f"{CARDS_URL}?v={version}")
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_add_task)


@callback
def async_track(hass: HomeAssistant, entry: FoyerConfigEntry) -> None:
    """Prévient les cartes ouvertes de chaque changement."""
    coordinators: dict[str, FoyerCoordinator] = hass.data[DOMAIN]
    coordinators[entry.entry_id] = entry.runtime_data

    @callback
    def changed() -> None:
        async_dispatcher_send(hass, SIGNAL)

    @callback
    def stop() -> None:
        coordinators.pop(entry.entry_id, None)
        changed()

    entry.async_on_unload(entry.runtime_data.async_add_listener(changed))
    entry.async_on_unload(stop)
    changed()


def _person(person: Person | None) -> dict[str, Any] | None:
    return person and {"id": person.id, "name": person.name, "avatar": person.avatar}


def _item(entry_list: FoyerList, item: Item) -> dict[str, Any]:
    # Quelqu'un qui n'a plus accès à la liste garde son nom, sans image.
    assignee = next((p for p in entry_list.people if p.id == item.assignee_id), None)
    if assignee is None and item.assignee_id is not None:
        assignee = Person(item.assignee_id, item.assignee or "")
    return {
        "uid": str(item.id),
        "name": item.name,
        "description": item.description,
        "completed": item.completed,
        "completed_at": item.completed_at and item.completed_at.isoformat(),
        "quantity": item.quantity,
        "aisle_id": item.aisle_id,
        "image": item.image,
        "due": item.due_on and item.due_on.isoformat(),
        "priority": item.priority,
        "recurrence": item.recurrence,
        "assignee": _person(assignee),
        "list": entry_list.name,
    }


@callback
def _entities(hass: HomeAssistant, coordinator: FoyerCoordinator) -> dict[str, dict[str, Any]]:
    """Contenu de chaque entité du compte, par identifiant."""
    registry = er.async_get(hass)
    account = coordinator.config_entry.unique_id
    data = coordinator.data
    common = {"available": coordinator.last_update_success}
    default_list = coordinator.config_entry.options.get(CONF_DEFAULT_LIST)

    contents: dict[str, dict[str, Any]] = {}
    for key, entry_list in data.lists.items():
        contents[key] = common | {
            "kind": entry_list.kind,
            "name": entry_list.name,
            "icon": entry_list.icon,
            "url": f"{BASE_URL}/{'courses' if entry_list.kind == SHOPPING else 'taches'}"
            f"/{entry_list.id}",
            "default": key == default_list,
            "aisles": list(entry_list.aisles),
            "people": [_person(person) for person in entry_list.people],
            "items": [_item(entry_list, item) for item in entry_list.items],
        }
    for member in data.members:
        contents[f"person_{member.id}"] = common | {
            "kind": "person",
            "id": member.id,
            "name": member.name,
            "avatar": member.avatar,
            "url": f"{BASE_URL}/taches",
            "items": [
                _item(entry_list, item)
                for entry_list in data.lists.values()
                if entry_list.kind == TASKS
                for item in entry_list.items
                if item.assignee_id == member.id
            ],
        }

    entities = {
        entity_id: content
        for key, content in contents.items()
        if (entity_id := registry.async_get_entity_id(Platform.TODO, DOMAIN, f"{account}_{key}"))
    }
    menu = registry.async_get_entity_id(Platform.CALENDAR, DOMAIN, f"{account}_{MENU}")
    if menu and data.meals is not None:
        entities[menu] = common | {
            "kind": MENU,
            "url": f"{BASE_URL}/repas",
            "meals": [
                {
                    "date": meal.day.isoformat(),
                    "slot": meal.slot,
                    "name": meal.name,
                    "url": meal.recipe_url,
                }
                for meal in data.meals
            ],
        }
    return entities


@websocket_api.websocket_command({vol.Required("type"): "the_foyer/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Envoie les listes que la personne connectée a le droit de voir, puis leurs changements."""
    sent: dict[str, Any] | None = None

    @callback
    def send() -> None:
        nonlocal sent
        allowed = connection.user.permissions.check_entity
        entities = {
            entity_id: content
            for coordinator in hass.data[DOMAIN].values()
            for entity_id, content in _entities(hass, coordinator).items()
            if allowed(entity_id, POLICY_READ)
        }
        if entities != sent:
            sent = entities
            connection.send_event(msg["id"], {"entities": entities})

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL, send)
    connection.send_result(msg["id"])
    send()


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/add_task",
        vol.Required("entity_id"): cv.entity_domain(Platform.TODO),
        vol.Required("name"): vol.All(cv.string, vol.Strip, vol.Length(min=1, max=200)),
        vol.Optional("due"): cv.date,
        vol.Optional("assignee_id"): vol.Coerce(int),
    }
)
@websocket_api.async_response
async def ws_add_task(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Ajoute une tâche en la confiant à quelqu'un, ce que l'action « todo » ne permet pas."""
    entity_id: str = msg["entity_id"]
    if not connection.user.permissions.check_entity(entity_id, POLICY_CONTROL):
        raise Unauthorized(entity_id=entity_id)

    entity = er.async_get(hass).async_get(entity_id)
    coordinator = hass.data[DOMAIN].get(entity.config_entry_id) if entity else None
    entry_list = None
    if entity and coordinator:
        account = coordinator.config_entry.unique_id
        entry_list = coordinator.data.lists.get(entity.unique_id.removeprefix(f"{account}_"))
    if entry_list is None or entry_list.kind != TASKS:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")

    fields: dict[str, Any] = {"name": msg["name"], "assignee_id": msg.get("assignee_id")}
    due: date | None = msg.get("due")
    if due:
        fields["due_on"] = due.isoformat()
    await coordinator.async_change(coordinator.client.add(entry_list, fields))
    connection.send_result(msg["id"])
