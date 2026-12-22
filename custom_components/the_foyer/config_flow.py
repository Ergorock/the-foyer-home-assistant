"""Écrans de configuration : clé d'accès, puis options."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any, override

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_REAUTH,
    SOURCE_RECONFIGURE,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_API_KEY, CONF_SOURCE, CONF_TARGET, Platform
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import TASKS, FoyerAuthError, FoyerClient, FoyerError, FoyerRefusedError
from .const import BASE_URL, CONF_DEFAULT_LIST, CONF_MEALIE, CONF_MEALIE_URL, DOMAIN
from .coordinator import FoyerConfigEntry
from .importing import async_import

_LOGGER = logging.getLogger(__name__)

KEY_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="off")
        )
    }
)


class FoyerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Demande la clé, à l'installation comme à son remplacement."""

    VERSION = 1

    @staticmethod
    @callback
    @override
    def async_get_options_flow(config_entry: FoyerConfigEntry) -> FoyerOptionsFlow:
        """Ouvre les options."""
        return FoyerOptionsFlow()

    @override
    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Première installation."""
        return await self._async_ask_key("user", user_input)

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Clé révoquée."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Demande une nouvelle clé."""
        return await self._async_ask_key("reauth_confirm", user_input)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Changement de clé à la demande."""
        return await self._async_ask_key("reconfigure", user_input)

    async def _async_ask_key(
        self, step: str, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {CONF_API_KEY: user_input[CONF_API_KEY].strip()}
            client = FoyerClient(async_get_clientsession(self.hass), data[CONF_API_KEY])
            try:
                user = (await client.fetch()).user
            except FoyerAuthError:
                errors["base"] = "invalid_auth"
            except FoyerError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(str(user.id))
                if self.source in (SOURCE_REAUTH, SOURCE_RECONFIGURE):
                    self._abort_if_unique_id_mismatch()
                    entry = (
                        self._get_reauth_entry()
                        if self.source == SOURCE_REAUTH
                        else self._get_reconfigure_entry()
                    )
                    return self.async_update_reload_and_abort(entry, data=data)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=user.name, data=data)

        return self.async_show_form(
            step_id=step,
            data_schema=KEY_SCHEMA,
            errors=errors,
            description_placeholders={"url": f"{BASE_URL}/profile/cles-d-acces"},
        )


class FoyerOptionsFlow(OptionsFlowWithReload):
    """Réglages, et copie d'un calendrier existant."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choix entre les deux."""
        return self.async_show_menu(step_id="init", menu_options=["settings", "import"])

    async def async_step_import(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Copie les événements d'un calendrier de Home Assistant, sans le modifier."""
        entry: FoyerConfigEntry = self.config_entry
        coordinator = getattr(entry, "runtime_data", None)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        if coordinator.data.agenda is None:
            return self.async_abort(reason="no_agenda")

        errors: dict[str, str] = {}
        reason = ""
        if user_input is not None:
            try:
                imported = await async_import(
                    self.hass, coordinator, user_input[CONF_SOURCE], int(user_input[CONF_TARGET])
                )
            except FoyerRefusedError as err:
                errors["base"] = "refused"
                reason = str(err)
            except FoyerError:
                errors["base"] = "cannot_connect"
            except Exception:
                # L'autre intégration peut échouer de bien des façons.
                _LOGGER.exception("Lecture impossible : %s", user_input[CONF_SOURCE])
                errors["base"] = "cannot_read"
            else:
                await coordinator.async_request_refresh()
                return self.async_abort(
                    reason="imported", description_placeholders={"count": str(imported)}
                )

        ours = [
            registered.entity_id
            for registered in er.async_entries_for_config_entry(
                er.async_get(self.hass), entry.entry_id
            )
        ]
        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE): EntitySelector(
                    EntitySelectorConfig(domain=Platform.CALENDAR, exclude_entities=ours)
                ),
                vol.Required(CONF_TARGET): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            SelectOptionDict(value=str(calendar.id), label=calendar.name)
                            for calendar in coordinator.data.agenda.calendars
                        ],
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )
        return self.async_show_form(
            step_id="import",
            data_schema=self.add_suggested_values_to_schema(schema, user_input or {}),
            errors=errors,
            description_placeholders={"reason": reason},
        )

    async def async_step_settings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Seulement ce qui a un sens ici."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        entry: FoyerConfigEntry = self.config_entry
        coordinator = getattr(entry, "runtime_data", None)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        fields: dict[vol.Marker, Any] = {}
        choices = [
            SelectOptionDict(value=entry_list.key, label=entry_list.name)
            for entry_list in coordinator.data.lists.values()
            if entry_list.kind == TASKS
        ]
        if choices:
            fields[vol.Optional(CONF_DEFAULT_LIST)] = SelectSelector(
                SelectSelectorConfig(options=choices, mode=SelectSelectorMode.DROPDOWN)
            )
        if self.hass.config_entries.async_entries("mealie"):
            fields[vol.Required(CONF_MEALIE, default=True)] = BooleanSelector()
            fields[vol.Optional(CONF_MEALIE_URL)] = TextSelector(
                TextSelectorConfig(type=TextSelectorType.URL)
            )
        if not fields:
            return self.async_abort(reason="no_task_list")

        schema = vol.Schema(fields)
        return self.async_show_form(
            step_id="settings",
            data_schema=self.add_suggested_values_to_schema(schema, entry.options),
        )
