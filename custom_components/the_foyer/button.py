"""Copier les recettes de Mealie sans attendre."""

from __future__ import annotations

from typing import override

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_MEALIE, DOMAIN
from .coordinator import FoyerConfigEntry
from .entity import device_info
from .recipes import MEALIE

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FoyerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Un bouton, si Mealie est installé et que la copie est voulue."""
    if hass.config_entries.async_entries(MEALIE) and entry.options.get(CONF_MEALIE, True):
        async_add_entities([CopyRecipesButton(entry)])


class CopyRecipesButton(ButtonEntity):
    """Copie tout, ou affiche pourquoi c'est impossible."""

    _attr_has_entity_name = True
    _attr_translation_key = "copy_recipes"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, entry: FoyerConfigEntry) -> None:
        """Rattache le bouton au compte."""
        self._entry = entry
        self._attr_unique_id = f"{entry.unique_id}_copy_recipes"
        self._attr_device_info = device_info(entry.runtime_data)

    @override
    async def async_press(self) -> None:
        """Copie les recettes."""
        sync = self._entry.runtime_data.recipes
        if sync is not None and await sync.async_copy() == 0:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="no_recipes")
