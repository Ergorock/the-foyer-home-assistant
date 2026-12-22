"""Un faux site The Foyer, tenu en mémoire."""

from copy import deepcopy

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.the_foyer.const import BASE_URL, DOMAIN
from homeassistant.const import CONF_API_KEY

API = f"{BASE_URL}/api/v1"
KEY = "foyer_test"


def item(item_id, name, **fields):
    """Un élément tel que le site le renvoie."""
    return {
        "id": item_id,
        "name": name,
        "description": None,
        "completed": False,
        "completed_at": None,
        **fields,
    }


CAMILLE = {"id": 1, "name": "Camille"}
SAM = {"id": 2, "name": "Sam"}
SHOPPING = {
    "kind": "shopping",
    "id": 1,
    "name": "Semaine",
    "icon": "🛒",
    "items": [item(1, "Lait", quantity="1,5 L", description="Entier")],
}
TASKS = {
    "kind": "tasks",
    "id": 1,
    "name": "Maison",
    "icon": "✅",
    "people": [CAMILLE, SAM],
    "items": [
        item(1, "Ranger", due_on=None, assignee=None, assignee_id=None),
        item(2, "Tondre", due_on="2026-12-24", assignee="Sam", assignee_id=2),
    ],
}
LISTS = {"user": CAMILLE, "members": [CAMILLE, SAM], "lists": [SHOPPING, TASKS]}


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    """Autorise les intégrations de custom_components."""


@pytest.fixture
def data():
    """Contenu du site, modifiable par le test."""
    return deepcopy(LISTS)


@pytest.fixture
def site(aioclient_mock, data):
    """Le site répond avec ce contenu."""
    aioclient_mock.get(f"{API}/lists", json=data)
    return aioclient_mock


@pytest.fixture
def entry(hass):
    """Compte déjà connecté."""
    entry = MockConfigEntry(domain=DOMAIN, title="Camille", unique_id="1", data={CONF_API_KEY: KEY})
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
async def loaded(hass, site, entry):
    """Intégration démarrée."""
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
