"""Copie des recettes de Mealie."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    MockModule,
    async_fire_time_changed,
    mock_integration,
)

from custom_components.the_foyer.const import CONF_MEALIE, CONF_MEALIE_URL
from custom_components.the_foyer.recipes import DETAILS_INTERVAL, INTERVAL, ingredients_text
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util

from .conftest import API
from .test_config_flow import options


def ingredient(quantity=None, unit=None, food=None, note="", display=None):
    """Un ingrédient tel que l'intégration Mealie le renvoie."""
    return {
        "quantity": quantity,
        "unit": unit and {"name": unit},
        "food": food and {"name": food},
        "note": note,
        "original_text": None,
        "display": display,
    }


def recipe(recipe_id, name, **fields):
    """Une recette de la liste."""
    return {
        "recipe_id": recipe_id,
        "name": name,
        "slug": name.lower(),
        "original_url": None,
    } | fields


@pytest.fixture
def mealie(hass):
    """Une intégration Mealie connectée, avec deux recettes."""
    # Remplace la vraie, qui demande une bibliothèque absente des tests.
    mock_integration(hass, MockModule("mealie", async_unload_entry=AsyncMock(return_value=True)))
    entry = MockConfigEntry(
        domain="mealie", unique_id="u1", data={"host": "http://mealie.local:9000/"}
    )
    entry.add_to_hass(hass)
    entry.mock_state(hass, ConfigEntryState.LOADED)
    client = SimpleNamespace(get_groups_self=AsyncMock(return_value=SimpleNamespace(slug="maison")))
    entry.runtime_data = SimpleNamespace(client=client)

    fake = SimpleNamespace(
        entry=entry,
        client=client,
        recipes=[recipe("a", "Quiche"), recipe("b", "Soupe")],
        ingredients={
            "a": [ingredient(3, None, "œufs"), ingredient(20, "centilitre", "crème")],
            "b": [ingredient(note="1 courge")],
        },
        error=None,
        reads=[],
    )

    async def get_recipes(call):
        assert call.data["config_entry_id"] == entry.entry_id
        if fake.error:
            raise fake.error
        return {"recipes": {"items": fake.recipes}}

    async def get_recipe(call):
        recipe_id = call.data["recipe_id"]
        fake.reads.append(recipe_id)
        if recipe_id not in fake.ingredients:
            raise ServiceValidationError("inconnue")
        if isinstance(fake.ingredients[recipe_id], Exception):
            raise fake.ingredients[recipe_id]
        return {"recipe": {"ingredients": fake.ingredients[recipe_id]}}

    for name, handler in (("get_recipes", get_recipes), ("get_recipe", get_recipe)):
        hass.services.async_register(
            "mealie", name, handler, supports_response=SupportsResponse.ONLY
        )
    return fake


@pytest.fixture
def site(site):
    """Le site accepte les recettes."""
    site.put(f"{API}/recipes", json={"count": 0})
    return site


def sent(site):
    """Envois de recettes au site."""
    return [call[2] for call in site.mock_calls if call[0] == "PUT"]


async def wait(hass, freezer, delay):
    """Laisse passer du temps."""
    freezer.tick(delay)
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done(wait_background_tasks=True)


async def start(hass, entry):
    """Démarre l'intégration et attend la copie."""
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_copy(hass, mealie, site, entry) -> None:
    """Nom, ingrédients et adresse de chaque recette."""
    await start(hass, entry)
    first, last = sent(site)
    assert [set(copy) for copy in first["recipes"]] == [{"external_id", "name", "url"}] * 2
    assert [last] == [
        {
            "source": "u1",
            "recipes": [
                {
                    "external_id": "a",
                    "name": "Quiche",
                    "ingredients": "3 œufs\n20 centilitre crème",
                    "url": "http://mealie.local:9000/g/maison/r/quiche",
                },
                {
                    "external_id": "b",
                    "name": "Soupe",
                    "ingredients": "1 courge",
                    "url": "http://mealie.local:9000/g/maison/r/soupe",
                },
            ],
        }
    ]


async def test_only_new_recipes_are_read_again(hass, freezer, mealie, site, entry) -> None:
    """Le détail d'une recette connue n'est relu que de temps en temps."""
    await start(hass, entry)
    mealie.reads.clear()
    mealie.recipes = [recipe("a", "Quiche"), recipe("c", "Tarte")]
    mealie.ingredients["c"] = []
    await wait(hass, freezer, INTERVAL)
    assert mealie.reads == ["c"]
    assert [r["name"] for r in sent(site)[-1]["recipes"]] == ["Quiche", "Tarte"]

    mealie.ingredients["a"] = [ingredient(4, None, "œufs")]
    await wait(hass, freezer, DETAILS_INTERVAL)
    assert sent(site)[-1]["recipes"][0]["ingredients"] == "4 œufs"


async def test_failure_never_empties_the_site(hass, freezer, mealie, site, entry, caplog) -> None:
    """Mealie injoignable ou arrêté : rien n'est envoyé, et un seul avertissement."""
    await start(hass, entry)
    assert len(sent(site)) == 2
    mealie.error = HomeAssistantError("injoignable")
    await wait(hass, freezer, INTERVAL)
    await wait(hass, freezer, INTERVAL)
    assert caplog.text.count("non copiées") == 1
    mealie.error = RuntimeError("clé refusée")
    await wait(hass, freezer, INTERVAL)
    mealie.entry.mock_state(hass, ConfigEntryState.SETUP_RETRY)
    await wait(hass, freezer, INTERVAL)
    assert len(sent(site)) == 2
    [issue] = ir.async_get(hass).issues.values()
    assert issue.translation_placeholders == {"reason": "Mealie : injoignable"}

    mealie.error = None
    mealie.entry.mock_state(hass, ConfigEntryState.LOADED)
    await wait(hass, freezer, INTERVAL)
    assert len(sent(site)) == 3
    assert not ir.async_get(hass).issues


async def test_odd_recipes_do_not_block_the_others(hass, mealie, site, entry) -> None:
    """Supprimée entre-temps : absente. Illisible : sans ingrédients."""
    del mealie.ingredients["a"]
    mealie.ingredients["b"] = None
    await start(hass, entry)
    [copy] = sent(site)[-1]["recipes"]
    assert (copy["external_id"], copy["ingredients"]) == ("b", None)


async def test_slow_mealie_still_gives_names(hass, freezer, mealie, site, entry) -> None:
    """Ingrédients impossibles à lire : les noms sont copiés, le reste au passage suivant."""
    mealie.recipes = [recipe(str(n), f"Plat {n}") for n in range(6)]
    mealie.ingredients = {str(n): HomeAssistantError("trop lent") for n in range(6)}
    await start(hass, entry)
    assert len(mealie.reads) == 3
    assert [(r["name"], "ingredients" in r) for r in sent(site)[-1]["recipes"]] == [
        (f"Plat {n}", False) for n in range(6)
    ]
    mealie.ingredients = {str(n): [ingredient(note="sel")] for n in range(6)}
    await wait(hass, freezer, INTERVAL)
    assert {r["ingredients"] for r in sent(site)[-1]["recipes"]} == {"sel"}


async def test_button(hass, mealie, site, entry) -> None:
    """Copie tout de suite, ou dit pourquoi c'est impossible."""
    await start(hass, entry)

    async def press():
        await hass.services.async_call(
            "button", "press", {"entity_id": "button.the_foyer_copy_mealie_recipes"}, blocking=True
        )

    mealie.recipes = [recipe("a", "Quiche"), recipe("c", "Tarte")]
    mealie.ingredients["c"] = []
    await press()
    assert [r["name"] for r in sent(site)[-1]["recipes"]] == ["Quiche", "Tarte"]

    site.clear_requests()
    site.put(f"{API}/recipes", status=403)
    with pytest.raises(HomeAssistantError, match="The Foyer : Réponse 403"):
        await press()
    mealie.entry.mock_state(hass, ConfigEntryState.SETUP_RETRY)
    with pytest.raises(HomeAssistantError, match="pas connectée"):
        await press()

    site.clear_requests()
    site.put(f"{API}/recipes", json={"count": 0})
    mealie.entry.mock_state(hass, ConfigEntryState.LOADED)
    mealie.recipes = []
    with pytest.raises(HomeAssistantError) as raised:
        await press()
    assert raised.value.translation_key == "no_recipes"


@pytest.mark.parametrize(
    ("host", "chosen", "expected"),
    [
        ("http://a0d7b954-mealie:9000", None, "https://example.com/quiche"),
        ("http://a0d7b954-mealie:9000", "https://m.fr/", "https://m.fr/g/maison/r/quiche"),
        ("https://m.fr", None, "https://m.fr/g/maison/r/quiche"),
    ],
)
async def test_address(hass, mealie, site, entry, host, chosen, expected) -> None:
    """L'adresse interne de Home Assistant ne sert à rien dans un navigateur."""
    mealie.recipes = [recipe("a", "Quiche", original_url="https://example.com/quiche")]
    hass.config_entries.async_update_entry(mealie.entry, data={"host": host})
    if chosen:
        hass.config_entries.async_update_entry(entry, options={CONF_MEALIE_URL: chosen})
    await start(hass, entry)
    assert sent(site)[0]["recipes"][0]["url"] == expected


async def test_options(hass, mealie, site, entry) -> None:
    """Copie arrêtée : les recettes sont retirées du site."""
    await start(hass, entry)
    result = await options(hass, entry, "settings")
    assert {str(key) for key in result["data_schema"].schema} == {
        "default_list",
        CONF_MEALIE,
        CONF_MEALIE_URL,
    }
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_MEALIE: False}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done(wait_background_tasks=True)
    assert sent(site)[-1] == {"source": "u1", "recipes": []}


async def test_without_mealie(hass, site, entry) -> None:
    """Rien à copier."""
    await start(hass, entry)
    assert sent(site) == []
    assert not hass.states.async_all("button")


def test_ingredients_text() -> None:
    """Un ingrédient par ligne, sans quantité nulle ni ligne vide."""
    text = ingredients_text(
        [
            ingredient(0.5, "litre", "lait", note="tiède"),
            ingredient(0, "pincée", "sel"),
            ingredient(1, note="200 g de\nfarine", display="1 200 g de farine"),
            ingredient(1, display="Pâte brisée"),
            ingredient(),
        ]
    )
    assert text == "0.5 litre lait\nsel\n200 g de farine\nPâte brisée"
    assert ingredients_text([]) is None
    assert len(ingredients_text([ingredient(note="x" * 99)] * 100)) <= 5000
