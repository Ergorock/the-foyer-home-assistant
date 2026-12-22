"""Copie sur le site des recettes de Mealie, lues par l'intégration Mealie de Home Assistant."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
import logging
from typing import Any
from urllib.parse import urlsplit

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_HOST
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .api import FoyerError
from .const import CONF_MEALIE, CONF_MEALIE_URL, DOMAIN
from .coordinator import FoyerConfigEntry

_LOGGER = logging.getLogger(__name__)

MEALIE = "mealie"
INTERVAL = timedelta(minutes=5)
"""Recettes ajoutées, renommées ou supprimées."""
DETAILS_INTERVAL = timedelta(hours=6)
"""Ingrédients : Mealie ne dit pas quand ils changent, il faut les relire un par un."""

# Limites du site.
MAX_RECIPES = 1000
MAX_NAME = 120
MAX_INGREDIENTS = 5000

MAX_FAILURES = 3
"""Lectures manquées de suite avant de laisser Mealie tranquille jusqu'au prochain passage."""


@callback
def async_sync_recipes(hass: HomeAssistant, entry: FoyerConfigEntry) -> None:
    """Copie les recettes au démarrage, puis régulièrement."""
    sync = entry.runtime_data.recipes = RecipeSync(hass, entry)

    @callback
    def start(_: HomeAssistant | datetime) -> None:
        entry.async_create_background_task(hass, sync.async_run(), f"{DOMAIN} recipes")

    entry.async_on_unload(async_at_started(hass, start))
    entry.async_on_unload(sync.async_forget_problem)
    if entry.options.get(CONF_MEALIE, True):
        stop: CALLBACK_TYPE = async_track_time_interval(
            hass, start, INTERVAL, cancel_on_shutdown=True
        )
        entry.async_on_unload(stop)


class RecipeSync:
    """Envoie les recettes de chaque Mealie connecté."""

    def __init__(self, hass: HomeAssistant, entry: FoyerConfigEntry) -> None:
        """Retient les ingrédients déjà lus."""
        self.hass = hass
        self.entry = entry
        self._ingredients: dict[str, tuple[str, datetime, str | None]] = {}
        self._groups: dict[str, str] = {}
        self._lock = asyncio.Lock()
        self._failures = 0

    async def async_run(self) -> None:
        """Copie régulière. En cas d'échec, le site garde ce qu'il a jusqu'au prochain essai."""
        if self._lock.locked() or not self.hass.config_entries.async_entries(MEALIE):
            return
        try:
            await self.async_copy()
        except HomeAssistantError as err:
            self._failures += 1
            if self._failures == 1:
                _LOGGER.warning("%s", err)
            elif self._failures == 2:
                # Un seul échec peut n'être qu'un redémarrage de Mealie.
                ir.async_create_issue(
                    self.hass,
                    DOMAIN,
                    self._issue_id,
                    is_fixable=False,
                    severity=ir.IssueSeverity.WARNING,
                    translation_key="recipes_failed",
                    translation_placeholders=err.translation_placeholders,
                )

    async def async_copy(self) -> int:
        """Copie tout maintenant, et dit combien de recettes ont été trouvées."""
        async with self._lock:
            entries = self.hass.config_entries.async_entries(MEALIE)
            # Pas encore prêt : ne rien envoyer, surtout pas une liste vide.
            ready = [mealie for mealie in entries if mealie.state is ConfigEntryState.LOADED]
            if not ready:
                raise _failed("l'intégration Mealie n'est pas connectée")
            count = 0
            for mealie in ready:
                count += await self._async_copy(mealie)
            self._failures = 0
            self.async_forget_problem()
            return count

    @callback
    def async_forget_problem(self) -> None:
        """Retire l'avertissement."""
        ir.async_delete_issue(self.hass, DOMAIN, self._issue_id)

    @property
    def _issue_id(self) -> str:
        return f"recipes_failed_{self.entry.entry_id}"

    async def _async_copy(self, mealie: ConfigEntry) -> int:
        found: list[dict[str, Any]] = []
        if self.entry.options.get(CONF_MEALIE, True):
            try:
                answer = await self._async_ask(mealie, "get_recipes", result_limit=MAX_RECIPES)
                found = [
                    recipe
                    for recipe in answer["recipes"]["items"][:MAX_RECIPES]
                    if recipe["recipe_id"] and (recipe["name"] or "").strip()
                ]
            except Exception as err:
                # Injoignable, clé refusée, réponse que l'intégration Mealie ne comprend pas…
                raise _failed(f"Mealie : {_reason(err)}") from err
        base = await self._async_base_url(mealie) if found else None
        # Les noms d'abord : lire les ingrédients un par un peut être long.
        if any(recipe["recipe_id"] not in self._ingredients for recipe in found):
            await self._async_send(mealie, found, base)
        if found:
            found = await self._async_read(mealie, found)
        await self._async_send(mealie, found, base)
        return len(found)

    async def _async_send(
        self, mealie: ConfigEntry, found: list[dict[str, Any]], base: str | None
    ) -> None:
        recipes = []
        for recipe in found:
            data = {
                "external_id": recipe["recipe_id"],
                "name": recipe["name"].strip()[:MAX_NAME],
                "url": f"{base}/r/{recipe['slug']}"
                if base
                else _web_url(recipe.get("original_url")),
            }
            # Pas encore lus : le site garde ceux qu'il a.
            if known := self._ingredients.get(recipe["recipe_id"]):
                data["ingredients"] = known[2]
            recipes.append(data)
        try:
            await self.entry.runtime_data.client.import_recipes(
                str(mealie.unique_id or mealie.entry_id), recipes
            )
        except FoyerError as err:
            raise _failed(f"The Foyer : {_reason(err)}") from err

    async def _async_ask(self, mealie: ConfigEntry, action: str, **data: Any) -> dict[str, Any]:
        response = await self.hass.services.async_call(
            MEALIE,
            action,
            {"config_entry_id": mealie.entry_id, **data},
            blocking=True,
            return_response=True,
        )
        return dict(response or {})

    async def _async_read(
        self, mealie: ConfigEntry, found: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Lit les ingrédients nouveaux ou anciens ; renvoie les recettes qui existent encore."""
        now = dt_util.utcnow()
        left = []
        failures = 0
        for recipe in found:
            recipe_id, name = recipe["recipe_id"], recipe["name"]
            known = self._ingredients.get(recipe_id)
            fresh = known and known[0] == name and now - known[1] < DETAILS_INTERVAL
            if not fresh and failures < MAX_FAILURES:
                try:
                    details = await self._async_ask(mealie, "get_recipe", recipe_id=recipe_id)
                    text = ingredients_text(details["recipe"]["ingredients"])
                    self._ingredients[recipe_id] = (name, now, text)
                    failures = 0
                except ServiceValidationError:
                    # Supprimée entre les deux lectures.
                    continue
                except HomeAssistantError:
                    # Mealie trop lent ou arrêté : à relire au prochain passage.
                    failures += 1
                except Exception:
                    # Une recette que l'intégration Mealie ne sait pas lire ne bloque pas les autres.
                    _LOGGER.debug("Ingrédients illisibles : %s", recipe_id, exc_info=True)
                    self._ingredients[recipe_id] = (name, now, known[2] if known else None)
            left.append(recipe)
        return left

    async def _async_base_url(self, mealie: ConfigEntry) -> str | None:
        """Début de l'adresse d'une recette dans un navigateur, ou None si on ne la connaît pas."""
        chosen = _web_url(self.entry.options.get(CONF_MEALIE_URL))
        address = chosen or _web_url(mealie.data.get(CONF_HOST))
        if address is None:
            return None
        # « http://a0d7b954-mealie:9000 » n'existe que pour Home Assistant.
        if not chosen and "." not in (urlsplit(address).hostname or ""):
            return None
        if mealie.entry_id not in self._groups:
            try:
                group = await mealie.runtime_data.client.get_groups_self()
                self._groups[mealie.entry_id] = group.slug
            except Exception:  # noqa: BLE001
                # Nom du groupe créé à l'installation de Mealie.
                return f"{address.rstrip('/')}/g/home"
        return f"{address.rstrip('/')}/g/{self._groups[mealie.entry_id]}"


def _failed(reason: str) -> HomeAssistantError:
    return HomeAssistantError(
        f"Recettes de Mealie non copiées : {reason}",
        translation_domain=DOMAIN,
        translation_key="recipes_failed",
        translation_placeholders={"reason": reason},
    )


def _reason(err: Exception) -> str:
    return (str(err) or type(err).__name__)[:300]


def _web_url(value: str | None) -> str | None:
    return value if value and value.startswith(("http://", "https://")) else None


def ingredients_text(ingredients: list[dict[str, Any]]) -> str | None:
    """Un ingrédient par ligne, comme on l'écrirait : le site y retrouve quantité et unité."""
    lines = filter(None, (_ingredient(ingredient) for ingredient in ingredients))
    text = ""
    for line in lines:
        if len(text) + len(line) + 1 > MAX_INGREDIENTS:
            break
        text += f"{line}\n"
    return text.rstrip() or None


def _ingredient(data: dict[str, Any]) -> str:
    food = (data.get("food") or {}).get("name")
    if not food:
        # Jamais analysé par Mealie : la ligne d'origine est dans la note.
        text = data.get("note") or data.get("original_text") or data.get("display") or ""
        return " ".join(text.split())
    quantity = data.get("quantity")
    if not quantity:
        return str(food)
    unit = (data.get("unit") or {}).get("name") or ""
    return " ".join(f"{round(quantity, 2):g} {unit} {food}".split())
