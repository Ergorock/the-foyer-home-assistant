"""The Foyer : listes de courses, tâches et menu de la famille."""

from __future__ import annotations

from homeassistant.const import CONF_API_KEY, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import FoyerClient
from .cards import async_setup_cards, async_track
from .const import DOMAIN
from .coordinator import FoyerConfigEntry, FoyerCoordinator
from .recipes import async_sync_recipes

PLATFORMS = [Platform.BUTTON, Platform.CALENDAR, Platform.SENSOR, Platform.TODO]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Met les cartes à disposition des tableaux de bord."""
    await async_setup_cards(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: FoyerConfigEntry) -> bool:
    """Démarre l'intégration avec la clé enregistrée."""
    client = FoyerClient(async_get_clientsession(hass), entry.data[CONF_API_KEY])
    coordinator = FoyerCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_track(hass, entry)
    async_sync_recipes(hass, entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FoyerConfigEntry) -> bool:
    """Arrête l'intégration."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
