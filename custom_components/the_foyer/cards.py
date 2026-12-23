"""Cartes des tableaux de bord, et ce qu'elles affichent de plus qu'une liste à cocher."""

from __future__ import annotations

from datetime import date, datetime, timedelta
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
from homeassistant.util import dt as dt_util

from .api import DINNER, LUNCH, SHOPPING, TASKS, Event, FoyerError, FoyerList, Item, Person
from .calendar import MAX_RANGE, moment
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
    for command in (
        ws_add_task,
        ws_recipes,
        ws_save_meal,
        ws_delete_meal,
        ws_events,
        ws_save_event,
        ws_delete_event,
    ):
        websocket_api.async_register_command(hass, command)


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
            # Absent des versions d'avant la 0.4 : la carte sait alors qu'il faut redémarrer.
            "editable": True,
            "meals": [
                {
                    "id": meal.id,
                    "date": meal.day.isoformat(),
                    "slot": meal.slot,
                    "name": meal.name,
                    # Dans Mealie de préférence : la préparation y est.
                    "url": meal.source_url or meal.recipe_url,
                }
                for meal in data.meals
            ],
        }
    if data.agenda is not None:
        people = {member.id: member for member in data.members}
        for entity_id, calendar_id in _calendars(hass, coordinator).items():
            calendar = next(entry for entry in data.agenda.calendars if entry.id == calendar_id)
            person = people.get(calendar.person_id)
            entities[entity_id] = common | {
                "kind": "agenda",
                "id": calendar.id,
                "name": calendar.name,
                "color": calendar.color,
                "avatar": person and person.avatar,
                "url": f"{BASE_URL}/agenda",
                # Les événements se demandent à part, quand elle change.
                "revision": data.agenda.revision,
            }
    return entities


@callback
def _calendars(hass: HomeAssistant, coordinator: FoyerCoordinator) -> dict[str, int]:
    """Calendriers de l'agenda, par identifiant d'entité."""
    registry = er.async_get(hass)
    account = coordinator.config_entry.unique_id
    agenda = coordinator.data.agenda
    return {
        entity_id: calendar.id
        for calendar in (agenda.calendars if agenda else ())
        if (
            entity_id := registry.async_get_entity_id(
                Platform.CALENDAR, DOMAIN, f"{account}_calendar_{calendar.id}"
            )
        )
    }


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


def _menu(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    entity_id: str,
    policy: str = POLICY_CONTROL,
) -> FoyerCoordinator:
    """Compte auquel appartient ce menu, si la personne connectée y a droit."""
    if not connection.user.permissions.check_entity(entity_id, policy):
        raise Unauthorized(entity_id=entity_id)
    entity = er.async_get(hass).async_get(entity_id)
    coordinator: FoyerCoordinator | None = (
        hass.data[DOMAIN].get(entity.config_entry_id) if entity else None
    )
    if coordinator is None or coordinator.data.meals is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")
    return coordinator


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/recipes",
        vol.Required("entity_id"): cv.entity_domain(Platform.CALENDAR),
    }
)
@websocket_api.async_response
async def ws_recipes(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Noms des recettes, à proposer pendant la saisie."""
    coordinator = _menu(hass, connection, msg["entity_id"], POLICY_READ)
    try:
        names = await coordinator.client.recipe_names()
    except FoyerError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="cannot_connect"
        ) from err
    connection.send_result(msg["id"], {"names": names})


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/save_meal",
        vol.Required("entity_id"): cv.entity_domain(Platform.CALENDAR),
        vol.Optional("meal_id"): vol.Coerce(int),
        vol.Required("date"): cv.date,
        vol.Required("slot"): vol.In((LUNCH, DINNER)),
        vol.Required("name"): vol.All(cv.string, vol.Strip, vol.Length(min=1, max=120)),
    }
)
@websocket_api.async_response
async def ws_save_meal(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Ajoute un plat au menu, ou modifie celui qui est désigné."""
    coordinator = _menu(hass, connection, msg["entity_id"])
    fields = {"date": msg["date"].isoformat(), "slot": msg["slot"], "name": msg["name"]}
    client = coordinator.client
    await coordinator.async_change_menu(
        client.update_meal(msg["meal_id"], fields) if "meal_id" in msg else client.add_meal(fields)
    )
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/delete_meal",
        vol.Required("entity_id"): cv.entity_domain(Platform.CALENDAR),
        vol.Required("meal_id"): vol.Coerce(int),
    }
)
@websocket_api.async_response
async def ws_delete_meal(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Retire un plat du menu."""
    coordinator = _menu(hass, connection, msg["entity_id"])
    await coordinator.async_change_menu(coordinator.client.delete_meal(msg["meal_id"]))
    connection.send_result(msg["id"])


SCOPES = ("one", "following", "all")


def _day_or_time(value: Any) -> date | datetime:
    """« 2026-12-23 » pour une journée entière, sinon une heure."""
    return cv.date(value) if isinstance(value, str) and len(value) == 10 else cv.datetime(value)


def _clock(value: date | datetime) -> str:
    """Heure de Home Assistant, telle qu'on la lit sur l'horloge."""
    if isinstance(value, datetime):
        return dt_util.as_local(value).strftime("%Y-%m-%dT%H:%M")
    return value.isoformat()


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/events",
        vol.Required("start"): cv.date,
        vol.Required("end"): cv.date,
    }
)
@websocket_api.async_response
async def ws_events(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Événements d'une période (dernier jour exclu), chacun une fois, avec tous ses calendriers."""
    start: date = msg["start"]
    end = min(msg["end"], start + MAX_RANGE)
    allowed = connection.user.permissions.check_entity
    found: dict[tuple[int, str], dict[str, Any]] = {}
    for coordinator in list(hass.data[DOMAIN].values()):
        calendars = {
            calendar_id: entity_id
            for entity_id, calendar_id in _calendars(hass, coordinator).items()
            if allowed(entity_id, POLICY_READ)
        }
        if not calendars:
            continue
        # Un jour de marge : le site compte en heure de Paris.
        day = timedelta(days=1)
        for event in await coordinator.async_events(start - day, end + day):
            entities = [calendars[key] for key in event.calendar_ids if key in calendars]
            first, last = _clock(event.start), _clock(event.end)
            # Deux comptes d'une même famille voient les mêmes événements.
            if (
                not entities
                or (event.id, event.day) in found
                or first >= end.isoformat()
                or (last <= start.isoformat() and first < start.isoformat())
            ):
                continue
            found[event.id, event.day] = {
                "id": event.id,
                "date": event.day,
                "entities": entities,
                "title": event.title,
                "start": first,
                "end": last,
                "all_day": not isinstance(event.start, datetime),
                "location": event.location,
                "description": event.description,
                "repeats": event.rrule is not None,
            }
    connection.send_result(
        msg["id"], {"events": sorted(found.values(), key=lambda event: event["start"])}
    )


def _agenda(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, entity_ids: list[str]
) -> tuple[FoyerCoordinator, list[int]]:
    """Compte et numéros de ces calendriers, si la personne connectée peut tous les modifier."""
    _check(connection, entity_ids)
    for coordinator in hass.data[DOMAIN].values():
        calendars = _calendars(hass, coordinator)
        if all(entity_id in calendars for entity_id in entity_ids):
            return coordinator, [calendars[entity_id] for entity_id in entity_ids]
    raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")


def _check(connection: websocket_api.ActiveConnection, entity_ids: list[str]) -> None:
    for entity_id in entity_ids:
        if not connection.user.permissions.check_entity(entity_id, POLICY_CONTROL):
            raise Unauthorized(entity_id=entity_id)


async def _hidden(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    coordinator: FoyerCoordinator,
    msg: dict[str, Any],
) -> list[int]:
    """Calendriers de cet événement que la personne ne voit pas : elle ne peut pas l'en retirer."""
    day: date = msg["date"]
    events: tuple[Event, ...] = await coordinator.async_events(day, day + timedelta(days=1))
    event = next(
        (one for one in events if one.id == msg["event_id"] and one.day == day.isoformat()), None
    )
    if event is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")
    entity_ids = {number: entity_id for entity_id, number in _calendars(hass, coordinator).items()}
    allowed = connection.user.permissions.check_entity
    seen = [
        number
        for number in event.calendar_ids
        if number in entity_ids and allowed(entity_ids[number], POLICY_READ)
    ]
    if not seen:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")
    _check(connection, [entity_ids[number] for number in seen])
    return [number for number in event.calendar_ids if number not in seen]


ENTITY_IDS = vol.All(cv.ensure_list, [cv.entity_domain(Platform.CALENDAR)], vol.Length(min=1))


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/save_event",
        vol.Required("entity_ids"): ENTITY_IDS,
        vol.Inclusive("event_id", "event"): vol.Coerce(int),
        vol.Inclusive("date", "event"): cv.date,
        vol.Optional("scope", default="all"): vol.In(SCOPES),
        vol.Required("title"): vol.All(cv.string, vol.Strip, vol.Length(min=1, max=200)),
        vol.Required("start"): _day_or_time,
        vol.Required("end"): _day_or_time,
        vol.Optional("location"): vol.Any(None, vol.All(cv.string, vol.Length(max=200))),
        vol.Optional("description"): vol.Any(None, vol.All(cv.string, vol.Length(max=5000))),
        vol.Optional("rrule"): vol.Any(None, vol.All(cv.string, vol.Length(max=300))),
    }
)
@websocket_api.async_response
async def ws_save_event(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Ajoute un événement à un ou plusieurs calendriers, ou modifie celui qui est désigné."""
    coordinator, calendar_ids = _agenda(hass, connection, msg["entity_ids"])
    fields: dict[str, Any] = {
        "title": msg["title"],
        "start": moment(msg["start"]),
        "end": moment(msg["end"]),
        "calendar_ids": calendar_ids,
    }
    # Un champ absent reste comme il est.
    fields |= {key: msg[key] or None for key in ("location", "description", "rrule") if key in msg}
    if "event_id" in msg:
        fields["calendar_ids"] += await _hidden(hass, connection, coordinator, msg)
        change = coordinator.client.update_event(msg["event_id"], fields | _target(msg))
    else:
        change = coordinator.client.add_event(fields)
    await coordinator.async_change_agenda(change)
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "the_foyer/delete_event",
        vol.Required("entity_ids"): ENTITY_IDS,
        vol.Required("event_id"): vol.Coerce(int),
        vol.Required("date"): cv.date,
        vol.Optional("scope", default="all"): vol.In(SCOPES),
    }
)
@websocket_api.async_response
async def ws_delete_event(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Supprime un événement de tous les calendriers que la personne voit."""
    coordinator, _ = _agenda(hass, connection, msg["entity_ids"])
    client = coordinator.client
    if hidden := await _hidden(hass, connection, coordinator, msg):
        change = client.update_event(msg["event_id"], {"calendar_ids": hidden} | _target(msg))
    else:
        change = client.delete_event(msg["event_id"], _target(msg))
    await coordinator.async_change_agenda(change)
    connection.send_result(msg["id"])


def _target(msg: dict[str, Any]) -> dict[str, Any]:
    """Dates visées dans une série. Même pour toutes, le site décale à partir de celle-ci."""
    return {"scope": msg["scope"], "date": msg["date"].isoformat()}
