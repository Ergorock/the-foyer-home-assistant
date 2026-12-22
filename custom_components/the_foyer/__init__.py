"""The Foyer : listes de courses et de tâches de la famille."""

from __future__ import annotations

from homeassistant.const import CONF_API_KEY, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FoyerClient
from .coordinator import FoyerConfigEntry, FoyerCoordinator

PLATFORMS = [Platform.TODO]


async def async_setup_entry(hass: HomeAssistant, entry: FoyerConfigEntry) -> bool:
    """Démarre l'intégration avec la clé enregistrée."""
    client = FoyerClient(async_get_clientsession(hass), entry.data[CONF_API_KEY])
    coordinator = FoyerCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FoyerConfigEntry) -> bool:
    """Arrête l'intégration."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
