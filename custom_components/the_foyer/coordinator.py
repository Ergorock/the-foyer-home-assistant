"""Lecture régulière des listes, et modifications."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, Awaitable
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import date, timedelta
import logging
from typing import TYPE_CHECKING, override

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    HomeAssistantError,
    ServiceValidationError,
)
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    Event,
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

if TYPE_CHECKING:
    from .recipes import RecipeSync

_LOGGER = logging.getLogger(__name__)

# Période de l'agenda gardée en mémoire ; le reste est demandé au besoin.
EVENTS_BEFORE = timedelta(days=31)
EVENTS_AFTER = timedelta(days=366)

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
        self.recipes: RecipeSync | None = None
        # Une demande à la fois : une lecture partie avant une modification n'en efface
        # pas le résultat en arrivant après elle.
        self._lock = asyncio.Lock()
        self.events_from = date.min
        self.events_to = date.min

    @override
    async def _async_update_data(self) -> FoyerData:
        try:
            async with self._lock:
                data = await self.client.fetch()
                if data.agenda is None:
                    return data
                # Les événements ne sont relus que s'ils ont changé, et chaque jour.
                if (
                    self.data is not None
                    and self.data.agenda is not None
                    and self.data.agenda.revision == data.agenda.revision
                    and self.events_from == dt_util.now().date() - EVENTS_BEFORE
                ):
                    return replace(data, events=self.data.events)
                return await self._read_events(data)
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

    async def async_change_agenda(self, change: Awaitable[None]) -> None:
        """Pareil pour l'agenda, relu juste après."""
        async with self._sending():
            await change
            try:
                data = await self._read_events(self.data)
            except FoyerError:
                # C'est enregistré : la prochaine lecture le montrera.
                return
            self.async_set_updated_data(data)

    async def async_events(self, start: date, end: date) -> tuple[Event, ...]:
        """Événements d'une période, demandés au site s'ils ne sont pas en mémoire."""
        if start >= self.events_from and end <= self.events_to:
            return self.data.events
        try:
            return (await self.client.events(start, end))[1]
        except FoyerError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="cannot_connect"
            ) from err

    async def _read_events(self, data: FoyerData) -> FoyerData:
        today = dt_util.now().date()
        start, end = today - EVENTS_BEFORE, today + EVENTS_AFTER
        agenda, events = await self.client.events(start, end)
        self.events_from, self.events_to = start, end
        return replace(data, agenda=agenda, events=events)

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
