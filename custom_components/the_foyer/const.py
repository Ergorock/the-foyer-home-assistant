"""Constantes de l'intégration The Foyer."""

from datetime import timedelta

DOMAIN = "the_foyer"

BASE_URL = "https://the-foyer.eu"

CONF_DEFAULT_LIST = "default_list"
"""Liste de tâches où ranger ce qui est ajouté depuis la liste d'une personne."""

UPDATE_INTERVAL = timedelta(seconds=30)

MENU = "menu"
"""Clé du calendrier des repas."""
