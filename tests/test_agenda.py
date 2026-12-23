"""Calendriers de l'agenda, et copie d'un calendrier existant."""

from datetime import datetime, timedelta
from urllib.parse import parse_qs

import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMockResponse

from custom_components.the_foyer.const import UPDATE_INTERVAL
from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.components.calendar.const import DATA_COMPONENT
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .conftest import API
from .test_config_flow import options

CAMILLE = "calendar.the_foyer_camille"
LOU = "calendar.the_foyer_lou"


def event(event_id, day, calendars, title, hours=("18:00", "19:00"), rrule=None, **fields):
    """Une date telle que le site la renvoie."""
    start, end = (f"{day}T{hour}:00+01:00" for hour in hours) if hours else (day, day)
    return {
        "id": event_id,
        "date": day,
        "calendar_ids": calendars,
        "title": title,
        "start": start,
        "end": end,
        "location": None,
        "description": None,
        "rrule": rrule,
        **fields,
    }


@pytest.fixture
def data(data):
    """Ajoute un agenda au site."""
    data["agenda"] = {
        "revision": "1-1",
        "calendars": [
            {"id": 7, "name": "Camille", "color": "#1d4ed8", "person_id": 1},
            {"id": 8, "name": "Lou", "color": "#be185d", "person_id": None},
        ],
    }
    return data


@pytest.fixture
def events():
    """Événements du site, modifiables par le test."""
    return [
        event(1, "2026-12-23", [7], "Réunion"),
        event(2, "2026-12-24", [7, 8], "Judo", rrule="FREQ=WEEKLY;BYDAY=TH", location="Dojo"),
        event(3, "2026-12-26", [8], "Vacances", None, end="2026-12-28"),
        event(2, "2026-12-31", [7, 8], "Judo", rrule="FREQ=WEEKLY;BYDAY=TH", location="Dojo"),
    ]


@pytest.fixture
def site(aioclient_mock, data, events):
    """Le site répond avec le contenu du moment, même modifié en cours de test."""

    async def lists(method, url, _):
        return AiohttpClientMockResponse(method, url, json=data)

    async def period(method, url, _):
        return AiohttpClientMockResponse(
            method, url, json={"agenda": data["agenda"], "events": events}
        )

    aioclient_mock.get(f"{API}/lists", side_effect=lists)
    aioclient_mock.get(f"{API}/events", side_effect=period)
    return aioclient_mock


@pytest.fixture(autouse=True)
async def _paris(hass, freezer):
    """Mercredi 23 décembre, 14 h à Paris."""
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-12-23 13:00:00+00:00")


def reads(site):
    """Lectures d'événements demandées au site."""
    return [str(url) for method, url, *_ in site.mock_calls if "/events" in str(url)]


async def refresh(hass, freezer, after=UPDATE_INTERVAL):
    """Prochaine lecture."""
    freezer.tick(after)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def listed(hass, entity_id, start="2026-12-20", end="2027-01-05"):
    """Événements vus par une carte."""
    found = (
        await hass.data[DATA_COMPONENT]
        .get_entity(entity_id)
        .async_get_events(
            hass, *(dt_util.start_of_local_day(datetime.fromisoformat(day)) for day in (start, end))
        )
    )
    return [(one.summary, str(one.start)) for one in found]


async def test_one_calendar_per_person(hass, loaded) -> None:
    """Chacun son calendrier, avec sa couleur et son prochain événement."""
    state = hass.states.get(CAMILLE)
    assert state.state == "off"
    assert state.attributes["message"] == "Réunion"
    assert hass.states.get(LOU).attributes["location"] == "Dojo"
    registry = er.async_get(hass)
    assert registry.async_get(LOU).options["calendar"]["color"] == "#be185d"
    assert await listed(hass, LOU) == [
        ("Judo", "2026-12-24 18:00:00+01:00"),
        ("Vacances", "2026-12-26"),
        ("Judo", "2026-12-31 18:00:00+01:00"),
    ]
    assert await listed(hass, LOU, "2026-12-28", "2026-12-31") == []


async def test_calendar_is_on_during_an_event(hass, freezer, loaded) -> None:
    """Pour les automatisations."""
    freezer.move_to("2026-12-23 17:00:00+00:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(CAMILLE).state == "on"


async def test_events_are_read_only_when_needed(hass, freezer, data, site, loaded) -> None:
    """À la révision suivante, ou le lendemain."""
    assert reads(site) == [f"{API}/events?from=2026-11-22&to=2027-12-24"]
    await refresh(hass, freezer)
    assert len(reads(site)) == 1
    data["agenda"]["revision"] = "1-2"
    await refresh(hass, freezer)
    assert len(reads(site)) == 2
    await refresh(hass, freezer, timedelta(days=1))
    assert reads(site)[-1] == f"{API}/events?from=2026-11-23&to=2027-12-25"


async def test_far_periods_are_asked_to_the_site(hass, site, loaded) -> None:
    """Un calendrier feuilleté loin."""
    await listed(hass, CAMILLE, "2028-01-01", "2028-02-01")
    assert reads(site)[1:] == [f"{API}/events?from=2027-12-31&to=2028-02-03"]
    site.clear_requests()
    site.get(f"{API}/events", status=500)
    with pytest.raises(HomeAssistantError):
        await listed(hass, CAMILLE, "2028-01-01", "2028-02-01")


async def test_calendars_come_and_go(hass, freezer, data, loaded) -> None:
    """Le site est la référence, mais une panne ne supprime rien."""
    agenda = data["agenda"]
    agenda["calendars"] = [
        agenda["calendars"][0] | {"name": "Camille B"},
        {"id": 9, "name": "Vacances", "color": "#0f766e", "person_id": None},
    ]
    await refresh(hass, freezer)
    assert hass.states.get(LOU) is None
    assert hass.states.get("calendar.the_foyer_vacances")
    assert hass.states.get(CAMILLE).name == "The Foyer Camille B"
    assert hass.states.get("calendar.the_foyer_meals")
    data.pop("agenda")
    await refresh(hass, freezer)
    assert hass.states.get(CAMILLE).state == "unavailable"
    assert er.async_get(hass).async_get(CAMILLE)


async def test_site_without_agenda(hass, data, aioclient_mock, entry) -> None:
    """Site pas encore à jour."""
    data.pop("agenda")
    aioclient_mock.get(f"{API}/lists", json=data)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(CAMILLE) is None
    assert (await options(hass, entry, "import"))["reason"] == "no_agenda"


async def test_event_is_added(hass, data, events, site, loaded) -> None:
    """Visible aussitôt."""
    site.post(f"{API}/events", json={"agenda": data["agenda"]})
    events.append(event(5, "2026-12-29", [8], "Piscine"))
    await hass.services.async_call(
        "calendar",
        "create_event",
        {
            "entity_id": LOU,
            "summary": "Piscine",
            "start_date_time": "2026-12-29 18:00:00",
            "end_date_time": "2026-12-29 19:00:00",
        },
        blocking=True,
    )
    sent = next(body for method, _, body, _ in site.mock_calls if method == "POST")
    assert sent["start"] == "2026-12-29T18:00:00+01:00"
    assert sent["calendar_ids"] == [8]
    assert sent["rrule"] is None
    assert ("Piscine", "2026-12-29 18:00:00+01:00") in await listed(hass, LOU)


@pytest.mark.parametrize(
    ("which", "expected"),
    [
        ({}, {"scope": "all", "rrule": "FREQ=WEEKLY"}),
        (
            {"recurrence_id": "2026-12-31", "recurrence_range": ""},
            {"scope": "one", "date": "2026-12-31"},
        ),
        (
            {"recurrence_id": "2026-12-31", "recurrence_range": "THISANDFUTURE"},
            {"scope": "following", "date": "2026-12-31", "rrule": "FREQ=WEEKLY"},
        ),
    ],
)
async def test_event_is_changed(hass, data, site, loaded, hass_ws_client, which, expected) -> None:
    """Une date, les suivantes ou toutes ; ce que l'écran n'envoie pas n'est pas effacé."""
    site.patch(f"{API}/events/2", json={"agenda": data["agenda"]})
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "calendar/event/update",
            "entity_id": LOU,
            "uid": "2",
            **which,
            "event": {
                "summary": "Karaté",
                "description": "",
                "dtstart": "2026-12-31T17:00:00+01:00",
                "dtend": "2026-12-31T18:00:00+01:00",
                "rrule": "FREQ=WEEKLY",
            },
        }
    )
    assert (await client.receive_json())["success"]
    sent = next(body for method, _, body, _ in site.mock_calls if method == "PATCH")
    assert sent == {
        "title": "Karaté",
        "description": None,
        "start": "2026-12-31T17:00:00+01:00",
        "end": "2026-12-31T18:00:00+01:00",
        **expected,
    }


async def test_event_is_deleted_from_one_calendar(hass, data, site, loaded, hass_ws_client) -> None:
    """Il reste dans les autres."""
    site.delete(f"{API}/events/2", json={"agenda": data["agenda"]})
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "calendar/event/delete",
            "entity_id": LOU,
            "uid": "2",
            "recurrence_id": "2026-12-31",
        }
    )
    assert (await client.receive_json())["success"]
    url = next(url for method, url, *_ in site.mock_calls if method == "DELETE")
    assert parse_qs(url.query_string) == {
        "scope": ["one"],
        "date": ["2026-12-31"],
        "calendar_id": ["8"],
    }


async def test_saved_even_if_the_site_stops_answering(hass, data, site, loaded) -> None:
    """Une erreur ferait recommencer, donc ajouter deux fois."""
    site.clear_requests()
    site.post(f"{API}/events", json={"agenda": data["agenda"]})
    site.get(f"{API}/events", status=500)
    await (
        hass.data[DATA_COMPONENT]
        .get_entity(LOU)
        .async_create_event(summary="Piscine", dtstart=dt_util.now(), dtend=dt_util.now())
    )


class OldCalendar(CalendarEntity):
    """Le calendrier d'une autre intégration."""

    entity_id = "calendar.lou"
    event = None

    def __init__(self, found):
        """Retient ses événements, ou l'erreur à lever."""
        self.found = found

    async def async_get_events(self, hass, start_date, end_date):
        """Tous ses événements."""
        if isinstance(self.found, Exception):
            raise self.found
        return self.found


def old(day, summary, hour=18, **fields):
    """Un événement de ce calendrier, d'une heure."""
    start = dt_util.start_of_local_day(datetime.fromisoformat(day)).replace(hour=hour)
    return CalendarEvent(start=start, end=start + timedelta(hours=1), summary=summary, **fields)


async def copy(hass, entry, found):
    """Copie ce calendrier dans celui de Lou."""
    await hass.data[DATA_COMPONENT].async_add_entities([OldCalendar(found)])
    form = await options(hass, entry, "import")
    assert form["type"] == "form"
    return await hass.config_entries.options.async_configure(
        form["flow_id"], {"source": "calendar.lou", "target": "8"}
    )


async def test_calendar_is_copied(hass, site, loaded) -> None:
    """Une série ne fait qu'un événement, même quand l'heure change ; une date à part, un autre."""
    site.post(f"{API}/events/import", json={"imported": 3})
    weekly = {"uid": "a", "rrule": "FREQ=WEEKLY"}
    result = await copy(
        hass,
        loaded,
        [
            old("2027-03-23", "Judo", **weekly),
            old("2027-03-30", "Judo", **weekly),
            old("2027-04-06", "Judo", 17, **weekly),
            old("2026-12-30", "Dentiste", uid="b", location="Lyon"),
        ],
    )
    assert result["reason"] == "imported"
    assert result["description_placeholders"] == {"count": "3"}
    sent = next(body for method, _, body, _ in site.mock_calls if method == "POST")
    assert (sent["source"], sent["calendar_id"], sent["until"]) == ("calendar.lou", 8, "2028-12-21")
    assert [(one["title"], one["start"], one.get("dates")) for one in sent["events"]] == [
        ("Judo", "2027-03-23T18:00:00+01:00", ["2027-03-23", "2027-03-30"]),
        ("Judo", "2027-04-06T17:00:00+02:00", ["2027-04-06"]),
        ("Dentiste", "2026-12-30T18:00:00+01:00", None),
    ]
    assert len({one["external_id"] for one in sent["events"]}) == 3


async def test_copy_errors_are_explained(hass, site, loaded) -> None:
    """L'écran reste ouvert, pour recommencer."""
    result = await copy(hass, loaded, ValueError("panne"))
    assert result["errors"] == {"base": "cannot_read"}
    entity = hass.data[DATA_COMPONENT].get_entity("calendar.lou")
    entity.found = [old("2026-12-30", "Dentiste")]
    site.post(f"{API}/events/import", status=422, json={"message": "Agenda plein."})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"source": "calendar.lou", "target": "8"}
    )
    assert result["errors"] == {"base": "refused"}
    assert result["description_placeholders"]["reason"] == "Agenda plein."


async def test_card(hass, hass_ws_client, hass_admin_user, data, site, loaded) -> None:
    """La carte lit chaque événement une fois, puis l'ajoute, le modifie et le supprime."""
    client = await hass_ws_client(hass)

    async def call(command, **fields):
        await client.send_json_auto_id({"type": f"the_foyer/{command}", **fields})
        response = await client.receive_json()
        await hass.async_block_till_done()
        return response

    cards = await hass_ws_client(hass)
    await cards.send_json_auto_id({"type": "the_foyer/subscribe"})
    assert (await cards.receive_json())["success"]
    lou = (await cards.receive_json())["event"]["entities"][LOU]
    assert (lou["kind"], lou["name"], lou["color"], lou["revision"]) == (
        "agenda",
        "Lou",
        "#be185d",
        "1-1",
    )

    found = (await call("events", start="2026-12-24", end="2026-12-27"))["result"]["events"]
    assert [(one["title"], one["start"], one["entities"]) for one in found] == [
        ("Judo", "2026-12-24T18:00", [CAMILLE, LOU]),
        ("Vacances", "2026-12-26", [LOU]),
    ]
    assert found[0]["repeats"] and found[1]["all_day"]
    # Le dernier jour d'une journée entière n'est pas compté.
    assert (await call("events", start="2026-12-28", end="2026-12-29"))["result"]["events"] == []

    site.post(f"{API}/events", json={})
    site.patch(f"{API}/events/2", json={})
    site.delete(f"{API}/events/2", json={})

    def sent(method):
        return [call for call in site.mock_calls if call[0].upper() == method][-1]

    dinner = {"title": " Dîner ", "start": "2026-12-25T19:30", "end": "2026-12-25T22:00"}
    both = [CAMILLE, LOU]
    assert (await call("save_event", entity_ids=both, rrule="FREQ=YEARLY", **dinner))["success"]
    assert sent("POST")[2] == {
        "title": "Dîner",
        "start": "2026-12-25T19:30:00+01:00",
        "end": "2026-12-25T22:00:00+01:00",
        "calendar_ids": [7, 8],
        "rrule": "FREQ=YEARLY",
    }

    one = {"event_id": 2, "date": "2026-12-24", "scope": "one", "entity_ids": [LOU]}
    day = {"title": "Judo", "start": "2026-12-24", "end": "2026-12-25", "location": ""}
    assert (await call("save_event", **one, **day))["success"]
    assert sent("PATCH")[2] == {
        **day,
        "location": None,
        "calendar_ids": [8],
        "scope": "one",
        "date": "2026-12-24",
    }
    # Même pour toutes les dates : le site décale la série à partir de celle-ci.
    assert (await call("save_event", **{**one, "scope": "all"}, **day))["success"]
    assert (sent("PATCH")[2]["scope"], sent("PATCH")[2]["date"]) == ("all", "2026-12-24")
    assert (await call("delete_event", **{**one, "scope": "following"}))["success"]
    assert parse_qs(sent("DELETE")[1].query_string) == {
        "scope": ["following"],
        "date": ["2026-12-24"],
    }

    calls = len(site.mock_calls)
    assert not (await call("save_event", entity_ids=[], **dinner))["success"]
    assert not (await call("save_event", entity_ids=both, **{**dinner, "title": " "}))["success"]
    assert not (await call("delete_event", **{**one, "event_id": 99}))["success"]
    assert len(site.mock_calls) == calls

    # Qui ne voit que Lou ne sait rien de Camille, et ne l'en retire pas.
    hass_admin_user.groups = []
    hass_admin_user.mock_policy({"entities": {"entity_ids": {LOU: True}}})
    found = (await call("events", start="2026-12-23", end="2026-12-25"))["result"]["events"]
    assert [(one["title"], one["entities"]) for one in found] == [("Judo", [LOU])]
    assert (await call("save_event", **one, **day))["success"]
    assert sent("PATCH")[2]["calendar_ids"] == [8, 7]
    assert (await call("delete_event", **one))["success"]
    assert sent("PATCH")[2] == {"calendar_ids": [7], "scope": "one", "date": "2026-12-24"}
    assert (await call("save_event", entity_ids=both, **dinner))["error"]["code"] == "unauthorized"

    hass_admin_user.mock_policy({"entities": {"entity_ids": {LOU: {"read": True}}}})
    assert (await call("delete_event", **one))["error"]["code"] == "unauthorized"
