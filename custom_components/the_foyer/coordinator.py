"""Lecture régulière des listes, et modifications."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, Awaitable
from contextlib import asynccontextmanager
from dataclasses import replace
import logging
from typing import override

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    HomeAssistantError,
    ServiceValidationError,
)
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    FoyerAuthError,
    FoyerClient,
    FoyerData,
    FoyerError,
    FoyerList,
    FoyerNotFoundError,
    FoyerRefusedError,
    Meal,
)
from .const import DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type FoyerConfigEntry = ConfigEntry[FoyerCoordinator]


class FoyerCoordinator(DataUpdateCoordinator[FoyerData]):
    """Garde la dernière version connue des listes."""

    config_entry: FoyerConfigEntry

    def __init__(self, hass: HomeAssistant, entry: FoyerConfigEntry, client: FoyerClient) -> None:
        """Prépare la lecture régulière."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client
        # Une demande à la fois : une lecture partie avant une modification n'en efface
        # pas le résultat en arrivant après elle.
        self._lock = asyncio.Lock()

    @override
    async def _async_update_data(self) -> FoyerData:
        try:
            async with self._lock:
                return await self.client.fetch()
        except FoyerAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="invalid_key"
            ) from err
        except FoyerError as err:
            raise UpdateFailed(translation_domain=DOMAIN, translation_key="cannot_connect") from err

    async def async_change(self, change: Awaitable[FoyerList]) -> None:
        """Envoie une modification et affiche aussitôt la liste renvoyée par le site."""
        async with self._sending():
            updated = await change
            self.async_set_updated_data(
                replace(self.data, lists={**self.data.lists, updated.key: updated})
            )

    async def async_change_menu(self, change: Awaitable[tuple[Meal, ...]]) -> None:
        """Pareil pour le menu des repas."""
        async with self._sending():
            meals = await change
            self.async_set_updated_data(replace(self.data, meals=meals))

    @asynccontextmanager
    async def _sending(self) -> AsyncGenerator[None]:
        """Une demande à la fois, et des erreurs compréhensibles."""
        try:
            async with self._lock:
                yield
        except FoyerAuthError as err:
            self.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="invalid_key"
            ) from err
        except FoyerRefusedError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="refused",
                translation_placeholders={"reason": str(err)},
            ) from err
        except FoyerNotFoundError as err:
            # Quelqu'un l'a supprimé entre deux lectures.
            await self.async_request_refresh()
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="not_found"
            ) from err
        except FoyerError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="cannot_connect"
            ) from err
