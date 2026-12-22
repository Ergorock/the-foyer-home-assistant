"""Écrans de configuration."""

import pytest

from custom_components.the_foyer.const import CONF_DEFAULT_LIST, DOMAIN
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.const import CONF_API_KEY
from homeassistant.data_entry_flow import FlowResultType

from .conftest import API


async def start(hass, key=" foyer_neuve "):
    """Colle une clé dans le premier écran."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    return await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_API_KEY: key})


async def test_connecting(hass, site) -> None:
    """La clé suffit."""
    result = await start(hass)
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert (result["title"], result["data"]) == ("Camille", {CONF_API_KEY: "foyer_neuve"})
    assert result["result"].unique_id == "1"


@pytest.mark.parametrize(("status", "error"), [(401, "invalid_auth"), (500, "cannot_connect")])
async def test_errors_can_be_corrected(hass, aioclient_mock, data, status, error) -> None:
    """Erreur affichée, puis nouvel essai."""
    aioclient_mock.get(f"{API}/lists", status=status, json={})
    result = await start(hass)
    assert result["errors"] == {"base": error}
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{API}/lists", json=data)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "foyer_x"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_the_same_account_is_connected_once(hass, loaded) -> None:
    """Pas de doublon."""
    assert (await start(hass))["reason"] == "already_configured"


@pytest.mark.parametrize("source", ["reauth", "reconfigure"])
async def test_replacing_the_key(hass, loaded, site, data, source) -> None:
    """Même compte seulement."""

    async def begin():
        return await getattr(loaded, f"start_{source}_flow")(hass)

    result = await begin()
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "foyer_deux"}
    )
    await hass.async_block_till_done()
    assert result["reason"] == f"{source}_successful"
    assert loaded.data[CONF_API_KEY] == "foyer_deux"

    data["user"] = {"id": 9, "name": "Alex"}
    site.clear_requests()
    site.get(f"{API}/lists", json=data)
    result = await begin()
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "foyer_autre"}
    )
    assert result["reason"] == "unique_id_mismatch"
    assert loaded.data[CONF_API_KEY] == "foyer_deux"


async def test_a_revoked_key_at_startup(hass, aioclient_mock, entry) -> None:
    """Une nouvelle clé est demandée."""
    aioclient_mock.get(f"{API}/lists", status=401, json={})
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert len(hass.config_entries.flow.async_progress()) == 1


async def options(hass, entry, step):
    """Ouvre les options, et choisit dans le menu."""
    menu = await hass.config_entries.options.async_init(entry.entry_id)
    assert menu["menu_options"] == ["settings", "import"]
    return await hass.config_entries.options.async_configure(
        menu["flow_id"], {"next_step_id": step}
    )


async def test_options(hass, loaded) -> None:
    """Choix de la liste pour les ajouts à une personne."""
    result = await options(hass, loaded, "settings")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_DEFAULT_LIST: "tasks_1"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {CONF_DEFAULT_LIST: "tasks_1"}


async def test_options_without_a_task_list(hass, site, data, entry) -> None:
    """Rien à choisir."""
    data["lists"] = data["lists"][:1]
    site.clear_requests()
    site.get(f"{API}/lists", json=data)
    assert await hass.config_entries.async_setup(entry.entry_id)
    result = await options(hass, entry, "settings")
    assert result["reason"] == "no_task_list"
