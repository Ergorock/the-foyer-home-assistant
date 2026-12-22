"""Constantes de l'intégration The Foyer."""

from datetime import timedelta

DOMAIN = "the_foyer"

BASE_URL = "https://the-foyer.eu"

CONF_DEFAULT_LIST = "default_list"
"""Liste de tâches où ranger ce qui est ajouté depuis la liste d'une personne."""

CONF_MEALIE = "mealie"
"""Copier les recettes de Mealie sur le site."""

CONF_MEALIE_URL = "mealie_url"
"""Adresse de Mealie pour un navigateur, si celle de Home Assistant n'y fonctionne pas."""

UPDATE_INTERVAL = timedelta(seconds=30)

MENU = "menu"
"""Clé du calendrier des repas."""
