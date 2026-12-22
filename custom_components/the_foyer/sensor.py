"""Ce qu'on mange aujourd'hui, midi et soir."""

from __future__ import annotations

from typing import override

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import MAX_LENGTH_STATE_STATE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import DINNER, LUNCH
from .coordinator import FoyerConfigEntry
from .entity import MenuEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FoyerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Un capteur par repas."""
    async_add_entities(MealSensor(entry.runtime_data, slot) for slot in (LUNCH, DINNER))


class MealSensor(MenuEntity, SensorEntity):
    """Plats du jour. La lecture régulière du site le fait aussi changer de jour à minuit."""

    @property
    @override
    def native_value(self) -> str | None:
        """Plats séparés par des virgules ; inconnu si rien n'est prévu."""
        slot = str(self.translation_key)
        dishes = self.coordinator.data.dishes(dt_util.now().date(), slot)
        return ", ".join(dish.name for dish in dishes)[:MAX_LENGTH_STATE_STATE] or None
