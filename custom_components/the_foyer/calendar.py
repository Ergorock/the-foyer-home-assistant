"""Le menu des repas, sous forme de calendrier."""

from __future__ import annotations

from datetime import datetime, time, timedelta
from typing import override

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import DINNER, LUNCH
from .const import MENU
from .coordinator import FoyerConfigEntry
from .entity import MenuEntity

PARALLEL_UPDATES = 0

START = {LUNCH: time(12), DINNER: time(19)}
DURATION = timedelta(hours=1)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FoyerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Un calendrier par compte."""
    async_add_entities([MenuCalendar(entry.runtime_data, MENU)])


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
