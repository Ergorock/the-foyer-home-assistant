"""Base commune du menu, et compte auquel tout se rattache."""

from __future__ import annotations

from typing import override

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BASE_URL, DOMAIN
from .coordinator import FoyerCoordinator


def device_info(coordinator: FoyerCoordinator) -> DeviceInfo:
    """Le compte The Foyer."""
    return DeviceInfo(
        identifiers={(DOMAIN, str(coordinator.config_entry.unique_id))},
        name="The Foyer",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=f"{BASE_URL}/hub",
    )


class MenuEntity(CoordinatorEntity[FoyerCoordinator]):
    """Entité tirée du menu des repas."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: FoyerCoordinator, key: str) -> None:
        """Rattache l'entité au compte."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.config_entry.unique_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = device_info(coordinator)

    @property
    @override
    def available(self) -> bool:
        """Indisponible tant que le site n'envoie pas de menu."""
        return super().available and self.coordinator.data.meals is not None
