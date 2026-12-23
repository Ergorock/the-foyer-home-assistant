# The Foyer pour Home Assistant

Vos listes de courses et de tâches [The Foyer](https://the-foyer.eu) dans Home Assistant : les voir, ajouter, cocher, modifier et supprimer. L'agenda de la famille et le menu de la semaine y sont aussi, sous forme de calendriers.

## Installation

1. Dans Home Assistant, ouvrez la **Marketplace** (HACS avant la version 2026.11), ajoutez le dépôt personnalisé `https://github.com/ergorock/the-foyer-home-assistant` avec le type **Intégration**, puis installez **The Foyer**.
2. Redémarrez Home Assistant.
3. Dans The Foyer, ouvrez **Profil → Clés d'accès** et créez une clé nommée « Home Assistant ». Copiez-la : elle ne s'affiche qu'une fois.
4. Dans Home Assistant, ouvrez **Paramètres → Appareils et services → Ajouter une intégration**, choisissez **The Foyer** et collez la clé.

Il faut Home Assistant 2026.10 ou plus récent.

## Ce qui apparaît

- **Une liste par liste de The Foyer** que vous pouvez voir : les vôtres et celles partagées avec vous ou votre famille.
- **Une liste « Tâches – Prénom » par membre de la famille**, avec les tâches qui lui sont confiées. Seules les tâches des listes visibles avec votre clé y figurent.

- **Un calendrier par calendrier de The Foyer** : un par personne, « Famille », et ceux que vous avez ajoutés. Voir [L'agenda](#lagenda).
- **Un calendrier « Repas »** : un événement par repas, à midi et à 19 h, avec les plats prévus. Il s'affiche dans toute carte de calendrier ; le menu se modifie sur le site ou dans la carte « The Foyer : le menu ».
- **Deux capteurs, « Repas de midi » et « Repas du soir »** : les plats du jour, ou « inconnu » si rien n'est prévu.

La description d'un élément de liste commence par une précision ajoutée par l'intégration : la quantité d'un article, la personne à qui une tâche est confiée, ou la liste d'où elle vient.

Les listes sont relues toutes les 30 secondes ; une modification faite dans Home Assistant est envoyée aussitôt.

### Confier une tâche depuis Home Assistant

Une tâche ajoutée à « Tâches – Sam » est confiée à Sam. Si vous avez plusieurs listes de tâches, choisissez où ranger ces ajouts dans les **options** de l'intégration ; cette liste doit être partagée avec la personne.

## L'agenda

The Foyer est l'agenda de référence, et chacun de ses calendriers existe dans Home Assistant, par exemple `calendar.the_foyer_sam`. Ce sont de vrais calendriers : ils servent aux automatisations, à la page Calendrier et aux cartes de calendrier, dont Calendar Card Pro.

Ajouts, modifications et suppressions fonctionnent dans les deux sens. Pour un événement répété, on choisit une seule date, ou celle-ci et les suivantes. Un événement qui concerne plusieurs personnes est dans plusieurs calendriers : le modifier le change partout, le supprimer ne le retire que du calendrier où vous êtes.

### Copier vos calendriers actuels

Dans les **options** de l'intégration, choisissez **Copier un calendrier existant**, puis le calendrier d'origine et celui de The Foyer. L'année passée et les deux ans à venir sont copiés, répétitions comprises. Le calendrier d'origine n'est que lu ; recommencer ne crée pas de doublon.

Pensez ensuite à remplacer l'ancien calendrier dans vos cartes et vos automatisations. Quand tout vous convient, vous pouvez supprimer l'ancien.

## Vos recettes Mealie

Si l'intégration [Mealie](https://www.home-assistant.io/integrations/mealie) est installée dans Home Assistant, vos recettes sont copiées dans The Foyer : leur nom, leurs ingrédients et leur lien. Vous pouvez alors les choisir au menu et envoyer leurs ingrédients à une liste de courses depuis le site. Rien n'est modifié dans Mealie.

Une recette ajoutée, renommée ou supprimée est suivie en 5 minutes ; un changement d'ingrédients, en 6 heures. Le bouton **Copier les recettes Mealie**, sur la page de l'appareil The Foyer, copie tout de suite les nouvelles recettes. S'il ne peut pas, il affiche pourquoi.

Dans les **options** de l'intégration, vous pouvez arrêter cette copie (les recettes copiées sont alors retirées du site) ou indiquer l'adresse de Mealie dans votre navigateur, si 📖 n'ouvre pas la bonne page.

## Cartes pour vos tableaux de bord

Quatre cartes sont fournies avec l'intégration. Modifiez un tableau de bord, choisissez **Ajouter une carte** et cherchez « The Foyer » :

- **The Foyer : une liste** – les courses rangées par rayon avec quantités et photos, ou les tâches par date avec l'image de la personne. On y coche et on y ajoute ; une nouvelle tâche peut être datée et confiée à quelqu'un.
- **The Foyer : la famille** – chaque membre avec ses tâches, les retards en premier. Le **+** à côté d'un prénom lui ajoute une tâche ; celui du haut en ajoute une sans personne, ou pour quelqu'un au choix. Les tâches sans personne des listes partagées sont regroupées dans « Pour tout le monde ».
- **The Foyer : le menu** – les repas des prochains jours. Le **+** ajoute un plat, un appui sur un plat permet de le changer, de le déplacer ou de le retirer, et 📖 ouvre sa recette. Un simple libellé suffit ; vos recettes sont proposées pendant la saisie.
- **The Foyer : l'agenda** – les événements de toute la famille, en liste, en colonnes ou par mois. Un événement commun à plusieurs personnes n'y est qu'une fois, avec l'image de chacune. Le **+** en ajoute un, pour une ou plusieurs personnes, répété ou non ; un appui sur un événement montre le détail et permet de le modifier ou de le supprimer partout. Un appui sur le nom d'un calendrier le masque.

Tout se règle dans l'éditeur visuel de la carte, sans écrire de code : en-tête, couleur, taille du texte (utile sur une tablette murale), espacement, fond transparent, disposition, détails à montrer et filtres. Les cartes suivent le thème de Home Assistant : couleurs, coins, titres, clair ou sombre.

En YAML, chaque réglage est facultatif. La valeur indiquée est celle qui s'applique sans lui ; après `#`, les autres choix.

Pour toutes les cartes :

```yaml
title: À la maison # sinon le nom de la liste, « La famille », « Au menu » ou « L'agenda »
icon: mdi:home # sinon l'image de la liste
show_header: true
show_link: true # lien vers The Foyer ; la carte famille n'en a pas
theme_colors: true # false : la couleur de chaque application (vert, bleu, violet, turquoise)
theme: Mon thème # pour cette carte seulement ; sinon celui de la page
color: blue # nom d'une couleur de Home Assistant ou couleur CSS ; l'emporte sur le thème
text_size: normal # small, large
density: normal # airy, compact, mini (très compact : une ligne par tâche, article, jour ou événement)
transparent: false
glass: auto # verre dépoli : always, never ; « auto » suit le thème
```

Une liste :

```yaml
type: custom:the-foyer-list-card
entity: todo.the_foyer_maison # obligatoire
show_add: true
show_completed: true
show_summary: true
show_progress: true # barre de progression des courses
columns: 1 # 2, 3, auto ; moins si la carte est trop étroite
sort: default # name, recent
group: true # par rayon ou par date
show_photo: true
show_quantity: true
show_description: true
show_due: true
show_assignee: true
only_due: false # true : tâches en retard et du jour seulement
aisles: [] # noms des rayons à montrer, tous si vide
max_rows: 10 # sans limite si absent
```

La famille :

```yaml
type: custom:the-foyer-family-card
layout: columns # rows, summary (l'image de chacun et son nombre de tâches, à toucher pour le détail)
entities: # dans l'ordre voulu ; toutes les personnes si absent
  - todo.the_foyer_taches_sam
avatar_size: normal # small, large
show_add: true
show_unassigned: true # « Pour tout le monde » : les tâches sans personne
hide_empty: false # true : masque les personnes sans tâche
only_due: false
max_items: 4
show_due: true
show_description: true
```

Le menu :

```yaml
type: custom:the-foyer-menu-card
layout: list # week (jours en colonnes), today (aujourd'hui en grand)
days: 7
start: today # monday ; sans effet avec « today »
slots: both # lunch, dinner
hide_empty_days: false
editable: true
```

L'agenda :

```yaml
type: custom:the-foyer-agenda-card
layout: list # week (jours en colonnes), month
calendars: # dans l'ordre voulu ; tous si absent
  - calendar.the_foyer_sam
days: 7 # sans effet avec « month »
start: today # monday
hide_empty_days: true # pour la liste
max_events: 10 # pour la liste ; sans limite si absent
show_navigation: true # flèches pour changer de période
show_legend: true # calendriers à toucher pour les masquer
show_end: true
show_location: true
show_description: false
show_people: true
editable: true
```

Les jours en colonnes et le mois demandent de la place : élargissez la carte dans l'onglet **Disposition** de son éditeur.

Si les cartes n'apparaissent pas après l'installation ou une mise à jour, redémarrez Home Assistant puis rechargez la page.

## Exemples d'automatisation

Annoncer le dîner une heure avant :

```yaml
alias: Annoncer le dîner
triggers:
  - trigger: calendar
    event: start
    entity_id: calendar.the_foyer_repas
    offset: "-01:00:00"
actions:
  - action: notify.notify
    data:
      message: "Au menu : {{ trigger.calendar_event.summary }}"
```

Prévenir une demi-heure avant chaque événement de Sam :

```yaml
alias: Prévenir Sam
triggers:
  - trigger: calendar
    event: start
    entity_id: calendar.the_foyer_sam
    offset: "-00:30:00"
actions:
  - action: notify.notify
    data:
      message: "Dans 30 minutes : {{ trigger.calendar_event.summary }}"
```

Ajouter une tâche quand la machine a fini :

```yaml
alias: Étendre le linge
triggers:
  - trigger: state
    entity_id: binary_sensor.lave_linge
    from: "on"
    to: "off"
actions:
  - action: todo.add_item
    target:
      entity_id: todo.the_foyer_taches_sam
    data:
      item: Étendre le linge
```

## Limites

Les rappels par e-mail et le choix des personnes d'un événement se règlent sur le site. Le menu couvre le mois passé et les deux mois à venir. Le rayon d'un article est choisi par The Foyer. La quantité, la priorité, la répétition et le changement de personne se règlent sur le site.

## Désinstaller

Supprimez l'intégration dans Home Assistant, puis révoquez la clé dans **Profil → Clés d'accès**.
