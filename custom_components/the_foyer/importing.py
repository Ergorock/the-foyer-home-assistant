"""Copie, une fois, des événements d'un autre calendrier de Home Assistant."""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta
from hashlib import sha1
from typing import Any

from homeassistant.components.calendar import CalendarEvent
from homeassistant.components.calendar.const import DATA_COMPONENT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from .calendar import moment
from .coordinator import FoyerCoordinator

BEFORE = timedelta(days=365)
AFTER = timedelta(days=730)

MAX_DURATION = timedelta(days=366)
BATCH = 100


async def async_import(
    hass: HomeAssistant, coordinator: FoyerCoordinator, source: str, calendar_id: int
) -> int:
    """Renvoie le nombre d'événements ajoutés. Le calendrier d'origine n'est que lu."""
    entity = hass.data[DATA_COMPONENT].get_entity(source)
    if entity is None:
        raise HomeAssistantError(f"{source} not found")
    now = dt_util.now()
    until = now + AFTER
    found = await entity.async_get_events(hass, now - BEFORE, until)
    # Le site range les dates à l'heure de Paris.
    paris = await dt_util.async_get_time_zone("Europe/Paris")

    series: dict[str, list[CalendarEvent]] = defaultdict(list)
    for event in found:
        duration = event.end_datetime_local - event.start_datetime_local
        if duration > MAX_DURATION:
            continue
        # Une série : même identifiant, même règle et même contenu. Une date changée à part
        # n'a plus la même clé, et devient un événement à elle seule.
        when = event.start_datetime_local.time() if event.rrule else event.start
        series[_key(event.uid, event.rrule, event.summary, duration, event.all_day, when)].append(
            event
        )

    events: list[dict[str, Any]] = []
    for key, dates in series.items():
        first = min(dates, key=lambda event: event.start_datetime_local)
        entry = {
            "external_id": key,
            "title": first.summary.strip()[:200] or "Sans titre",
            "start": moment(first.start),
            "end": moment(first.end),
            "location": (first.location or "")[:200] or None,
            "description": (first.description or "")[:5000] or None,
        }
        if first.rrule:
            days = {
                event.start.isoformat()
                if event.all_day
                else event.start_datetime_local.astimezone(paris).date().isoformat()
                for event in dates
            }
            entry |= {"rrule": first.rrule[:300], "dates": sorted(days)}
        events.append(entry)

    imported = 0
    for index in range(0, len(events), BATCH):
        imported += await coordinator.client.import_events(
            {
                "source": source[:120],
                "calendar_id": calendar_id,
                # Dernier jour lu en entier.
                "until": (until - timedelta(days=1)).date().isoformat(),
                "events": events[index : index + BATCH],
            }
        )
    return imported


def _key(*parts: object) -> str:
    return sha1("|".join(map(str, parts)).encode(), usedforsecurity=False).hexdigest()
