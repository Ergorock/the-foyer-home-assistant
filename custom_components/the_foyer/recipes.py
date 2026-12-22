"""Copie sur le site des recettes de Mealie, lues par l'intégration Mealie de Home Assistant."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any
from urllib.parse import urlsplit

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_HOST
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .const import CONF_MEALIE, CONF_MEALIE_URL, DOMAIN
from .coordinator import FoyerConfigEntry

_LOGGER = logging.getLogger(__name__)

MEALIE = "mealie"
INTERVAL = timedelta(minutes=15)
"""Recettes ajoutées, renommées ou supprimées."""
DETAILS_INTERVAL = timedelta(hours=6)
"""Ingrédients : Mealie ne dit pas quand ils changent, il faut les relire un par un."""

# Limites du site.
MAX_RECIPES = 1000
MAX_NAME = 120
MAX_INGREDIENTS = 5000


@callback
def async_sync_recipes(hass: HomeAssistant, entry: FoyerConfigEntry) -> None:
    """Copie les recettes au démarrage, puis régulièrement."""
    sync = RecipeSync(hass, entry)

    @callback
    def start(_: HomeAssistant | datetime) -> None:
        entry.async_create_background_task(hass, sync.async_run(), f"{DOMAIN} recipes")

    entry.async_on_unload(async_at_started(hass, start))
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
        self._running = False
        self._failed = False

    async def async_run(self) -> None:
        """Copie tout. En cas d'échec, le site garde ce qu'il a jusqu'au prochain essai."""
        if self._running:
            return
        self._running = True
        try:
            for mealie in self.hass.config_entries.async_entries(MEALIE):
                # Pas encore prêt : ne rien envoyer, surtout pas une liste vide.
                if mealie.state is ConfigEntryState.LOADED:
                    await self._async_copy(mealie)
            self._failed = False
        except Exception as err:  # noqa: BLE001
            # Site ou Mealie injoignable, clé de Mealie refusée…
            if not self._failed:
                _LOGGER.warning("Recettes de Mealie non copiées : %s", err or type(err).__name__)
            self._failed = True
        finally:
            self._running = False

    async def _async_copy(self, mealie: ConfigEntry) -> None:
        recipes: list[dict[str, Any]] = []
        if self.entry.options.get(CONF_MEALIE, True):
            found = (await self._async_ask(mealie, "get_recipes", result_limit=MAX_RECIPES))[
                "recipes"
            ]["items"]
            base = await self._async_base_url(mealie)
            for recipe in found[:MAX_RECIPES]:
                if not (recipe["name"] or "").strip():
                    continue
                try:
                    ingredients = await self._async_ingredients(mealie, recipe)
                except ServiceValidationError:
                    # Supprimée entre les deux lectures.
                    continue
                recipes.append(
                    {
                        "external_id": recipe["recipe_id"],
                        "name": recipe["name"].strip()[:MAX_NAME],
                        "ingredients": ingredients,
                        "url": f"{base}/r/{recipe['slug']}"
                        if base
                        else _web_url(recipe.get("original_url")),
                    }
                )
        await self.entry.runtime_data.client.import_recipes(
            str(mealie.unique_id or mealie.entry_id), recipes
        )

    async def _async_ask(self, mealie: ConfigEntry, action: str, **data: Any) -> dict[str, Any]:
        response = await self.hass.services.async_call(
            MEALIE,
            action,
            {"config_entry_id": mealie.entry_id, **data},
            blocking=True,
            return_response=True,
        )
        return dict(response or {})

    async def _async_ingredients(self, mealie: ConfigEntry, recipe: dict[str, Any]) -> str | None:
        recipe_id: str = recipe["recipe_id"]
        now = dt_util.utcnow()
        known = self._ingredients.get(recipe_id)
        if known and known[0] == recipe["name"] and now - known[1] < DETAILS_INTERVAL:
            return known[2]
        try:
            details = await self._async_ask(mealie, "get_recipe", recipe_id=recipe_id)
            text = ingredients_text(details["recipe"]["ingredients"])
        except HomeAssistantError:
            raise
        except Exception:
            # Une recette que l'intégration Mealie ne sait pas lire ne bloque pas les autres.
            _LOGGER.debug("Ingrédients illisibles : %s", recipe_id, exc_info=True)
            text = known[2] if known else None
        self._ingredients[recipe_id] = (recipe["name"], now, text)
        return text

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
