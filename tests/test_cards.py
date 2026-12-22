"""Données et ajouts des cartes des tableaux de bord."""

from .conftest import API, TASKS, item

LIST = "todo.the_foyer_semaine"
HOUSE = "todo.the_foyer_maison"
SAM = "todo.the_foyer_tasks_sam"


async def subscribe(client):
    """Ouvre une carte et renvoie ce qu'elle reçoit."""
    await client.send_json_auto_id({"type": "the_foyer/subscribe"})
    assert (await client.receive_json())["success"]
    return (await client.receive_json())["event"]["entities"]


async def test_content(hass, data, loaded, hass_ws_client) -> None:
    """Rayons, photos et personnes accompagnent les éléments."""
    entities = await subscribe(await hass_ws_client(hass))

    assert set(entities) == {LIST, HOUSE, SAM, "todo.the_foyer_tasks_camille"}
    assert entities[LIST]["kind"] == "shopping"
    assert entities[LIST]["items"][0]["quantity"] == "1,5 L"
    assert entities[HOUSE]["url"] == "https://the-foyer.eu/taches/1"
    assert entities[HOUSE]["default"] is False
    assert entities[SAM]["id"] == 2
    [mow] = entities[SAM]["items"]
    assert (mow["name"], mow["list"], mow["due"]) == ("Tondre", "Maison", "2026-12-24")
    assert mow["assignee"]["name"] == "Sam"


async def test_change_is_pushed(hass, site, loaded, hass_ws_client) -> None:
    """Une carte ouverte suit les modifications."""
    client = await hass_ws_client(hass)
    await subscribe(client)

    added = item(3, "Vaisselle", due_on="2026-12-25", assignee="Sam", assignee_id=2)
    site.post(f"{API}/tasks/1/items", json={**TASKS, "items": [*TASKS["items"], added]})
    await client.send_json_auto_id(
        {
            "type": "the_foyer/add_task",
            "entity_id": HOUSE,
            "name": " Vaisselle ",
            "due": "2026-12-25",
            "assignee_id": 2,
        }
    )
    messages = [await client.receive_json(), await client.receive_json()]
    [event] = [message for message in messages if message["type"] == "event"]
    names = [task["name"] for task in event["event"]["entities"][SAM]["items"]]
    assert names == ["Tondre", "Vaisselle"]

    body = site.mock_calls[-1][2]
    assert (body["name"], body["due_on"], body["assignee_id"]) == ("Vaisselle", "2026-12-25", 2)


async def test_only_task_lists_accept_tasks(hass, site, loaded, hass_ws_client) -> None:
    """Ni une liste de courses, ni la liste d'une personne, ni une inconnue."""
    client = await hass_ws_client(hass)
    calls = len(site.mock_calls)
    for entity_id in (LIST, SAM, "todo.inconnue"):
        await client.send_json_auto_id(
            {"type": "the_foyer/add_task", "entity_id": entity_id, "name": "X"}
        )
        assert not (await client.receive_json())["success"]
    assert len(site.mock_calls) == calls


async def test_read_only_user(
    hass, site, loaded, hass_ws_client, hass_read_only_access_token
) -> None:
    """Quelqu'un en lecture seule voit les listes sans rien ajouter."""
    client = await hass_ws_client(hass, hass_read_only_access_token)
    assert LIST in await subscribe(client)

    calls = len(site.mock_calls)
    await client.send_json_auto_id(
        {"type": "the_foyer/add_task", "entity_id": HOUSE, "name": "Vaisselle"}
    )
    assert (await client.receive_json())["error"]["code"] == "unauthorized"
    assert len(site.mock_calls) == calls


async def test_unload_empties_the_cards(hass, loaded, hass_ws_client) -> None:
    """Compte retiré : ses listes disparaissent des cartes ouvertes."""
    client = await hass_ws_client(hass)
    await subscribe(client)
    assert await hass.config_entries.async_unload(loaded.entry_id)
    await hass.async_block_till_done()
    assert (await client.receive_json())["event"]["entities"] == {}


async def test_file_is_served(hass, loaded, hass_client) -> None:
    """Le navigateur reçoit le fichier des cartes."""
    response = await (await hass_client()).get("/the_foyer/cards.js")
    assert response.status == 200
    assert "the-foyer-list-card" in await response.text()
