"""Les calendriers de l'agenda, et le menu des repas."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Any, override

from homeassistant.components.calendar import (
    EVENT_DESCRIPTION,
    EVENT_END,
    EVENT_LOCATION,
    EVENT_RRULE,
    EVENT_START,
    EVENT_SUMMARY,
    CalendarEntity,
    CalendarEntityFeature,
    CalendarEvent,
)
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .api import DINNER, LUNCH, Event, FoyerCalendar, FoyerError
from .const import DOMAIN, MENU
from .coordinator import FoyerConfigEntry, FoyerCoordinator
from .entity import MenuEntity, device_info

PARALLEL_UPDATES = 0

START = {LUNCH: time(12), DINNER: time(19)}
DURATION = timedelta(hours=1)

THIS_AND_FUTURE = "THISANDFUTURE"

# Au-delà, une demande serait une erreur ou un abus.
MAX_RANGE = timedelta(days=3660)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FoyerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Le menu, et les calendriers de l'agenda : nouveaux, disparus."""
    coordinator = entry.runtime_data
    async_add_entities([MenuCalendar(coordinator, MENU)])
    prefix = f"{entry.unique_id}_calendar_"
    known: set[str] = set()

    @callback
    def sync() -> None:
        nonlocal known
        # Pas d'agenda : site pas encore à jour, et non calendriers supprimés.
        if (agenda := coordinator.data.agenda) is None:
            return
        entities = {
            f"{prefix}{calendar.id}": AgendaCalendar(
                coordinator, f"{prefix}{calendar.id}", calendar
            )
            for calendar in agenda.calendars
        }
        registry = er.async_get(hass)
        for registered in er.async_entries_for_config_entry(registry, entry.entry_id):
            if (
                registered.domain == Platform.CALENDAR
                and registered.unique_id.startswith(prefix)
                and registered.unique_id not in entities
            ):
                registry.async_remove(registered.entity_id)

        async_add_entities(entity for key, entity in entities.items() if key not in known)
        known = set(entities)

    entry.async_on_unload(coordinator.async_add_listener(sync))
    sync()


class AgendaCalendar(CoordinatorEntity[FoyerCoordinator], CalendarEntity):
    """Un calendrier de The Foyer, modifiable d'ici."""

    _attr_has_entity_name = True
    _attr_supported_features = (
        CalendarEntityFeature.CREATE_EVENT
        | CalendarEntityFeature.UPDATE_EVENT
        | CalendarEntityFeature.DELETE_EVENT
    )

    def __init__(
        self, coordinator: FoyerCoordinator, unique_id: str, calendar: FoyerCalendar
    ) -> None:
        """Retient le calendrier."""
        super().__init__(coordinator)
        self._id = calendar.id
        self._attr_unique_id = unique_id
        self._attr_device_info = device_info(coordinator)
        self._attr_name = calendar.name
        self._attr_initial_color = calendar.color

    @property
    def _calendar(self) -> FoyerCalendar | None:
        agenda = self.coordinator.data.agenda
        return (
            next((entry for entry in agenda.calendars if entry.id == self._id), None)
            if agenda
            else None
        )

    @property
    @override
    def available(self) -> bool:
        """Indisponible si le calendrier n'existe plus."""
        return super().available and self._calendar is not None

    @callback
    @override
    def _handle_coordinator_update(self) -> None:
        """Suit aussi le nom du calendrier."""
        if (calendar := self._calendar) is not None:
            self._attr_name = calendar.name
        super()._handle_coordinator_update()

    def _mine(self, events: tuple[Event, ...]) -> list[CalendarEvent]:
        return [
            CalendarEvent(
                start=event.start,
                end=event.end,
                summary=event.title,
                description=event.description,
                location=event.location,
                uid=str(event.id),
                recurrence_id=event.day if event.rrule else None,
                rrule=event.rrule,
            )
            for event in events
            if self._id in event.calendar_ids
        ]

    @property
    @override
    def event(self) -> CalendarEvent | None:
        """Événement en cours, ou le prochain."""
        if self._calendar is None:
            # Supprimé : Home Assistant ne doit plus rien programmer pour lui.
            return None
        now = dt_util.now()
        upcoming = [
            event
            for event in self._mine(self.coordinator.data.events)
            if event.end_datetime_local > now
        ]
        return min(upcoming, key=lambda event: event.start_datetime_local, default=None)

    @override
    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Événements d'une période, demandés au site s'ils ne sont pas en mémoire."""
        events = self.coordinator.data.events
        end_date = min(end_date, start_date + MAX_RANGE)
        # Un jour de marge : le site compte en heure de Paris.
        first, last = start_date.date() - timedelta(days=1), end_date.date() + timedelta(days=2)
        if first < self.coordinator.events_from or last > self.coordinator.events_to:
            try:
                events = (await self.coordinator.client.events(first, last))[1]
            except FoyerError as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="cannot_connect"
                ) from err
        found = [
            event
            for event in self._mine(events)
            if event.start_datetime_local < end_date
            and (
                event.end_datetime_local > start_date
                # Sans durée, un événement compte à son heure.
                or event.start_datetime_local == event.end_datetime_local == start_date
            )
        ]
        return sorted(found, key=lambda event: event.start_datetime_local)

    @override
    async def async_create_event(self, **kwargs: Any) -> None:
        """Ajoute un événement à ce calendrier."""
        await self.coordinator.async_change_agenda(
            self.coordinator.client.add_event(
                {**_fields(kwargs), "rrule": kwargs.get(EVENT_RRULE), "calendar_ids": [self._id]}
            )
        )

    @override
    async def async_update_event(
        self,
        uid: str,
        event: dict[str, Any],
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Modifie l'événement, dans tous les calendriers où il est."""
        target = _target(recurrence_id, recurrence_range)
        fields = _fields(event)
        if target["scope"] != "one":
            # Absente, la répétition est retirée.
            fields["rrule"] = event.get(EVENT_RRULE)
        await self.coordinator.async_change_agenda(
            self.coordinator.client.update_event(_event_id(uid), {**target, **fields})
        )

    @override
    async def async_delete_event(
        self,
        uid: str,
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Retire l'événement de ce calendrier ; il reste dans les autres."""
        await self.coordinator.async_change_agenda(
            self.coordinator.client.delete_event(
                _event_id(uid),
                {**_target(recurrence_id, recurrence_range), "calendar_id": self._id},
            )
        )


def _event_id(uid: str) -> int:
    try:
        return int(uid)
    except ValueError as err:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found") from err


def _target(recurrence_id: str | None, recurrence_range: str | None) -> dict[str, Any]:
    """Dates visées : une seule, celle-ci et les suivantes, ou toutes."""
    if not recurrence_id:
        return {"scope": "all"}
    return {
        "scope": "following" if recurrence_range == THIS_AND_FUTURE else "one",
        "date": recurrence_id,
    }


def _fields(event: dict[str, Any]) -> dict[str, Any]:
    """Traduit un événement pour le site. Un champ absent y reste comme il est."""
    fields: dict[str, Any] = {
        "title": event[EVENT_SUMMARY],
        "start": moment(event[EVENT_START]),
        "end": moment(event[EVENT_END]),
    }
    for key, name in ((EVENT_DESCRIPTION, "description"), (EVENT_LOCATION, "location")):
        if key in event:
            fields[name] = event[key] or None
    return fields


def moment(value: date | datetime) -> str:
    """Date, ou heure avec son décalage."""
    if isinstance(value, datetime):
        return dt_util.as_local(value).replace(microsecond=0).isoformat()
    return value.isoformat()


class MenuCalendar(MenuEntity, CalendarEntity):
    """Un événement par repas, avec tous ses plats. Il se modifie sur le site."""

    def _events(self) -> list[CalendarEvent]:
        data = self.coordinator.data
        meals = dict.fromkeys(
            (meal.day, meal.slot) for meal in data.meals or () if meal.slot in START
        )
        events = []
        for day, slot in meals:
            dishes = data.dishes(day, slot)
            start = datetime.combine(day, START[slot], dt_util.get_default_time_zone())
            events.append(
                CalendarEvent(
                    start=start,
                    end=start + DURATION,
                    summary=", ".join(dish.name for dish in dishes),
                    description="\n".join(dish.recipe_url for dish in dishes if dish.recipe_url)
                    or None,
                    uid=f"{day.isoformat()}-{slot}",
                )
            )
        return sorted(events, key=lambda event: event.start)

    @property
    @override
    def event(self) -> CalendarEvent | None:
        """Repas en cours, ou le prochain."""
        now = dt_util.now()
        return next((event for event in self._events() if event.end > now), None)

    @override
    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Repas d'une période."""
        return [
            event for event in self._events() if event.end > start_date and event.start < end_date
        ]
