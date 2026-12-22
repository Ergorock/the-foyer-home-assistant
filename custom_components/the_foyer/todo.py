"""Listes à cocher : une par liste de The Foyer, et une par personne."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Any, override

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import SHOPPING, TASKS, FoyerList, Item, Person
from .const import BASE_URL, CONF_DEFAULT_LIST, DOMAIN
from .coordinator import FoyerConfigEntry, FoyerCoordinator

PARALLEL_UPDATES = 0

# Première ligne de la description : une précision qui n'a pas de champ dans Home Assistant.
# Elle est retirée avant l'envoi, pour ne pas s'enregistrer dans la description.
QUANTITY = "Quantité : "
ASSIGNEE = "Pour : "
LIST = "Liste : "


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FoyerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Suit les listes et les personnes : nouvelles, disparues."""
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def sync() -> None:
        nonlocal known
        entities: dict[str, FoyerEntity] = {}
        for entry_list in coordinator.data.lists.values():
            entity = ListEntity(coordinator, entry_list)
            entities[entity.unique_id] = entity
        for member in coordinator.data.members:
            entity = PersonEntity(coordinator, member)
            entities[entity.unique_id] = entity

        registry = er.async_get(hass)
        for registered in er.async_entries_for_config_entry(registry, entry.entry_id):
            if registered.domain == Platform.TODO and registered.unique_id not in entities:
                registry.async_remove(registered.entity_id)

        async_add_entities(entity for key, entity in entities.items() if key not in known)
        known = set(entities)

    entry.async_on_unload(coordinator.async_add_listener(sync))
    sync()


class FoyerEntity(CoordinatorEntity[FoyerCoordinator], TodoListEntity):
    """Base commune."""

    _attr_has_entity_name = True
    _attr_unique_id: str

    def __init__(self, coordinator: FoyerCoordinator, key: str) -> None:
        """Rattache la liste au compte."""
        super().__init__(coordinator)
        account = coordinator.config_entry.unique_id
        self._attr_unique_id = f"{account}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(account))},
            name="The Foyer",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=f"{BASE_URL}/hub",
        )

    def _entries(self) -> list[tuple[FoyerList, Item]]:
        """Éléments à afficher, chacun avec la liste où il est rangé."""
        raise NotImplementedError

    def _header(self, entry_list: FoyerList, item: Item) -> str | None:
        """Précision à afficher en tête de la description."""
        raise NotImplementedError

    @property
    @override
    def todo_items(self) -> list[TodoItem]:
        """Éléments affichés, les tâches par date."""
        entries = sorted(self._entries(), key=lambda entry: entry[1].due_on or date.max)
        return [
            TodoItem(
                uid=str(item.id),
                summary=item.name,
                description="\n".join(
                    filter(None, (self._header(entry_list, item), item.description))
                )
                or None,
                due=item.due_on,
                status=TodoItemStatus.COMPLETED if item.completed else TodoItemStatus.NEEDS_ACTION,
                completed=item.completed_at,
            )
            for entry_list, item in entries
        ]

    def _find(self, uid: str | None) -> tuple[FoyerList, Item]:
        for entry_list, item in self._entries():
            if str(item.id) == uid:
                return entry_list, item
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")

    @override
    async def async_update_todo_item(self, item: TodoItem) -> None:
        """N'envoie que ce qui a changé : le reste a pu être modifié sur le site."""
        entry_list, current = self._find(item.uid)
        wanted: dict[str, Any] = {
            "name": item.summary,
            "description": self._description(entry_list, current, item.description),
            "completed": item.status == TodoItemStatus.COMPLETED,
        }
        known: dict[str, Any] = {
            "name": current.name,
            "description": current.description,
            "completed": current.completed,
        }
        if entry_list.kind == TASKS:
            wanted["due_on"] = item.due.isoformat() if item.due else None
            known["due_on"] = current.due_on.isoformat() if current.due_on else None

        if fields := {key: wanted[key] for key in wanted if wanted[key] != known[key]}:
            await self.coordinator.async_change(
                self.coordinator.client.update(entry_list, current.id, fields)
            )

    def _description(
        self, entry_list: FoyerList, item: Item, description: str | None
    ) -> str | None:
        """Description saisie, sans la précision ajoutée en tête."""
        if not description:
            return None
        header = self._header(entry_list, item)
        first, _, rest = description.partition("\n")
        if header and first.startswith(header.partition(" : ")[0] + " : "):
            description = rest
        return description.strip() or None

    @override
    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Supprime des éléments, liste par liste."""
        by_list: dict[str, list[int]] = defaultdict(list)
        for uid in uids:
            entry_list, item = self._find(uid)
            by_list[entry_list.key].append(item.id)
        for key, ids in by_list.items():
            await self.coordinator.async_change(
                self.coordinator.client.delete(self.coordinator.data.lists[key], ids)
            )

    async def _async_add(
        self, target: FoyerList, item: TodoItem, assignee_id: int | None = None
    ) -> None:
        fields: dict[str, Any] = {
            "name": item.summary,
            "description": item.description,
        }
        if item.due:
            fields["due_on"] = item.due.isoformat()
        if assignee_id is not None:
            fields["assignee_id"] = assignee_id
        await self.coordinator.async_change(self.coordinator.client.add(target, fields))


class ListEntity(FoyerEntity):
    """Une liste de courses ou de tâches."""

    def __init__(self, coordinator: FoyerCoordinator, entry_list: FoyerList) -> None:
        """Retient la liste."""
        super().__init__(coordinator, entry_list.key)
        self._key = entry_list.key
        self._kind = entry_list.kind
        self._attr_translation_key = entry_list.kind
        self._attr_supported_features = (
            TodoListEntityFeature.CREATE_TODO_ITEM
            | TodoListEntityFeature.UPDATE_TODO_ITEM
            | TodoListEntityFeature.DELETE_TODO_ITEM
            | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
        )
        if entry_list.kind == TASKS:
            self._attr_supported_features |= TodoListEntityFeature.SET_DUE_DATE_ON_ITEM
        self._attr_name = entry_list.name

    @property
    def _list(self) -> FoyerList | None:
        return self.coordinator.data.lists.get(self._key)

    @property
    @override
    def available(self) -> bool:
        """Indisponible si la liste n'est plus partagée."""
        return super().available and self._list is not None

    @callback
    @override
    def _handle_coordinator_update(self) -> None:
        """Suit aussi le nom de la liste."""
        if self._list is not None:
            self._attr_name = self._list.name
        super()._handle_coordinator_update()

    @override
    def _entries(self) -> list[tuple[FoyerList, Item]]:
        entry_list = self._list
        return [(entry_list, item) for item in entry_list.items] if entry_list else []

    @override
    def _header(self, entry_list: FoyerList, item: Item) -> str | None:
        if self._kind == SHOPPING:
            return f"{QUANTITY}{item.quantity}" if item.quantity else None
        return f"{ASSIGNEE}{item.assignee}" if item.assignee else None

    @override
    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Ajoute à la liste ; le site choisit le rayon d'un article."""
        if self._list is None:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_found")
        await self._async_add(self._list, item)


class PersonEntity(FoyerEntity):
    """Tâches confiées à une personne, toutes listes confondues."""

    _attr_translation_key = "person"

    def __init__(self, coordinator: FoyerCoordinator, person: Person) -> None:
        """Retient la personne."""
        super().__init__(coordinator, f"person_{person.id}")
        self._person_id = person.id
        self._attr_translation_placeholders = {"name": person.name}

    @property
    def _target(self) -> FoyerList | None:
        """Liste où ranger un ajout : celle des options, ou la seule qui existe."""
        lists = [
            entry_list
            for entry_list in self.coordinator.data.lists.values()
            if entry_list.kind == TASKS
        ]
        chosen = self.coordinator.config_entry.options.get(CONF_DEFAULT_LIST)
        if chosen is not None:
            lists = [entry_list for entry_list in lists if entry_list.key == chosen]
        if len(lists) != 1:
            return None
        shared_with = {person.id for person in lists[0].people}
        return lists[0] if self._person_id in shared_with else None

    @property
    @override
    def supported_features(self) -> TodoListEntityFeature:
        """L'ajout n'est proposé que si l'on sait où ranger la tâche."""
        features = (
            TodoListEntityFeature.UPDATE_TODO_ITEM
            | TodoListEntityFeature.DELETE_TODO_ITEM
            | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
            | TodoListEntityFeature.SET_DUE_DATE_ON_ITEM
        )
        if self._target is not None:
            features |= TodoListEntityFeature.CREATE_TODO_ITEM
        return features

    @override
    def _entries(self) -> list[tuple[FoyerList, Item]]:
        return [
            (entry_list, item)
            for entry_list in self.coordinator.data.lists.values()
            if entry_list.kind == TASKS
            for item in entry_list.items
            if item.assignee_id == self._person_id
        ]

    @override
    def _header(self, entry_list: FoyerList, item: Item) -> str | None:
        return f"{LIST}{entry_list.name}"

    @override
    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Ajoute une tâche confiée à cette personne."""
        if (target := self._target) is None:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="no_default_list")
        await self._async_add(target, item, self._person_id)
