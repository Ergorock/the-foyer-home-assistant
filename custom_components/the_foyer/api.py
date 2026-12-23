"""Accès aux listes de the-foyer.eu avec une clé créée dans le profil."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from http import HTTPStatus
from typing import Any
from urllib.parse import urlencode

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import BASE_URL

SHOPPING = "shopping"
TASKS = "tasks"

LUNCH = "lunch"
DINNER = "dinner"


class FoyerError(Exception):
    """Le site ne répond pas comme prévu."""


class FoyerAuthError(FoyerError):
    """Clé révoquée ou inconnue."""


class FoyerNotFoundError(FoyerError):
    """Liste ou élément supprimé, ou qui n'est plus partagé."""


class FoyerRefusedError(FoyerError):
    """Demande refusée ; le message, en français, vient du site."""


@dataclass(frozen=True, slots=True)
class Person:
    """Une personne de la famille."""

    id: int
    name: str
    avatar: dict[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class Item:
    """Un article ou une tâche."""

    id: int
    name: str
    description: str | None
    completed: bool
    completed_at: datetime | None
    quantity: str | None = None
    due_on: date | None = None
    assignee_id: int | None = None
    assignee: str | None = None
    aisle_id: int | None = None
    image: str | None = None
    priority: str | None = None
    recurrence: str | None = None


@dataclass(frozen=True, slots=True)
class FoyerList:
    """Une liste de courses ou de tâches."""

    kind: str
    id: int
    name: str
    items: tuple[Item, ...]
    people: tuple[Person, ...] = ()
    icon: str | None = None
    aisles: tuple[dict[str, Any], ...] = ()

    @property
    def key(self) -> str:
        """Identifiant unique : les deux sortes de listes ont chacune leur numérotation."""
        return f"{self.kind}_{self.id}"


@dataclass(frozen=True, slots=True)
class Meal:
    """Un plat au menu, le midi ou le soir."""

    id: int
    day: date
    slot: str
    name: str
    recipe_url: str | None = None
    source_url: str | None = None


@dataclass(frozen=True, slots=True)
class FoyerCalendar:
    """Un calendrier de l'agenda : celui d'une personne, ou un autre."""

    id: int
    name: str
    color: str
    person_id: int | None = None


@dataclass(frozen=True, slots=True)
class Agenda:
    """Les calendriers ; la révision change dès qu'un événement change."""

    revision: str
    calendars: tuple[FoyerCalendar, ...]


@dataclass(frozen=True, slots=True)
class Event:
    """Une date d'un événement. Avec « id », « day » la désigne dans une série."""

    id: int
    day: str
    calendar_ids: tuple[int, ...]
    title: str
    start: date | datetime
    end: date | datetime
    location: str | None
    description: str | None
    rrule: str | None


@dataclass(frozen=True, slots=True)
class FoyerData:
    """Tout ce que la clé permet de voir."""

    user: Person
    members: tuple[Person, ...]
    lists: dict[str, FoyerList]
    meals: tuple[Meal, ...] | None = None
    """Dans l'ordre des repas ; None si le site ne connaît pas encore les menus."""

    agenda: Agenda | None = None
    """None si le site ne connaît pas encore l'agenda."""

    events: tuple[Event, ...] = ()
    """Événements de la période suivie, dans l'ordre."""

    def dishes(self, day: date, slot: str) -> tuple[Meal, ...]:
        """Plats d'un repas."""
        return tuple(meal for meal in self.meals or () if meal.day == day and meal.slot == slot)


def _person(data: dict[str, Any]) -> Person:
    return Person(id=data["id"], name=data["name"], avatar=data.get("avatar"))


def _item(data: dict[str, Any]) -> Item:
    return Item(
        id=data["id"],
        name=data["name"],
        description=data["description"],
        completed=data["completed"],
        completed_at=_datetime(data["completed_at"]),
        quantity=data.get("quantity") or None,
        due_on=date.fromisoformat(data["due_on"]) if data.get("due_on") else None,
        assignee_id=data.get("assignee_id"),
        assignee=data.get("assignee"),
        aisle_id=data.get("aisle_id"),
        image=data.get("image"),
        priority=data.get("priority"),
        recurrence=data.get("recurrence"),
    )


def _datetime(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def _list(data: dict[str, Any]) -> FoyerList:
    return FoyerList(
        kind=data["kind"],
        id=data["id"],
        name=data["name"],
        items=tuple(_item(item) for item in data["items"]),
        people=tuple(_person(person) for person in data.get("people", ())),
        icon=data.get("icon"),
        aisles=tuple(data.get("aisles", ())),
    )


def _meal(data: dict[str, Any]) -> Meal:
    return Meal(
        id=data["id"],
        day=date.fromisoformat(data["date"]),
        slot=data["slot"],
        name=data["name"],
        recipe_url=data.get("recipe_url"),
        source_url=data.get("source_url"),
    )


def _agenda(data: dict[str, Any]) -> Agenda:
    return Agenda(
        revision=data["revision"],
        calendars=tuple(
            FoyerCalendar(
                id=entry["id"],
                name=entry["name"],
                color=entry["color"],
                person_id=entry.get("person_id"),
            )
            for entry in data["calendars"]
        ),
    )


def _event(data: dict[str, Any]) -> Event:
    # Une journée entière s'écrit sans heure.
    kind = date if len(data["start"]) == len("2026-12-22") else datetime
    return Event(
        id=data["id"],
        day=data["date"],
        calendar_ids=tuple(data["calendar_ids"]),
        title=data["title"],
        start=kind.fromisoformat(data["start"]),
        end=kind.fromisoformat(data["end"]),
        location=data["location"],
        description=data["description"],
        rrule=data["rrule"],
    )


class FoyerClient:
    """Client de l'API. Chaque modification renvoie la liste à jour."""

    def __init__(self, session: ClientSession, key: str) -> None:
        """Prépare le client, sans rien demander au site."""
        self._session = session
        self._key = key

    async def fetch(self) -> FoyerData:
        """Lit toutes les listes."""
        data = await self._request("GET", "/lists")
        try:
            lists = [_list(entry) for entry in data["lists"]]
            meals = data.get("meals")
            agenda = data.get("agenda")
            return FoyerData(
                user=_person(data["user"]),
                members=tuple(_person(member) for member in data["members"]),
                lists={entry.key: entry for entry in lists},
                meals=None if meals is None else tuple(_meal(meal) for meal in meals),
                agenda=None if agenda is None else _agenda(agenda),
            )
        except (AttributeError, KeyError, TypeError, ValueError) as err:
            raise FoyerError("Réponse inattendue") from err

    async def add(self, target: FoyerList, fields: dict[str, Any]) -> FoyerList:
        """Ajoute un élément."""
        return await self._change("POST", self._path(target), fields)

    async def update(self, target: FoyerList, item_id: int, fields: dict[str, Any]) -> FoyerList:
        """Modifie seulement les champs envoyés."""
        return await self._change("PATCH", f"{self._path(target)}/{item_id}", fields)

    async def delete(self, target: FoyerList, item_ids: list[int]) -> FoyerList:
        """Supprime des éléments."""
        return await self._change("POST", f"{self._path(target)}/delete", {"ids": item_ids})

    async def add_meal(self, fields: dict[str, Any]) -> tuple[Meal, ...]:
        """Met un plat au menu."""
        return await self._change_menu("POST", "/meals", fields)

    async def update_meal(self, meal_id: int, fields: dict[str, Any]) -> tuple[Meal, ...]:
        """Modifie seulement les champs envoyés."""
        return await self._change_menu("PATCH", f"/meals/{meal_id}", fields)

    async def delete_meal(self, meal_id: int) -> tuple[Meal, ...]:
        """Retire un plat du menu."""
        return await self._change_menu("DELETE", f"/meals/{meal_id}")

    async def recipe_names(self) -> list[str]:
        """Noms des recettes connues du site."""
        data = await self._request("GET", "/recipes")
        try:
            return [str(recipe["name"]) for recipe in data["recipes"]]
        except (KeyError, TypeError) as err:
            raise FoyerError("Réponse inattendue") from err

    async def import_recipes(self, source: str, recipes: list[dict[str, Any]]) -> None:
        """Remplace sur le site toutes les recettes venues de cette source."""
        await self._request("PUT", "/recipes", {"source": source, "recipes": recipes})

    async def events(self, start: date, end: date) -> tuple[Agenda, tuple[Event, ...]]:
        """Événements d'une période, dernier jour exclu, avec l'agenda au même instant."""
        events: dict[tuple[int, str], Event] = {}
        while True:
            # Le site limite la longueur d'une période.
            until = min(end, start + timedelta(days=700))
            data = await self._request("GET", f"/events?from={start}&to={until}")
            try:
                agenda = _agenda(data["agenda"])
                for event in map(_event, data["events"]):
                    events[event.id, event.day] = event
            except (AttributeError, KeyError, TypeError, ValueError) as err:
                raise FoyerError("Réponse inattendue") from err
            if until >= end:
                return agenda, tuple(events.values())
            start = until

    async def add_event(self, fields: dict[str, Any]) -> None:
        """Ajoute un événement."""
        await self._request("POST", "/events", fields)

    async def update_event(self, event_id: int, fields: dict[str, Any]) -> None:
        """Modifie seulement les champs envoyés."""
        await self._request("PATCH", f"/events/{event_id}", fields)

    async def delete_event(self, event_id: int, fields: dict[str, Any]) -> None:
        """Supprime un événement, ou une partie d'une série."""
        await self._request("DELETE", f"/events/{event_id}?{urlencode(fields)}")

    async def import_events(self, fields: dict[str, Any]) -> int:
        """Copie des événements ; ceux qui l'ont déjà été sont ignorés."""
        data = await self._request("POST", "/events/import", fields)
        try:
            return int(data["imported"])
        except (KeyError, TypeError, ValueError) as err:
            raise FoyerError("Réponse inattendue") from err

    async def _change_menu(
        self, method: str, path: str, fields: dict[str, Any] | None = None
    ) -> tuple[Meal, ...]:
        data = await self._request(method, path, fields)
        try:
            return tuple(_meal(meal) for meal in data["meals"])
        except (AttributeError, KeyError, TypeError, ValueError) as err:
            raise FoyerError("Réponse inattendue") from err

    @staticmethod
    def _path(target: FoyerList) -> str:
        return f"/{target.kind}/{target.id}/items"

    async def _change(self, method: str, path: str, fields: dict[str, Any]) -> FoyerList:
        data = await self._request(method, path, fields)
        try:
            return _list(data)
        except (AttributeError, KeyError, TypeError, ValueError) as err:
            raise FoyerError("Réponse inattendue") from err

    async def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        try:
            async with self._session.request(
                method,
                f"{BASE_URL}/api/v1{path}",
                json=body,
                headers={
                    "Authorization": f"Bearer {self._key}",
                    "Accept": "application/json",
                },
                timeout=ClientTimeout(total=20),
                # La clé ne doit jamais suivre une redirection vers un autre site.
                allow_redirects=False,
            ) as response:
                if response.status == HTTPStatus.UNAUTHORIZED:
                    raise FoyerAuthError("Clé refusée")
                if response.status in (HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND):
                    raise FoyerNotFoundError(f"Réponse {response.status}")
                data = await response.json()
                if response.status == HTTPStatus.UNPROCESSABLE_ENTITY:
                    raise FoyerRefusedError(str(data["message"]))
                if response.status != HTTPStatus.OK:
                    raise FoyerError(f"Réponse {response.status}")
                return data
        except (TimeoutError, ClientError, KeyError, TypeError, ValueError) as err:
            raise FoyerError(f"Site injoignable : {type(err).__name__}") from err
