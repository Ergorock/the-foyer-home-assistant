/**
 * Cartes The Foyer : une liste (courses par rayon, tâches par date), la famille, le menu et l'agenda.
 * Sans bibliothèque ni étape de construction. Tout texte venu du site passe par `textContent`.
 */

const TEXTS = {
  fr: {
    late: "En retard", today: "Aujourd'hui", tomorrow: "Demain", later: "Plus tard", none: "Sans date",
    otherAisle: "Sans rayon", done: "Terminées", bought: "Dans le panier", todo: "à faire", tobuy: "à acheter",
    allDone: "Tout est fait 🎉", allBought: "Tout est dans le panier 🎉", empty: "Rien pour l'instant.",
    addItem: "Ajouter un article…", addTask: "Ajouter une tâche…", add: "Ajouter", due: "Pour le", nobody: "Personne",
    assignTo: "Confier à", into: "Liste où la ranger", addTo: "Ajouter une tâche à", noList: "Aucune liste de tâches n'est partagée avec cette personne. Dans The Foyer, ouvrez une liste, puis « Réglages et partage » et « Partager avec la famille ».", noTaskList: "Créez d'abord une liste de tâches dans The Foyer.", addAny: "Ajouter une tâche", unassigned: "Pour tout le monde", nothing: "Aucune tâche en cours 🎉", free: "Rien à faire 🎉", more: "de plus", less: "Réduire", family: "La famille",
    openSite: "Ouvrir dans The Foyer", offline: "The Foyer ne répond pas : dernière version connue.",
    missing: "Liste introuvable. Choisissez-en une autre dans les réglages de la carte.", loading: "Chargement…",
    failed: "Modification non enregistrée", high: "Prioritaire", repeats: "Se répète", choose: "Choisissez une liste.",
    form: { entity: "Liste", title: "Titre (facultatif)", show_add: "Permettre l'ajout", show_completed: "Montrer les éléments cochés", entities: "Personnes (toutes si vide)", max_items: "Tâches affichées par personne", hide_empty: "Masquer les personnes sans tâche", show_unassigned: "Montrer « Pour tout le monde » (tâches sans personne)", menu: "Calendrier du menu (facultatif)", days: "Nombre de jours", editable: "Permettre les modifications", show_header: "Montrer l'en-tête", icon: "Icône (facultatif)", show_summary: "Montrer le résumé", show_progress: "Montrer la barre de progression", show_link: "Montrer le lien vers The Foyer", theme_colors: "Couleurs du thème", theme: "Thème de cette carte (celui de la page si vide)", color: "Autre couleur (facultatif)", text_size: "Taille du texte", density: "Espacement", transparent: "Fond transparent", glass: "Verre dépoli", columns: "Colonnes", group: "Regrouper par rayon ou par date", sort: "Tri", show_photo: "Photo", show_quantity: "Quantité", show_description: "Description", show_due: "Date", show_assignee: "Personne", only_due: "Seulement en retard et aujourd'hui", aisles: "Rayons (tous si vide)", max_rows: "Nombre maximum de lignes", layout: "Disposition", avatar_size: "Taille des images", slots: "Repas", start: "Premier jour", hide_empty_days: "Masquer les jours vides", calendars: "Calendriers (tous si vide)", max_events: "Nombre maximum d'événements (liste)", show_end: "Heure de fin", show_location: "Lieu", show_people: "Personnes", show_navigation: "Montrer les flèches", show_legend: "Montrer les calendriers à filtrer" },
    sections: { header: "En-tête", style: "Apparence", arrange: "Disposition", details: "Détails à montrer", filter: "Filtres", people: "Personnes", tasks: "Tâches", days: "Jours et repas", agendaDays: "Jours" },
    choices: { glass: { auto: "Selon le thème", always: "Toujours", never: "Jamais" }, text_size: { small: "Petit", normal: "Normal", large: "Grand" }, density: { mini: "Très compact, une ligne chacun", compact: "Compact", normal: "Normal", airy: "Aéré" }, columns: { auto: "Selon la largeur", 1: "1", 2: "2", 3: "3" }, sort: { default: "Habituel", name: "Par nom", recent: "Derniers ajouts d'abord" }, avatar_size: { small: "Petites", normal: "Normales", large: "Grandes" }, slots: { both: "Midi et soir", lunch: "Midi", dinner: "Soir" }, start: { today: "Aujourd'hui", monday: "Lundi" } },
    familyLayout: { columns: "En colonnes", rows: "En lignes", summary: "Résumé, à toucher pour le détail" }, menuLayout: { list: "Liste", week: "Semaine en colonnes", today: "Aujourd'hui en grand" },
    help: { theme_colors: "Sinon, chaque application garde la sienne : vert pour les courses, bleu pour les tâches, violet pour le menu, turquoise pour l'agenda.", aisles: "Un article ajouté dans un autre rayon n'apparaîtra pas sur cette carte.", entities: "Affichées dans l'ordre choisi.", only_due: "Une tâche ajoutée depuis la carte est alors proposée pour aujourd'hui.", columns: "Moins de colonnes si la carte est trop étroite." }, freeToday: "Rien pour aujourd'hui 🎉", usually: "Sans choix :",
    lunch: "Midi", dinner: "Soir", menu: "Au menu", noMeal: "Rien de prévu", noMenu: "Aucun plat prévu ces prochains jours.", missingMenu: "Menu introuvable : vérifiez que l'intégration The Foyer est connectée.",
    restart: "Mise à jour installée : redémarrez Home Assistant pour la terminer.", addMeal: "Ajouter un plat", editMeal: "Modifier", what: "Qu'est-ce qu'on mange ?", day: "Jour", save: "Enregistrer", remove: "Retirer", cancel: "Annuler", recipe: "Voir la recette",
    menuCard: { name: "The Foyer : le menu", text: "Les repas des prochains jours, à préparer midi et soir." },
    agenda: "L'agenda", addEvent: "Ajouter un événement", noEvents: "Rien de prévu sur cette période.", nothingToday: "Rien de prévu aujourd'hui", unread: "Événements non lus : The Foyer ne répond pas. Nouvel essai dans un instant.",
    missingAgenda: "Calendriers introuvables. Choisissez-en d'autres dans les réglages de la carte.", noAgenda: "Agenda introuvable : si vous venez de mettre à jour l'intégration, redémarrez Home Assistant.",
    previous: "Avant", next: "Après", allDay: "Toute la journée", until: "jusqu'au", untilTime: "jusqu'à", current: "En cours", close: "Fermer", delete: "Supprimer", confirmDelete: "Oui, supprimer", deleteWhat: "Que faut-il supprimer ?", changeWhat: "Que faut-il modifier ?",
    count: (number) => (number === 0 ? "rien de prévu" : `${number} événement${number > 1 ? "s" : ""}`),
    scopes: { one: "Cette date seulement", following: "Cette date et les suivantes", all: "Toutes les dates" }, frequencies: { "": "Une seule fois", day: "Tous les jours", week: "Toutes les semaines", fortnight: "Toutes les deux semaines", month: "Tous les mois", year: "Tous les ans" },
    eventTitle: "Titre", startDay: "Jour de début", startTime: "Heure de début", endDay: "Jour de fin", endTime: "Heure de fin", from: "Du", to: "Au", place: "Lieu (facultatif)", note: "Note (facultatif)", repeat: "Répétition", whoFor: "Pour qui ?", pickSomeone: "Choisissez au moins un calendrier.", endFirst: "La fin doit venir après le début.",
    agendaLayout: { list: "Liste", week: "Jours en colonnes", month: "Mois" },
    agendaCard: { name: "The Foyer : l'agenda", text: "Les événements de toute la famille, en liste, en colonnes ou par mois." },
    list: { name: "The Foyer : une liste", text: "Courses par rayon, ou tâches par date avec l'image de chacun." },
    familyCard: { name: "The Foyer : la famille", text: "Chaque membre avec ses tâches." },
  },
  en: {
    late: "Overdue", today: "Today", tomorrow: "Tomorrow", later: "Later", none: "No date",
    otherAisle: "No aisle", done: "Completed", bought: "In the basket", todo: "to do", tobuy: "to buy",
    allDone: "All done 🎉", allBought: "Everything is in the basket 🎉", empty: "Nothing yet.",
    addItem: "Add an item…", addTask: "Add a task…", add: "Add", due: "Due on", nobody: "Nobody",
    assignTo: "Assign to", into: "List to put it in", addTo: "Add a task for", noList: "No task list is shared with this person. In The Foyer, open a list, then its sharing settings, and share it with the family.", noTaskList: "Create a task list in The Foyer first.", addAny: "Add a task", unassigned: "For everyone", nothing: "No open tasks 🎉", free: "Nothing to do 🎉", more: "more", less: "Show less", family: "Family",
    openSite: "Open in The Foyer", offline: "The Foyer is not responding: showing the last known version.",
    missing: "List not found. Choose another one in the card settings.", loading: "Loading…",
    failed: "Change not saved", high: "High priority", repeats: "Repeats", choose: "Choose a list.",
    form: { entity: "List", title: "Title (optional)", show_add: "Allow adding", show_completed: "Show checked items", entities: "People (all if empty)", max_items: "Tasks shown per person", hide_empty: "Hide people without tasks", show_unassigned: "Show “For everyone” (tasks assigned to nobody)", menu: "Menu calendar (optional)", days: "Number of days", editable: "Allow changes", show_header: "Show the header", icon: "Icon (optional)", show_summary: "Show the summary", show_progress: "Show the progress bar", show_link: "Show the link to The Foyer", theme_colors: "Theme colours", theme: "Theme for this card (the page's if empty)", color: "Other colour (optional)", text_size: "Text size", density: "Spacing", transparent: "Transparent background", glass: "Frosted glass", columns: "Columns", group: "Group by aisle or date", sort: "Sort", show_photo: "Photo", show_quantity: "Quantity", show_description: "Description", show_due: "Date", show_assignee: "Person", only_due: "Only overdue and today", aisles: "Aisles (all if empty)", max_rows: "Maximum number of rows", layout: "Layout", avatar_size: "Picture size", slots: "Meals", start: "First day", hide_empty_days: "Hide empty days", calendars: "Calendars (all if empty)", max_events: "Maximum number of events (list)", show_end: "End time", show_location: "Location", show_people: "People", show_navigation: "Show the arrows", show_legend: "Show the calendars to filter" },
    sections: { header: "Header", style: "Appearance", arrange: "Layout", details: "Details to show", filter: "Filters", people: "People", tasks: "Tasks", days: "Days and meals", agendaDays: "Days" },
    choices: { glass: { auto: "Depending on the theme", always: "Always", never: "Never" }, text_size: { small: "Small", normal: "Normal", large: "Large" }, density: { mini: "Very compact, one line each", compact: "Compact", normal: "Normal", airy: "Airy" }, columns: { auto: "Depending on width", 1: "1", 2: "2", 3: "3" }, sort: { default: "Usual", name: "By name", recent: "Latest first" }, avatar_size: { small: "Small", normal: "Normal", large: "Large" }, slots: { both: "Lunch and dinner", lunch: "Lunch", dinner: "Dinner" }, start: { today: "Today", monday: "Monday" } },
    familyLayout: { columns: "Columns", rows: "Rows", summary: "Summary, tap for details" }, menuLayout: { list: "List", week: "Week in columns", today: "Large today" },
    help: { theme_colors: "Otherwise each application keeps its own: green for shopping, blue for tasks, purple for the menu, teal for the calendar.", aisles: "An item added to another aisle will not appear on this card.", entities: "Shown in the chosen order.", only_due: "A task added from the card is then set for today.", columns: "Fewer columns if the card is too narrow." }, freeToday: "Nothing for today 🎉", usually: "If not set:",
    agenda: "Calendar", addEvent: "Add an event", noEvents: "Nothing planned in this period.", nothingToday: "Nothing planned today", unread: "Events not loaded: The Foyer is not responding. Trying again shortly.",
    missingAgenda: "Calendars not found. Choose others in the card settings.", noAgenda: "Calendar not found: if you have just updated the integration, restart Home Assistant.",
    previous: "Previous", next: "Next", allDay: "All day", until: "until", untilTime: "until", current: "Now", close: "Close", delete: "Delete", confirmDelete: "Yes, delete", deleteWhat: "What should be deleted?", changeWhat: "What should be changed?",
    count: (number) => (number === 0 ? "nothing planned" : `${number} event${number > 1 ? "s" : ""}`),
    scopes: { one: "This date only", following: "This date and the following", all: "All dates" }, frequencies: { "": "Once", day: "Every day", week: "Every week", fortnight: "Every two weeks", month: "Every month", year: "Every year" },
    eventTitle: "Title", startDay: "Start day", startTime: "Start time", endDay: "End day", endTime: "End time", from: "From", to: "To", place: "Location (optional)", note: "Note (optional)", repeat: "Repeat", whoFor: "Who for?", pickSomeone: "Choose at least one calendar.", endFirst: "The end must come after the start.",
    agendaLayout: { list: "List", week: "Days in columns", month: "Month" },
    agendaCard: { name: "The Foyer: calendar", text: "The whole family's events, as a list, in columns or by month." },
    list: { name: "The Foyer: a list", text: "Shopping by aisle, or tasks by date with everyone's picture." },
    lunch: "Lunch", dinner: "Dinner", menu: "On the menu", noMeal: "Nothing planned", noMenu: "No meals planned for the next few days.", missingMenu: "Menu not found: check that The Foyer integration is connected.",
    restart: "Update installed: restart Home Assistant to finish it.", addMeal: "Add a dish", editMeal: "Edit", what: "What's to eat?", day: "Day", save: "Save", remove: "Remove", cancel: "Cancel", recipe: "Open the recipe",
    menuCard: { name: "The Foyer: menu", text: "Plan lunch and dinner for the next few days." },
    familyCard: { name: "The Foyer: family", text: "Each member with their tasks." },
  },
};

const language = (hass) => ((hass?.locale?.language ?? hass?.language ?? navigator.language).startsWith("fr") ? "fr" : "en");

/** Temps pendant lequel un élément coché reste en place, pour pouvoir se raviser. */
const LINGER = 2500;

/* ---------------------------------------------------------------- Données partagées */

/** Un seul abonnement par connexion, quel que soit le nombre de cartes. */
const stores = new WeakMap();

class Store {
  constructor(connection) {
    this.connection = connection;
    this.listeners = new Set();
    this.entities = null;
  }

  static of(connection) {
    if (!stores.has(connection)) stores.set(connection, new Store(connection));
    return stores.get(connection);
  }

  listen(listener) {
    this.listeners.add(listener);
    this.open();
    return () => {
      this.listeners.delete(listener);
      // Changement d'onglet : la carte suivante s'abonne juste après.
      setTimeout(() => this.listeners.size === 0 && this.close(), 5000);
    };
  }

  open() {
    if (this.subscription) return;
    const subscription = this.connection.subscribeMessage(
      (event) => {
        this.entities = event.entities;
        this.listeners.forEach((listener) => listener());
      },
      { type: "the_foyer/subscribe" },
    );
    this.subscription = subscription;
    // Intégration pas encore démarrée : nouvel essai.
    subscription.catch(() => {
      if (this.subscription === subscription) this.subscription = null;
      setTimeout(() => this.listeners.size > 0 && this.open(), 5000);
    });
  }

  close() {
    const subscription = this.subscription;
    this.subscription = null;
    subscription?.then((stop) => stop()).catch(() => {});
  }
}

/* ---------------------------------------------------------------- Outils */

/** Crée un élément ; les enfants texte ne sont jamais lus comme du HTML. */
const el = (tag, attributes = {}, ...children) => {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (value === null || value === undefined || value === false) continue;
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...children.flat().filter((child) => child !== null && child !== undefined && child !== false));
  return node;
};

const webUrl = (url) => (/^https?:\/\//.test(url ?? "") ? url : null);

const avatar = (person, size = "") => {
  const url = webUrl(person.avatar?.url);
  return el(
    "span",
    { class: `avatar ${size}`, title: person.name },
    url ? el("img", { src: url, alt: "", loading: "lazy" }) : (person.avatar?.text ?? person.name.trim().charAt(0).toUpperCase()),
  );
};

const todayIn = (hass) => new Intl.DateTimeFormat("en-CA", { timeZone: hass?.config?.time_zone, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());

const dayAfter = (day, count) => new Date(Date.parse(day) + count * 86_400_000).toISOString().slice(0, 10);

/** Sans accents ni majuscules, pour chercher. */
const plain = (text) => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();

const daysBetween = (from, to) => Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000);

const dueLabel = (due, today, t, lang) => {
  const days = daysBetween(today, due);
  if (days === 0) return t.today;
  if (days === 1) return t.tomorrow;
  const near = days > 1 && days < 7;
  return new Intl.DateTimeFormat(lang, { timeZone: "UTC", ...(near ? { weekday: "long" } : { day: "numeric", month: "short", ...(due.slice(0, 4) !== today.slice(0, 4) && { year: "numeric" }) }) }).format(new Date(due));
};

const rank = { high: 0, normal: 1, low: 2 };
const byDate = (a, b) => (a.due ?? "9999").localeCompare(b.due ?? "9999") || (rank[a.priority] ?? 1) - (rank[b.priority] ?? 1) || Number(a.uid) - Number(b.uid);
const byCompletion = (a, b) => (b.completed_at ?? "9999").localeCompare(a.completed_at ?? "9999");

/** « blue » (sélecteur de couleur de Home Assistant), ou une couleur CSS écrite à la main. */
const cssColor = (color) => {
  if (typeof color !== "string" || color === "" || color === "none") return null;
  if (/^[a-z]+(-[a-z]+)*$/.test(color)) return `var(--${color}-color, ${CSS.supports("color", color) ? color : "var(--primary-color)"})`;
  return CSS.supports("color", color) ? color : null;
};

/** Luminosité d'une couleur calculée par le navigateur, de 0 à 1. */
const luminance = (rgb) => {
  const channels = /^rgba?\(/.test(rgb) ? rgb.match(/[\d.]+/g).slice(0, 3).map((value) => value / 255) : null;
  if (!channels) return null;
  const [r, g, b] = channels.map((value) => (value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

/* ---------------------------------------------------------------- Apparence */

const STYLE = `
:host { --accent: #c2410c; --ink: var(--accent); --row: 48px; --gap: 7px; --head: 16px; --face: 48px; display: block; height: 100%; }
:host([kind="shopping"]) { --accent: #15803d; }
:host([kind="tasks"]), :host([kind="person"]) { --accent: #1d4ed8; }
:host([kind="menu"]) { --accent: #7e22ce; }
:host([kind="agenda"]) { --accent: #0f766e; }
:host([dark]) { --accent: #fb923c; }
:host([dark][kind="shopping"]) { --accent: #4ade80; }
:host([dark][kind="tasks"]), :host([dark][kind="person"]) { --accent: #93b4ff; }
:host([dark][kind="menu"]) { --accent: #d8b4fe; }
:host([dark][kind="agenda"]) { --accent: #5eead4; }
ha-card { --soft: color-mix(in srgb, var(--accent) 13%, transparent); --line: var(--divider-color, color-mix(in srgb, var(--primary-text-color) 10%, transparent)); --round: var(--ha-card-border-radius, var(--ha-border-radius-lg, 12px));
  --on-accent: #fff; height: 100%; box-sizing: border-box; overflow: hidden; color: var(--primary-text-color); font-size: 15px; line-height: 1.35; }
:host([dark]) ha-card { --on-accent: #111; }
* { box-sizing: border-box; }
button, input, select { font: inherit; color: inherit; }
button { background: none; border: 0; padding: 0; cursor: pointer; text-align: start; }
button:focus-visible, a:focus-visible, input:focus-visible, select:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
header { display: flex; align-items: center; gap: 12px; padding: var(--head) 16px; }
.badge { display: grid; place-items: center; flex: none; width: 44px; height: 44px; border-radius: min(14px, var(--round)); background: var(--soft); font-size: 24px; }
.heading { flex: 1; min-width: 0; }
h2 { margin: 0; color: var(--ha-card-header-color, inherit); font-family: var(--ha-card-header-font-family, inherit); font-size: 18px; font-weight: 600; overflow-wrap: anywhere; }
.sub { color: var(--secondary-text-color); font-size: 13px; }
.late { color: var(--error-color, #b91c1c); font-weight: 600; }
.site { display: grid; place-items: center; flex: none; width: 40px; height: 40px; border-radius: 50%; color: var(--secondary-text-color); text-decoration: none; }
.site:hover { background: var(--soft); }
.bar { height: 4px; margin: -4px 16px 12px; border-radius: 2px; background: var(--soft); overflow: hidden; }
.bar i { display: block; height: 100%; border-radius: 2px; background: var(--accent); transition: width .3s; }
.notice { margin: 0 16px 12px; padding: 8px 12px; border-radius: 10px; background: color-mix(in srgb, var(--warning-color, #f59e0b) 16%, transparent); font-size: 13px; }
form { margin: 0 16px 12px; }
.add { display: flex; gap: 8px; }
.add input { flex: 1; min-width: 0; height: 44px; padding: 0 14px; border: 1px solid var(--line); border-radius: 22px; background: color-mix(in srgb, var(--primary-text-color) 4%, transparent); }
.add button { flex: none; width: 44px; height: 44px; border-radius: 50%; background: var(--accent); color: var(--on-accent); font-size: 24px; line-height: 1; text-align: center; }
.add button:disabled { opacity: .4; cursor: default; }
.extra { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding-top: 8px; }
.extra[hidden] { display: none; }
.extra input, .extra select { height: 36px; max-width: 100%; padding: 0 10px; border: 1px solid var(--line); border-radius: 18px; background: transparent; font-size: 13px; }
:host([dark]) input, :host([dark]) select { color-scheme: dark; }
.pick { border-radius: 50%; opacity: .5; }
.pick[aria-pressed="true"] { opacity: 1; box-shadow: 0 0 0 2px var(--accent); }
.avatar { display: inline-grid; place-items: center; flex: none; width: 28px; height: 28px; border-radius: 50%; overflow: hidden; background: var(--soft); color: var(--ink); font-weight: 600; font-size: 15px; }
.avatar.pickable { width: 36px; height: 36px; font-size: 18px; }
.avatar.big { width: var(--face); height: var(--face); font-size: calc(var(--face) * .52); }
.avatar img, .photo { width: 100%; height: 100%; object-fit: cover; }
.body { padding-bottom: 8px; }
h3 { display: flex; align-items: center; gap: 6px; margin: 0; padding: 10px 16px 4px; font-size: 13px; font-weight: 600; color: var(--secondary-text-color); }
h3.late { color: var(--error-color, #b91c1c); }
.row { display: flex; align-items: center; gap: 12px; width: 100%; min-height: var(--row); padding: var(--gap) 16px; }
.row:hover { background: color-mix(in srgb, var(--accent) 6%, transparent); }
.row:focus-visible { outline-offset: -3px; }
.box { display: grid; place-items: center; flex: none; width: 24px; height: 24px; border: 2px solid color-mix(in srgb, var(--primary-text-color) 35%, transparent); border-radius: 50%; color: transparent; font-size: 14px; transition: background .15s, border-color .15s; }
[aria-checked="true"] .box { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
.text { flex: 1; min-width: 0; overflow-wrap: anywhere; }
[aria-checked="true"] .name { color: var(--secondary-text-color); text-decoration: line-through; }
.details { display: flex; flex-wrap: wrap; gap: 0 10px; color: var(--secondary-text-color); font-size: 13px; }
.details .note { flex-basis: 100%; white-space: pre-line; }
.pill { flex: none; padding: 2px 10px; border-radius: 12px; background: var(--soft); color: var(--ink); font-size: 13px; font-weight: 600; }
.photo { flex: none; width: 40px; height: 40px; border-radius: min(10px, var(--round)); }
.toggle { width: 100%; padding: 12px 16px; color: var(--secondary-text-color); font-size: 13px; font-weight: 600; }
.message { padding: 8px 16px 20px; color: var(--secondary-text-color); text-align: center; }
.day { margin: 0 12px 8px; padding: 10px 12px; border: 1px solid var(--line); border-radius: var(--round); }
.day.now { border-color: transparent; background: var(--soft); }
.day .top { display: flex; align-items: center; min-height: 32px; }
.day h3 { flex: 1; padding: 0; }
.day .plus { margin: -4px -6px -4px 0; background: transparent; }
.day .plus:hover { background: var(--soft); }
.day.now h3 { color: var(--ink); }
.meal { display: flex; gap: 12px; }
.meal .slot { flex: none; width: 36px; padding-top: 6px; color: var(--secondary-text-color); font-size: 13px; line-height: 20px; }
.meal .dishes { flex: 1; min-width: 0; overflow-wrap: anywhere; }
.dish { display: flex; align-items: center; gap: 4px; }
.dish .name { flex: 1; min-width: 0; padding: 6px 0; overflow-wrap: anywhere; }
button.name:hover { color: var(--ink); }
.dish a { display: grid; place-items: center; flex: none; width: 36px; height: 32px; border-radius: 10px; text-decoration: none; }
.dish a:hover { background: var(--soft); }
.day form { margin: 8px 0 6px; padding: 10px; border-radius: min(14px, var(--round)); background: var(--ha-card-background, var(--card-background-color, #fff)); border: 1px solid var(--line); }
.day form > input { width: 100%; height: 44px; padding: 0 14px; border: 1px solid var(--line); border-radius: 22px; background: transparent; }
.names { display: grid; }
.names button { min-height: 40px; padding: 6px 14px; border-radius: 10px; overflow-wrap: anywhere; }
.names button:hover { background: var(--soft); }
.slots { display: inline-flex; border: 1px solid var(--line); border-radius: 18px; overflow: hidden; }
.slots button { height: 34px; padding: 0 14px; font-size: 13px; }
.slots button[aria-pressed="true"] { background: var(--accent); color: var(--on-accent); font-weight: 600; }
.actions { display: flex; flex-wrap: wrap; gap: 8px; padding-top: 10px; }
.actions button { height: 40px; padding: 0 16px; border: 1px solid var(--line); border-radius: 20px; }
.day .extra { gap: 8px; }
.actions button { white-space: nowrap; }
.actions .main { flex: 1 0 auto; border: 0; background: var(--accent); color: var(--on-accent); font-weight: 600; text-align: center; }
.actions .main:disabled { opacity: .4; cursor: default; }
.actions .danger { color: var(--error-color, #b91c1c); }
.picks { display: contents; }
.help { margin: 0 12px 10px; font-size: 13px; color: var(--secondary-text-color); }
.help a { color: var(--ink); font-weight: 600; }
.members { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 230px), 1fr)); gap: 12px; padding: 0 12px 12px; }
.member { border: 1px solid var(--line); border-radius: var(--round); padding-bottom: 6px; min-width: 0; }
.member header { padding: min(12px, var(--head)) 12px; }
.member form { margin: 0 12px 8px; }
.plus { flex: none; width: 40px; height: 40px; border-radius: 50%; background: var(--soft); color: var(--ink); font-size: 22px; line-height: 1; text-align: center; }
.plus[aria-expanded="true"] { transform: rotate(45deg); }
.member .row { padding-inline: 12px; }
.member .toggle { padding: 8px 12px; }
.member .message { padding: 4px 12px 14px; }
nav { display: flex; align-items: center; gap: 4px; padding: 0 12px 8px; }
.turn { flex: none; width: 40px; height: 40px; border-radius: 50%; font-size: 24px; line-height: 1; text-align: center; }
.turn:hover, .back:hover { background: var(--soft); }
.period { flex: 1; font-weight: 600; text-align: center; }
.period::first-letter { text-transform: uppercase; }
.back { height: 32px; padding: 0 12px; border: 1px solid var(--line); border-radius: 16px; font-size: 13px; }
.legend { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding: 0 16px 10px; }
.legend button { display: inline-flex; align-items: center; gap: 6px; min-height: 32px; padding: 0 12px; border: 1px solid var(--line); border-radius: 16px; font-size: 13px; }
.legend button[aria-pressed="false"] { opacity: .5; }
.legend i { width: 10px; height: 10px; border-radius: 50%; }
.date { display: flex; flex-wrap: wrap; align-items: flex-start; gap: 12px; margin: 0 16px; padding: var(--gap) 0; border-top: 1px solid var(--line); }
.date.past, .event.past { opacity: .6; }
.date.past .event.past { opacity: 1; }
.date .tile { display: grid; justify-items: center; flex: none; gap: 0; width: 52px; padding: 6px 0; border-radius: min(14px, var(--round)); font-size: 12px; font-weight: 400; line-height: 1.2; text-align: center; }
.tile b { color: var(--primary-text-color); font-size: 22px; line-height: 1.15; }
.date.now .tile { background: var(--accent); color: var(--on-accent); }
.date.now .tile b { color: inherit; }
.events { flex: 1; min-width: 0; }
.date .plus, .day .plus { background: transparent; }
.date .plus { margin: 2px -8px 0 0; }
.date .plus:hover { background: var(--soft); }
.none { padding: 12px 0; }
.day .none { padding: 4px 0; }
.event { display: flex; align-items: center; gap: 10px; width: 100%; min-height: var(--row); padding: 4px 6px 4px 0; border-radius: 8px; }
.event:hover { background: color-mix(in srgb, var(--accent) 6%, transparent); }
.stripe { flex: none; align-self: stretch; width: 4px; border-radius: 2px; }
.current { color: var(--ink); font-weight: 600; }
.people { display: flex; flex: none; }
.people .avatar + .avatar { margin-inline-start: -8px; }
.card-details { display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; margin: 4px 0 8px; padding: 12px; border: 1px solid var(--line); border-radius: min(14px, var(--round)); overflow-wrap: anywhere; }
.card-details .title { display: flex; gap: 10px; font-size: 17px; }
.card-details a { color: var(--ink); }
.card-details .note { white-space: pre-line; color: var(--secondary-text-color); }
.who-for { display: flex; flex-wrap: wrap; gap: 6px 14px; }
.who-for > span { display: inline-flex; align-items: center; gap: 6px; }
.card-details .actions { padding-top: 0; }
.date > form, .date > .card-details { flex: 1 0 100%; min-width: 0; }
.event[aria-expanded="true"] { background: var(--soft); }
.sheet { padding: 0 12px; }
.event-form, .day .event-form { display: grid; grid-template-columns: minmax(0, 1fr); gap: 10px; margin: 4px 0 10px; padding: 12px; border: 1px solid var(--line); border-radius: min(14px, var(--round)); background: var(--ha-card-background, var(--card-background-color, #fff)); }
.event-form input:not([type="checkbox"]), .event-form select, .event-form textarea { width: 100%; min-width: 0; height: 42px; padding: 0 12px; border: 1px solid var(--line); border-radius: 12px; background: transparent; font: inherit; color: inherit; }
.event-form textarea { height: auto; padding: 10px 12px; resize: vertical; }
.event-form [hidden] { display: none; }
.event-form .legend { padding: 0; }
.event-form .legend button[aria-pressed="false"] { opacity: .7; }
.event-form .legend button[aria-pressed="true"] { border-color: var(--accent); background: var(--soft); font-weight: 600; }
.whole { display: flex; align-items: center; gap: 10px; min-height: 32px; cursor: pointer; }
.whole input { width: 20px; height: 20px; margin: 0; accent-color: var(--accent); }
.moment { display: flex; align-items: center; gap: 8px; }
.moment > span { flex: none; width: 24px; color: var(--secondary-text-color); font-size: 13px; }
.event-form .moment input[type="date"] { flex: 1 1 130px; }
.event-form .moment input[type="time"] { flex: 1 1 90px; }
.problem { margin: 0; color: var(--error-color, #b91c1c); font-size: 13px; }
.problem:empty { display: none; }
.month { container-type: inline-size; display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); padding: 0 12px 10px; }
.weekday { padding: 4px 0; color: var(--secondary-text-color); font-size: 12px; text-align: center; }
.cell { display: flex; flex-direction: column; align-items: center; gap: 3px; min-width: 0; min-height: 46px; padding: 3px 2px; border-radius: 10px; }
.cell:hover { background: color-mix(in srgb, var(--accent) 6%, transparent); }
.cell.picked { background: var(--soft); }
.cell.other { opacity: .45; }
.number { display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; font-size: 14px; }
.cell.now .number { background: var(--accent); color: var(--on-accent); font-weight: 700; }
.marks { display: flex; justify-content: center; gap: 3px; max-width: 100%; }
.mark { display: flex; min-width: 0; }
.mark > span, .extra-mark { display: none; }
.mark .stripe { width: 7px; height: 7px; border-radius: 50%; }
@container (min-width: 620px) {
  .cell { align-items: stretch; min-height: 92px; padding: 4px; border: 1px solid var(--line); border-radius: 0; margin: 0 -1px -1px 0; }
  .marks { flex-direction: column; justify-content: flex-start; gap: 2px; }
  .mark { gap: 4px; font-size: 12px; line-height: 16px; }
  .mark > span { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .mark .stripe { width: 3px; height: auto; border-radius: 2px; }
  .extra-mark { display: block; padding-inline-start: 7px; color: var(--secondary-text-color); }
}
.week .event { align-items: flex-start; padding-inline-end: 0; }
.week .event .people { display: none; }
.badge ha-icon { color: var(--ink); --mdc-icon-size: 26px; }
/* Réglages d'apparence. « zoom » agrandit aussi les boutons, pour une tablette au mur. */
:host([size="small"]) .frame { zoom: .87; }
:host([size="large"]) .frame { zoom: 1.3; }
:host([density="compact"]) { --row: 36px; --gap: 3px; --head: 8px; --face: 36px; }
:host([density="airy"]) { --row: 60px; --gap: 12px; --head: 20px; }
/* Très compact : une ligne par tâche, par article ou par jour. */
:host([density="mini"]) { --row: 32px; --gap: 2px; --head: 6px; --face: 28px; }
:host([density="mini"]) .frame { font-size: 14px; }
:host([density="mini"]) header { gap: 8px; padding-inline: 12px; }
:host([density="mini"]) .badge { width: 28px; height: 28px; border-radius: 9px; font-size: 16px; }
:host([density="mini"]) .badge ha-icon { --mdc-icon-size: 18px; }
:host([density="mini"]) .heading { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 8px; }
:host([density="mini"]) h2 { font-size: 15px; }
:host([density="mini"]) .site, :host([density="mini"]) .plus { width: 32px; height: 32px; font-size: 18px; }
:host([density="mini"]) .bar { height: 3px; margin: 0 12px 4px; }
:host([density="mini"]) form { margin: 0 12px 6px; }
:host([density="mini"]) .add input { height: 36px; }
:host([density="mini"]) .add button { width: 36px; height: 36px; font-size: 20px; }
:host([density="mini"]) .wide { min-height: 34px; margin-bottom: 6px; }
:host([density="mini"]) h3 { padding: 4px 12px 0; font-size: 12px; }
:host([density="mini"]) .row { gap: 8px; padding-inline: 12px; }
:host([density="mini"]) .box { width: 18px; height: 18px; font-size: 11px; }
:host([density="mini"]) .text { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 8px; }
:host([density="mini"]) .details { flex: 1 1 70px; flex-wrap: nowrap; min-width: 0; gap: 8px; font-size: 12px; white-space: nowrap; }
:host([density="mini"]) .details .note { flex: 0 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
:host([density="mini"]) .row .avatar { width: 22px; height: 22px; font-size: 12px; }
:host([density="mini"]) .photo { width: 26px; height: 26px; border-radius: 7px; }
:host([density="mini"]) .pill { padding: 0 8px; font-size: 12px; }
:host([density="mini"]) .toggle { padding: 6px 12px; font-size: 12px; }
:host([density="mini"]) .message { padding: 4px 12px 8px; }
:host([density="mini"]) .members { gap: 0 12px; padding: 0 0 6px; }
:host([density="mini"]) .member { padding-bottom: 4px; border-width: 1px 0 0; border-radius: 0; }
:host([density="mini"]) .member header { padding: 4px 12px 0; }
:host([density="mini"]) .member .message { padding: 0 12px 4px 48px; text-align: start; font-size: 12px; }
:host([density="mini"]) .detail { padding: 0; }
:host([density="mini"]) .face { gap: 3px; min-width: 60px; padding: 6px 4px; font-size: 12px; }
:host([density="mini"]) .face .avatar { width: max(var(--face), 42px); height: max(var(--face), 42px); font-size: calc(max(var(--face), 42px) * .52); }
:host([density="mini"]) .count { top: -4px; right: -9px; min-width: 18px; height: 18px; padding: 0 5px; font-size: 11px; line-height: 18px; }
:host([density="mini"]) .body { padding-bottom: 6px; }
:host([density="mini"]) .day { padding: 4px 10px; }
:host([density="mini"]) .day h3 { padding: 0; }
:host([density="mini"]) .day .plus { margin: 0; }
:host([density="mini"]) .dish .name { padding: 3px 0; }
:host([density="mini"]) .dish a { width: 28px; height: 26px; }
:host([density="mini"]) .meal { gap: 6px; }
:host([density="mini"]) .meal .slot { width: 30px; padding-top: 3px; font-size: 12px; }
:host([density="mini"]) .day.hero .dish .name { font-size: 18px; }
:host([density="mini"]) .line { display: grid; grid-template-columns: 78px minmax(0, 1fr) 32px; column-gap: 6px; align-items: start; margin: 0; padding: 2px 12px; border-width: 1px 0 0; border-radius: 0; }
:host([density="mini"]) .line .top { display: contents; }
:host([density="mini"]) .line h3 { grid-area: 1 / 1; min-height: 32px; }
:host([density="mini"]) .line .plus { grid-area: 1 / 3; }
:host([density="mini"]) .line .meals { grid-area: 1 / 2; display: flex; flex-wrap: wrap; align-items: center; gap: 0 14px; min-height: 32px; }
:host([density="mini"]) .line .dishes { display: flex; flex-wrap: wrap; }
:host([density="mini"]) .line .dish + .dish::before { content: "·"; padding: 0 2px 0 6px; color: var(--secondary-text-color); }
:host([density="mini"]) .line.editing .dishes { display: block; }
:host([density="mini"]) .line.editing .meals { grid-area: 1 / 1 / auto / -1; padding-top: 32px; }
:host([density="mini"]) .line.editing .meal { width: 100%; }
:host([density="mini"]) .line > form { grid-column: 1 / -1; margin: 4px 0 6px; }
:host([density="mini"]) nav { padding: 0 8px 4px; }
:host([density="mini"]) .turn { width: 32px; height: 32px; }
:host([density="mini"]) .legend { gap: 4px; padding: 0 12px 6px; }
:host([density="mini"]) .legend button { min-height: 26px; padding: 0 9px; font-size: 12px; }
:host([density="mini"]) .date { gap: 8px; margin: 0 12px; }
:host([density="mini"]) .date .tile { display: flex; align-items: baseline; justify-content: center; gap: 3px; width: 82px; padding: 7px 0; white-space: nowrap; }
:host([density="mini"]) .date .tile span { font-size: 11px; }
:host([density="mini"]) .tile b { font-size: 14px; }
:host([density="mini"]) .date .plus { margin-top: 0; }
:host([density="mini"]) .none { padding: 7px 0; font-size: 12px; }
:host([density="mini"]) .event { gap: 8px; padding-block: 2px; }
:host([density="mini"]) .event .avatar { width: 22px; height: 22px; font-size: 12px; }
:host([density="mini"]) .event .details > span { flex: none; }
:host([density="mini"]) .event .details > span:first-child, :host([density="mini"]) .event .details > .where { flex: 0 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
:host([density="mini"]) .event .details > .where { flex-shrink: 1000; }
:host([density="mini"]) .event-form { margin: 4px 0 8px; }
:host([density="mini"]) .cell { min-height: 38px; }
:host([faces="small"]) { --face: 32px; }
:host([faces="normal"]) { --face: 48px; }
:host([faces="large"]) { --face: 76px; }
:host([transparent]) ha-card { background: none; border-color: transparent; box-shadow: none; backdrop-filter: none; }
.frame.bare { padding-top: 10px; }
.wide { display: flex; align-items: center; gap: 8px; width: calc(100% - 24px); min-height: 44px; margin: 0 12px 12px; padding: 0 16px; border-radius: 22px; background: var(--soft); color: var(--ink); font-weight: 600; }
/* Le nombre est un maximum : une colonne trop étroite serait illisible. */
.flow { column-gap: 0; }
.flow[data-columns="auto"] { columns: 260px; }
.flow[data-columns="2"] { columns: 2 200px; }
.flow[data-columns="3"] { columns: 3 200px; }
.flow .row { break-inside: avoid; }
.flow h3 { break-after: avoid; }
.members { container-type: inline-size; }
.members.rows { grid-template-columns: 1fr; }
@container (min-width: 560px) {
  .rows .member { display: grid; grid-template-columns: 240px 1fr; align-items: start; }
  .rows .member .tasks { padding-top: 6px; }
}
.faces { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; padding: 0 12px 12px; }
.face { display: grid; justify-items: center; gap: 6px; min-width: 76px; max-width: 120px; padding: 8px 6px; border-radius: 16px; font-size: 13px; text-align: center; overflow-wrap: anywhere; }
.face:hover, .face[aria-expanded="true"] { background: var(--soft); }
.face .who { position: relative; }
.count { position: absolute; top: -5px; right: -8px; min-width: 22px; height: 22px; padding: 0 6px; border-radius: 11px; background: var(--accent); color: var(--on-accent); font-size: 13px; font-weight: 700; line-height: 22px; text-align: center; }
.count.late { background: var(--error-color, #b91c1c); color: #fff; }
.detail { padding: 0 12px 12px; }
.week { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 136px), 1fr)); gap: 8px; padding: 0 12px 4px; }
.week .day { margin: 0; }
.week .day.editing { grid-column: 1 / -1; }
.week .meal { display: block; }
.week .meal .slot { width: auto; }
.day.past { opacity: .6; }
.day.hero { padding: 16px; }
.day.hero h3 { font-size: 20px; }
.day.hero .meal .slot { width: 52px; padding-top: 9px; font-size: 16px; }
.day.hero .dish .name { font-size: 24px; font-weight: 600; line-height: 1.25; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
`;

/** Verre dépoli quand le thème n'en donne pas une version utilisable telle quelle. */
const GLASS = `
ha-card { background: color-mix(in srgb, var(--ha-card-background, var(--card-background-color, #fff)) 50%, transparent);
  -webkit-backdrop-filter: blur(14px) saturate(1.4); backdrop-filter: blur(14px) saturate(1.4); border-color: rgba(255, 255, 255, .3); }
:host([dark]) ha-card { border-color: rgba(255, 255, 255, .12); }
`;

/* ---------------------------------------------------------------- Base commune */

class FoyerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.wanted = new Map();
    this.lingering = new Map();
    this.expanded = new Set();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    if (previous && (previous.themes !== hass.themes || previous.selectedTheme !== hass.selectedTheme)) this.dressSoon();
    if (previous?.connection !== hass.connection) this.connect();
    if (language(previous) !== language(hass) || !previous) this.rebuild();
  }

  connectedCallback() {
    this.dressSoon();
    this.connect();
    // « Aujourd'hui » change à minuit, même sur une tablette toujours allumée.
    this.clock = setInterval(() => this.today !== todayIn(this._hass) && this.render(), 30_000);
  }

  disconnectedCallback() {
    this.stop?.();
    this.stop = null;
    clearInterval(this.clock);
  }

  connect() {
    if (!this.isConnected || !this._hass) return;
    this.stop?.();
    this.store = Store.of(this._hass.connection);
    this.stop = this.store.listen(() => this.render());
    this.render();
  }

  get t() {
    return TEXTS[language(this._hass)];
  }

  rebuild() {
    if (!this.config || !this._hass) return;
    this.card = el("div", { class: `frame${this.config.show_header === false ? " bare" : ""}` });
    if (this.shell) {
      this.shell.querySelector(":scope > .frame").replaceWith(this.card);
    } else {
      // Gardé ensuite : card-mod y accroche les styles du thème une seule fois.
      this.shell = el("ha-card", {}, this.card);
      this.glass = el("style");
      this.shadowRoot.replaceChildren(el("style", {}, STYLE), this.glass, this.shell);
    }
    this.dress();
    this.build();
    this.render();
  }

  render() {
    if (!this.card || !this.store) return;
    this.today = todayIn(this._hass);
    // La liste est redessinée : l'élément choisi au clavier le reste.
    const active = this.shadowRoot.activeElement;
    const focused = active?.dataset?.key;
    this.draw(this.store.entities);
    if (active?.isConnected && active !== this.shadowRoot.activeElement) active.focus();
    if (focused) this.shadowRoot.querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
  }

  /** Home Assistant pose parfois le thème de la page juste après la carte : on regarde de nouveau. */
  dressSoon() {
    this.dress();
    requestAnimationFrame(() => this.dress());
  }

  /** Taille, espacement, fond, thème et couleur choisis dans les réglages de la carte. */
  dress() {
    if (!this.config || !this.card || !this._hass) return;
    const { text_size: size, density, avatar_size: faces, transparent, color, theme } = this.config;
    for (const [name, value] of Object.entries({ size, density, faces })) {
      value ? this.setAttribute(name, value) : this.removeAttribute(name);
    }
    this.toggleAttribute("transparent", transparent === true);
    this.wear(theme);
    this.frost();

    // Un thème sombre peut ne concerner que cette page ou cette carte : le texte clair le trahit.
    const text = this.measure("var(--primary-text-color)");
    this.toggleAttribute("dark", text === null ? Boolean(this._hass.themes?.darkMode) : text > 0.4);

    const chosen = cssColor(color);
    const themed = this.config.theme_colors !== false;
    const accent = chosen ?? (themed ? "var(--primary-color)" : null);
    const card = this.card.parentElement;
    if (!accent) {
      ["--accent", "--ink"].forEach((name) => this.style.removeProperty(name));
      card.style.removeProperty("--on-accent");
      return;
    }
    this.style.setProperty("--accent", accent);
    // Écrite en texte, une couleur claire serait illisible : elle tire vers celle du texte.
    this.style.setProperty("--ink", "color-mix(in srgb, var(--accent) 60%, var(--primary-text-color))");
    const light = this.measure("var(--accent)");
    const readable = chosen ? light !== null && (light > 0.3 ? "#111" : "#fff") : "var(--text-primary-color, #fff)";
    readable ? card.style.setProperty("--on-accent", readable) : card.style.removeProperty("--on-accent");
  }

  /**
   * Les thèmes en verre dépoli confient cet effet à card-mod, dans « card-mod-card », hors des
   * couleurs du thème. On pose donc ce style ici ; à défaut (modèle à calculer), un équivalent.
   */
  frost() {
    const { glass = "auto", transparent, theme } = this.config;
    if (transparent === true || glass === "never") return this.frostWith("");
    const { themes, theme: current } = this._hass.themes ?? {};
    const name = theme || getComputedStyle(this).getPropertyValue("--card-mod-theme").trim().replace(/^["']|["']$/g, "") || this._hass.selectedTheme?.theme || current;
    const values = themes?.[name] ?? {};
    const isGlass = /glass/i.test(name ?? "") || Object.values({ ...values, ...values.modes?.light, ...values.modes?.dark }).some((value) => /backdrop-filter/.test(value));
    if (!isGlass) return this.frostWith(glass === "always" ? GLASS : "");
    const css = values["card-mod-card"];
    this.frostWith(typeof css === "string" && !/{[{%#]/.test(css) ? css : GLASS);
    const visible = [null, "::before", "::after"].some((part) => (getComputedStyle(this.shell, part).backdropFilter ?? "none") !== "none");
    if (this.isConnected && !visible) this.frostWith(GLASS);
  }

  frostWith(css) {
    if (this.glass.textContent !== css) this.glass.textContent = css;
  }

  measure(color) {
    const probe = el("i", { style: `color: ${color}` });
    this.card.parentElement.append(probe);
    const light = luminance(getComputedStyle(probe).color);
    probe.remove();
    return light;
  }

  /** Pose sur la carte les variables d'un thème installé ; sans lui, celles de la page s'appliquent. */
  wear(name) {
    const { themes, darkMode } = this._hass.themes ?? {};
    const { modes, ...common } = themes?.[name] ?? {};
    const variables = { ...common, ...modes?.[darkMode ? "dark" : "light"] };
    (this.worn ?? []).forEach((key) => this.style.removeProperty(key));
    this.worn = Object.keys(variables).map((key) => `--${key}`);
    Object.entries(variables).forEach(([key, value]) => this.style.setProperty(`--${key}`, String(value)));
  }

  /** Ce qui se montre sauf demande contraire. */
  shows(what) {
    return this.config[`show_${what}`] !== false;
  }

  header(badge, title, summary, url, ...end) {
    if (!this.shows("header")) return [];
    const { t } = this;
    return [el(
      "header",
      {},
      this.config.icon ? el("span", { class: "badge", "aria-hidden": "true" }, el("ha-icon", { icon: this.config.icon })) : typeof badge === "string" ? el("span", { class: "badge", "aria-hidden": "true" }, badge) : badge,
      el("div", { class: "heading" }, el("h2", {}, this.config.title || title), this.shows("summary") && summary && el("div", { class: "sub" }, summary)),
      ...end,
      this.shows("link") && webUrl(url) && el("a", { class: "site", href: webUrl(url), target: "_blank", rel: "noopener noreferrer", title: t.openSite, "aria-label": t.openSite }, "↗"),
    )];
  }

  /** En retard ou à faire aujourd'hui, si la carte s'y limite. */
  isWanted(item) {
    return this.config.only_due !== true || Boolean(item.due && item.due <= this.today);
  }

  /** Bouton « + 3 de plus » ou « Réduire ». */
  more(key, hidden) {
    const expanded = this.expanded.has(key);
    const toggle = () => {
      expanded ? this.expanded.delete(key) : this.expanded.add(key);
      this.render();
    };
    return hidden > 0 && el("button", { type: "button", class: "toggle", "aria-expanded": String(expanded), "data-key": `more ${key}`, onclick: toggle }, expanded ? this.t.less : `+ ${hidden} ${this.t.more}`);
  }

  isDone(item) {
    return this.wanted.get(item.uid) ?? item.completed;
  }

  /** Coché depuis un instant : encore à sa place. */
  isSettled(item) {
    return this.isDone(item) && !this.lingering.has(item.uid);
  }

  async toggle(entityId, item) {
    const done = !this.isDone(item);
    this.wanted.set(item.uid, done);
    clearTimeout(this.lingering.get(item.uid));
    this.lingering.delete(item.uid);
    if (done) {
      this.lingering.set(item.uid, setTimeout(() => {
        this.lingering.delete(item.uid);
        this.render();
      }, LINGER));
    }
    this.render();
    try {
      await this._hass.callService("todo", "update_item", { item: item.uid, status: done ? "completed" : "needs_action" }, { entity_id: entityId }, false);
    } catch (error) {
      clearTimeout(this.lingering.get(item.uid));
      this.lingering.delete(item.uid);
      this.fail(error);
    }
    // Un second appui pendant l'envoi garde la main.
    if (this.wanted.get(item.uid) === done) this.wanted.delete(item.uid);
    this.render();
  }

  fail(error) {
    const message = error?.message ? `${this.t.failed} : ${error.message}` : this.t.failed;
    this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
  }

  taskRow(entityId, item, { showList = false, showAssignee = true, heading = null } = {}) {
    const { t } = this;
    const late = item.due && item.due < this.today && !this.isDone(item);
    const details = [
      this.shows("due") && item.due && heading !== "today" && el("span", { class: late ? "late" : "" }, dueLabel(item.due, this.today, t, language(this._hass))),
      item.priority === "high" && el("span", {}, `❗ ${t.high}`),
      item.recurrence && el("span", { title: t.repeats }, "🔁"),
      showList && el("span", {}, item.list),
      this.shows("description") && item.description && el("span", { class: "note" }, item.description),
    ].filter(Boolean);
    return this.row(entityId, item, details, showAssignee && this.shows("assignee") && item.assignee ? avatar(item.assignee) : null);
  }

  row(entityId, item, details, ...end) {
    return el(
      "button",
      { type: "button", class: "row", role: "checkbox", "aria-checked": String(this.isDone(item)), "data-key": `${entityId} ${item.uid}`, onclick: () => this.toggle(entityId, item) },
      el("span", { class: "box", "aria-hidden": "true" }, "✓"),
      el("span", { class: "text" }, el("span", { class: "name" }, item.name), details.length > 0 && el("span", { class: "details" }, details)),
      ...end,
    );
  }

  /** Listes de tâches où quelqu'un peut en recevoir une : celle des options d'abord, puis les plus partagées. */
  targets(personId) {
    return this.taskLists((list) => list.people.some((person) => person.id === personId));
  }

  taskLists(wanted) {
    return Object.entries(this.store.entities ?? {})
      .filter(([, list]) => list.kind === "tasks" && wanted(list))
      .sort(([, a], [, b]) => Number(b.default) - Number(a.default) || b.people.length - a.people.length || a.name.localeCompare(b.name))
      .map(([id, list]) => ({ id, name: list.name, people: list.people, items: list.items }));
  }

  /** Champ d'ajout. `person` : la tâche lui est confiée d'office ; `choose` : à quelqu'un de la liste, ou à personne. */
  form({ shopping = false, targets, choose = false, person = null, open = false, onadded = () => {} }) {
    const { t } = this;
    const label = shopping ? t.addItem : t.addTask;
    const name = el("input", { type: "text", maxlength: shopping ? 120 : 200, placeholder: label, "aria-label": label, autocomplete: "off", enterkeyhint: "done" });
    const due = el("input", { type: "date", title: t.due, "aria-label": t.due });
    // Sans date, la tâche ajoutée ne se verrait pas sur une carte limitée au jour.
    const resetDue = () => (due.value = this.config.only_due === true ? todayIn(this._hass) : "");
    resetDue();
    const into = el("select", { title: t.into, "aria-label": t.into }, targets.map((target) => el("option", { value: target.id }, target.name)));
    const button = el("button", { type: "submit", "aria-label": t.add, disabled: true }, "+");
    let assignee = person;
    const picks = el("div", { class: "picks" });
    const drawPicks = () => {
      const people = choose ? (targets.find((target) => target.id === into.value)?.people ?? []) : [];
      // Autre liste : la personne choisie n'y a peut-être pas accès.
      if (choose && !people.some((other) => other.id === assignee)) assignee = null;
      picks.replaceChildren(...(people.length < 2 ? [] : people).map((other) => {
        const label = `${t.assignTo} ${other.name}`;
        const pick = el("button", { type: "button", class: "pick", "aria-pressed": String(other.id === assignee), "aria-label": label, title: label, onclick: () => {
          assignee = assignee === other.id ? null : other.id;
          [...picks.children].forEach((each, index) => each.setAttribute("aria-pressed", String(people[index].id === assignee)));
        } }, avatar(other, "pickable"));
        return pick;
      }));
    };
    into.addEventListener("change", drawPicks);
    drawPicks();
    const extra = el("div", { class: "extra", hidden: !open }, due, targets.length > 1 && into, picks);
    name.addEventListener("input", () => {
      button.disabled = name.value.trim() === "";
      if (name.value !== "" && extra.hidden) {
        resetDue();
        extra.hidden = false;
      }
    });

    const submit = async (event) => {
      event.preventDefault();
      const text = name.value.trim();
      if (text === "" || button.disabled) return;
      button.disabled = true;
      try {
        if (shopping) {
          await this._hass.callService("todo", "add_item", { item: text }, { entity_id: targets[0].id }, false);
        } else {
          await this._hass.connection.sendMessagePromise({ type: "the_foyer/add_task", entity_id: into.value, name: text, ...(due.value && { due: due.value }), ...(assignee !== null && { assignee_id: assignee }) });
        }
        name.value = "";
        resetDue();
        assignee = person;
        drawPicks();
        extra.hidden = !open;
        onadded();
      } catch (error) {
        this.fail(error);
      }
      button.disabled = name.value.trim() === "";
    };
    return el("form", { onsubmit: submit }, el("div", { class: "add" }, name, button), !shopping && extra);
  }

  /** Pourquoi on ne peut pas ajouter, et où le régler. */
  help(text, url) {
    return el("p", { class: "help" }, text, " ", el("a", { href: webUrl(url), target: "_blank", rel: "noopener noreferrer" }, this.t.openSite));
  }

  notice(available) {
    return available ? [] : [el("p", { class: "notice", role: "status" }, this.t.offline)];
  }
}

/* ---------------------------------------------------------------- Carte « liste » */

class FoyerListCard extends FoyerCard {
  static async getConfigForm() {
    const { otherAisle } = pageTexts();
    const lists = Object.values((await pageEntities()) ?? {});
    const aisles = [...new Set(lists.flatMap((list) => list.aisles ?? []).map(({ name }) => name))];
    return form([
      { name: "entity", required: true, selector: { entity: { filter: { integration: "the_foyer", domain: "todo" } } } },
      flag("show_add"),
      flag("show_completed"),
      section("header", "mdi:page-layout-header", [TITLE, ICON, flag("show_header"), flag("show_summary"), flag("show_progress"), flag("show_link")]),
      section("style", "mdi:palette", STYLE_FIELDS()),
      section("arrange", "mdi:view-column", [choice("columns", "1"), choice("sort", "default"), flag("group")]),
      section("details", "mdi:eye", ["photo", "quantity", "description", "due", "assignee"].map((name) => flag(`show_${name}`))),
      section("filter", "mdi:filter", [
        flag("only_due", false),
        { name: "aisles", selector: { select: { multiple: true, custom_value: true, mode: "dropdown", options: [...aisles, otherAisle] } } },
        { name: "max_rows", selector: { number: { min: 1, max: 100, mode: "box" } } },
      ]),
    ]);
  }

  static getStubConfig(hass) {
    return { entity: ours(hass).find((id) => id.startsWith("todo.")) ?? "" };
  }

  setConfig(config) {
    this.config = config;
    this.rebuild();
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  build() {
    this.top = el("div");
    this.adding = el("div");
    this.body = el("div", { class: "body" });
    this.formKey = null;
    this.adds = false;
    this.card.append(this.top, this.adding, this.body);
  }

  draw(entities) {
    const { t } = this;
    let list = entities?.[this.config.entity];
    if (!list) {
      this.top.replaceChildren();
      this.adding.replaceChildren();
      this.formKey = null;
      this.body.replaceChildren(el("p", { class: "message", style: "padding-top:20px" }, !this.config.entity ? t.choose : entities ? t.missing : t.loading));
      return;
    }

    this.setAttribute("kind", list.kind);
    const shopping = list.kind === "shopping";
    list = { ...list, items: this.wantedItems(list) };
    const open = list.items.filter((item) => !this.isDone(item));
    const late = shopping ? 0 : open.filter((item) => item.due && item.due < this.today).length;
    const total = list.items.length;
    const nothing = this.config.only_due === true && !shopping ? t.freeToday : t.empty;
    const summary = total === 0 ? "" : open.length === 0 ? (shopping ? t.allBought : t.allDone) : `${open.length} ${shopping ? t.tobuy : t.todo}`;

    // Très compact : le champ d'ajout attend derrière un « + », s'il y a un en-tête pour le porter.
    const folded = this.config.density === "mini" && this.shows("add") && this.shows("header");
    const label = shopping ? t.addItem.replace("…", "") : t.addAny;
    this.adding.hidden = folded && !this.adds;

    this.top.replaceChildren(
      ...this.header(
        list.kind === "person" ? avatar(list, "big") : (list.icon ?? "🏡"),
        list.name,
        summary && [summary, late > 0 && el("span", { class: "late" }, ` · ${late} ${t.late.toLowerCase()}`)].filter(Boolean),
        list.url,
        folded && el("button", { type: "button", class: "plus", title: label, "aria-label": label, "aria-expanded": String(this.adds), "data-key": "add form", onclick: () => {
          this.adds = !this.adds;
          this.render();
          if (this.adds) this.adding.querySelector("input")?.focus();
        } }, "+"),
      ),
      ...(shopping && total > 0 && this.shows("progress") ? [el("div", { class: "bar" }, el("i", { style: `width:${Math.round((100 * (total - open.length)) / total)}%` }))] : []),
      ...this.notice(list.available),
    );
    this.drawForm(list);
    this.body.replaceChildren(...this.groups(list), ...this.done(list));
    if (total === 0) this.body.append(el("p", { class: "message" }, nothing));
  }

  /** Éléments que les filtres de la carte laissent passer. */
  wantedItems(list) {
    if (list.kind !== "shopping") return list.items.filter((item) => this.isWanted(item));
    const wanted = (this.config.aisles ?? []).map(plain);
    if (wanted.length === 0) return list.items;
    const names = new Map(list.aisles.map(({ id, name }) => [id, name]));
    // Les deux langues : la carte a pu être réglée par quelqu'un d'autre.
    const others = Object.values(TEXTS).map(({ otherAisle }) => plain(otherAisle));
    return list.items.filter(({ aisle_id: id }) => (names.has(id) ? wanted.includes(plain(names.get(id))) : others.some((name) => wanted.includes(name))));
  }

  /** Éléments à prendre ou à faire, dans l'ordre, les groupes et la limite choisis. */
  groups(list) {
    const shopping = list.kind === "shopping";
    const { sort } = this.config;
    let items = list.items.filter((item) => !this.isSettled(item));
    if (sort === "name") items.sort((a, b) => a.name.localeCompare(b.name, language(this._hass)));
    else if (sort === "recent") items.sort((a, b) => Number(b.uid) - Number(a.uid));
    else if (!shopping) items.sort(byDate);

    let groups = this.config.group === false ? [{ items }] : shopping ? this.aisles(list, items) : this.dates(items);
    const hidden = items.length - (this.config.max_rows ?? Infinity);
    if (hidden > 0 && !this.expanded.has("rows")) {
      let left = this.config.max_rows;
      groups = groups.map((group) => {
        const shown = group.items.slice(0, left);
        left -= shown.length;
        return { ...group, items: shown };
      });
    }
    const rows = groups.filter(({ items }) => items.length > 0).flatMap(({ title, late, icon, key, items }) => [
      title && el("h3", { class: late ? "late" : "" }, icon && el("span", { "aria-hidden": "true" }, icon), title),
      ...items.map((item) => (shopping ? this.product(item) : this.task(list, item, key))),
    ]).filter(Boolean);
    return [el("div", { class: "flow", "data-columns": String(this.config.columns ?? 1) }, rows), this.more("rows", hidden)].filter(Boolean);
  }

  aisles(list, items) {
    const known = new Set(list.aisles.map((aisle) => aisle.id));
    return [...list.aisles, { id: null, name: this.t.otherAisle, icon: "🏷️" }].map(({ id, name, icon }) => ({
      title: name,
      icon,
      items: items.filter((item) => (known.has(item.aisle_id) ? item.aisle_id : null) === id),
    }));
  }

  product(item) {
    return this.row(
      this.config.entity,
      item,
      this.shows("description") && item.description ? [el("span", { class: "note" }, item.description)] : [],
      this.shows("quantity") && item.quantity && el("span", { class: "pill" }, item.quantity),
      this.shows("photo") && webUrl(item.image) && el("img", { class: "photo", src: item.image, alt: "", loading: "lazy" }),
    );
  }

  dates(items) {
    const { today } = this;
    const groupOf = ({ due }) => (!due ? "none" : due < today ? "late" : due === today ? "today" : "later");
    return ["late", "today", "later", "none"].map((key) => ({ key, title: this.t[key], late: key === "late", items: items.filter((item) => groupOf(item) === key) }));
  }

  task(list, item, heading) {
    const person = list.kind === "person";
    return this.taskRow(this.config.entity, item, { showList: person, showAssignee: !person, heading });
  }

  done(list) {
    const items = list.items.filter((item) => this.isSettled(item)).sort(byCompletion);
    if (items.length === 0 || this.config.show_completed === false) return [];
    const shown = this.expanded.has("done");
    const toggle = () => {
      shown ? this.expanded.delete("done") : this.expanded.add("done");
      this.render();
    };
    return [
      el("button", { type: "button", class: "toggle", "aria-expanded": String(shown), "data-key": "done", onclick: toggle }, `${shown ? "▾" : "▸"} ${list.kind === "shopping" ? this.t.bought : this.t.done} (${items.length})`),
      ...(shown ? items.map((item) => (list.kind === "shopping" ? this.product(item) : this.task(list, item))) : []),
    ];
  }

  /** Redessiné seulement si les choix changent : la saisie en cours n'est jamais perdue. */
  drawForm(list) {
    const shopping = list.kind === "shopping";
    const targets = list.kind === "person" ? this.targets(list.id) : [{ id: this.config.entity, name: list.name, people: list.people }];
    const key = JSON.stringify([this.config.show_add !== false, list.kind, targets.map(({ id, name, people }) => [id, name, people])]);
    if (key === this.formKey) return;
    this.formKey = key;
    this.adding.replaceChildren();
    if (this.config.show_add === false) return;
    if (targets.length === 0) return this.adding.append(this.help(this.t.noList, list.url));
    this.adding.append(this.form({ shopping, targets, choose: list.kind === "tasks", person: list.kind === "person" ? list.id : null }));
  }
}

/* ---------------------------------------------------------------- Carte « famille » */

/** Champ d'ajout en haut de la carte, sans personne d'office. */
const ANYONE = "anyone";

class FoyerFamilyCard extends FoyerCard {
  static getConfigForm() {
    return form([
      choice("layout", "columns", pageTexts().familyLayout),
      flag("show_add"),
      section("header", "mdi:page-layout-header", [TITLE, ICON, flag("show_header")]),
      section("style", "mdi:palette", [...STYLE_FIELDS(), choice("avatar_size", "normal")]),
      section("people", "mdi:account-group", [
        { name: "entities", selector: { entity: { multiple: true, reorder: true, filter: { integration: "the_foyer", domain: "todo" } } } },
        flag("hide_empty", false),
        flag("show_unassigned"),
      ]),
      section("tasks", "mdi:checkbox-marked-circle-outline", [
        { name: "max_items", default: 4, selector: { number: { min: 1, max: 20, mode: "box" } } },
        flag("only_due", false),
        flag("show_due"),
        flag("show_description"),
      ]),
    ]);
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this.config = config;
    this.rebuild();
  }

  getCardSize() {
    return 5;
  }

  getGridOptions() {
    return { columns: "full", min_columns: 6 };
  }

  build() {
    this.body = el("div");
    /** Champs ouverts, gardés d'un dessin à l'autre avec leur saisie. */
    this.forms = new Map();
    /** Personne ouverte dans le résumé. */
    this.picked = null;
    this.card.append(this.body);
  }

  draw(entities) {
    const { t } = this;
    const chosen = this.config.entities?.length ? this.config.entities : Object.keys(entities ?? {});
    const members = chosen.filter((id) => entities?.[id]?.kind === "person");
    const waiting = ({ items }) => items.some((item) => !this.isSettled(item) && this.isWanted(item));
    // Un champ d'ajout ouvert reste à l'écran.
    const shown = this.config.hide_empty ? members.filter((id) => waiting(entities[id]) || this.forms.has(id)) : members;
    const everyone = { name: t.unassigned, avatar: { text: "🙌" }, items: this.unassigned() };
    const people = [...shown.map((id) => [id, entities[id]]), ...(waiting(everyone) ? [["unassigned", everyone]] : [])];
    const adding = this.forms.get(ANYONE);
    const add = (wide) => entities && this.plus(ANYONE, t.addAny, () => this.anyone(members.map((id) => entities[id])), wide);
    const bare = !this.shows("header") && add(true);
    this.body.replaceChildren(
      ...this.header("🏡", t.family, null, null, add(false)),
      ...(bare ? [bare] : []),
      ...(adding ? [adding] : []),
      ...this.notice(members.every((id) => entities[id].available)),
      ...(people.length === 0 ? [el("p", { class: "message" }, !entities ? t.loading : members.length === 0 ? t.empty : t.nothing)]
        : this.config.layout === "summary" ? this.faces(people)
          : [el("div", { class: `members${this.config.layout === "rows" ? " rows" : ""}` }, people.map(([id, person]) => this.member(id, person)))]),
    );
  }

  /** L'image de chacun et son nombre de tâches ; un appui montre les siennes. */
  faces(people) {
    const picked = people.find(([id]) => id === this.picked);
    return [
      el("div", { class: "faces" }, people.map(([id, person]) => {
        const open = person.items.filter((item) => !this.isDone(item) && this.isWanted(item));
        const late = open.some((item) => item.due && item.due < this.today);
        return el("button", { type: "button", class: "face", "aria-expanded": String(id === this.picked), "aria-label": `${person.name} : ${open.length} ${this.t.todo}${late ? `, ${this.t.late.toLowerCase()}` : ""}`, "data-key": `face ${id}`, onclick: () => {
          this.picked = id === this.picked ? null : id;
          this.render();
        } }, el("span", { class: "who" }, avatar(person, "big"), open.length > 0 && el("span", { class: `count${late ? " late" : ""}` }, String(open.length))), el("span", {}, person.name));
      })),
      ...(picked ? [el("div", { class: "detail" }, this.member(...picked))] : []),
    ];
  }

  /** Listes de la famille : celles d'une seule personne ne s'affichent pas ici, sauf s'il n'y a qu'elles. */
  common() {
    const shared = this.taskLists((list) => list.default || list.people.length > 1);
    return shared.length > 0 ? shared : this.taskLists(() => true);
  }

  unassigned() {
    if (this.config.show_unassigned === false) return [];
    return this.common().flatMap((list) => list.items.filter((item) => !item.assignee).map((item) => ({ ...item, entity: list.id })));
  }

  /** Champ d'une tâche confiée à quelqu'un ou à personne. */
  anyone(members) {
    const targets = this.common();
    return targets.length === 0 ? this.help(this.t.noTaskList, members[0]?.url) : this.form({ targets, choose: true, open: true, onadded: () => this.closeForm(ANYONE) });
  }

  someone(entityId, person) {
    const targets = this.targets(person.id);
    return targets.length === 0 ? this.help(this.t.noList, person.url) : this.form({ targets, person: person.id, open: true, onadded: () => this.closeForm(entityId) });
  }

  closeForm(key) {
    this.forms.delete(key);
    this.render();
  }

  /** Bouton qui ouvre ou ferme un champ d'ajout. */
  plus(key, label, open, wide = false) {
    if (!this.shows("add")) return null;
    const toggle = () => {
      if (!this.forms.delete(key)) this.forms.set(key, open());
      this.render();
      this.forms.get(key)?.querySelector("input")?.focus();
    };
    return el("button", { type: "button", class: wide ? "wide" : "plus", title: label, "aria-label": label, "aria-expanded": String(this.forms.has(key)), "data-key": `add ${key}`, onclick: toggle }, wide ? `+ ${label}` : "+");
  }

  member(entityId, person) {
    const { t, today } = this;
    const tasks = person.items.filter((item) => !this.isSettled(item) && this.isWanted(item)).sort(byDate);
    const open = tasks.filter((item) => !this.isDone(item));
    const late = open.filter((item) => item.due && item.due < today).length;
    const now = open.filter((item) => item.due === today).length;
    const max = this.config.max_items ?? 4;
    const expanded = this.expanded.has(entityId);
    const summary = [
      late > 0 && el("span", { class: "late" }, `${late} ${t.late.toLowerCase()}`),
      now > 0 && `${now} ${t.today.toLowerCase()}`,
      late + now === 0 && open.length > 0 && `${open.length} ${t.todo}`,
    ].filter(Boolean).flatMap((part, index) => (index > 0 ? [" · ", part] : [part]));

    const adding = this.forms.get(entityId);

    return el(
      "section",
      { class: "member" },
      el("header", {}, avatar(person, "big"), el("div", { class: "heading" }, el("h2", {}, person.name), el("div", { class: "sub" }, summary)), person.id && this.plus(entityId, `${t.addTo} ${person.name}`, () => this.someone(entityId, person))),
      el(
        "div",
        { class: "tasks" },
        adding,
        tasks.length === 0 && el("p", { class: "message" }, this.config.only_due === true ? t.freeToday : t.free),
        (expanded ? tasks : tasks.slice(0, max)).map((item) => this.taskRow(item.entity ?? entityId, item, { showAssignee: false })),
        this.more(entityId, tasks.length - max),
      ),
    );
  }
}

/* ---------------------------------------------------------------- Carte « menu » */

class FoyerMenuCard extends FoyerCard {
  static getConfigForm() {
    return form([
      choice("layout", "list", pageTexts().menuLayout),
      flag("editable"),
      section("days", "mdi:calendar-range", [
        { name: "days", default: 7, selector: { number: { min: 1, max: 14, mode: "box" } } },
        choice("start", "today"),
        choice("slots", "both"),
        flag("hide_empty_days", false),
      ]),
      section("header", "mdi:page-layout-header", [TITLE, ICON, flag("show_header"), flag("show_link")]),
      section("style", "mdi:palette", STYLE_FIELDS()),
      { name: "menu", selector: { entity: { filter: { integration: "the_foyer", domain: "calendar" } } } },
    ]);
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this.config = config;
    this.rebuild();
  }

  getCardSize() {
    return 5;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  build() {
    this.setAttribute("kind", "menu");
    this.body = el("div", { class: "body" });
    /** Formulaire ouvert, gardé d'un dessin à l'autre avec sa saisie. */
    this.editor = null;
    this.card.append(this.body);
  }

  draw(entities) {
    const { t, today } = this;
    const found = this.config.menu ? [this.config.menu, entities?.[this.config.menu]] : Object.entries(entities ?? {}).find(([, entity]) => entity.kind === "menu");
    const [entityId, menu] = found ?? [];
    if (menu?.kind !== "menu") {
      this.body.replaceChildren(...this.header("🍽️", t.menu), el("p", { class: "message" }, entities ? t.missingMenu : t.loading));
      return;
    }

    this.entityId = entityId;
    // Mise à jour installée sans redémarrage : ce fichier est neuf, mais l'intégration qui tourne est l'ancienne.
    const outdated = !menu.editable;
    this.editable = this.config.editable !== false && !outdated;
    const { layout, slots = "both", hide_empty_days: hideEmpty } = this.config;
    const count = this.config.days ?? 7;
    const monday = this.config.start === "monday" && layout !== "today";
    const first = monday ? dayAfter(today, -((new Date(today).getUTCDay() + 6) % 7)) : today;
    const planned = menu.meals.filter(({ date }) => date >= first && daysBetween(first, date) < count);
    const meals = planned.filter(({ slot }) => slots === "both" || slot === slots);
    // Plat retiré ailleurs, ou jour passé, pendant qu'on le modifiait.
    const { editor } = this;
    if (editor && !editor.anyDay && !(editor.meal ? meals.some(({ id }) => id === editor.meal) : editor.date >= first)) this.editor = null;

    // Pour préparer le menu, chaque jour a sa place ; pour le lire, aujourd'hui et les jours prévus suffisent.
    const all = Array.from({ length: count }, (_, index) => dayAfter(first, index));
    const filled = new Set(meals.map(({ date }) => date));
    if (this.editor && !this.editor.anyDay) filled.add(this.editor.date);
    const every = this.editable || monday || layout === "week";
    const days = all.filter((date) => filled.has(date) || (!hideEmpty && (every || (date === today && meals.length > 0))));
    // Les jours vides sont masqués, leur « + » aussi : celui-ci ajoute n'importe quel jour.
    const addAnyDay = this.editable && hideEmpty;
    const open = Boolean(this.editor?.anyDay);
    const add = (wide) => addAnyDay && el("button", { type: "button", class: wide ? "wide" : "plus", title: t.addMeal, "aria-label": t.addMeal, "aria-expanded": String(open), "data-key": "add any", onclick: () => (open ? this.close() : this.edit({ date: today, slot: this.freeSlot(meals.filter(({ date }) => date === today)), anyDay: true })) }, wide ? `+ ${t.addMeal}` : "+");
    const bare = !this.shows("header") && add(true);
    const tiles = days.map((date) => this.day(date, meals.filter((meal) => meal.date === date)));
    this.body.replaceChildren(
      ...this.header("🍽️", t.menu, null, menu.url, add(false)),
      ...(bare ? [bare] : []),
      ...this.notice(menu.available),
      ...(outdated ? [el("p", { class: "message" }, t.restart)] : []),
      ...(open ? [el("div", { class: "day" }, this.editor.node)] : []),
      ...(layout === "week" ? [el("div", { class: "week" }, tiles)] : tiles),
      ...(days.length === 0 ? [el("p", { class: "message" }, t.noMenu)] : []),
    );
  }

  /** « lundi » aussi pour un jour passé de la semaine affichée. */
  dayLabel(date) {
    const { t, today } = this;
    const days = daysBetween(today, date);
    const lang = language(this._hass);
    const label = days < 0 && days > -7 ? new Intl.DateTimeFormat(lang, { timeZone: "UTC", weekday: "long" }).format(new Date(date)) : dueLabel(date, today, t, lang);
    return label.charAt(0).toUpperCase() + label.slice(1);
  }

  day(date, meals) {
    const { t, today } = this;
    const label = this.dayLabel(date);
    const adding = this.editor && !this.editor.anyDay && !this.editor.meal && this.editor.date === date;
    const editing = adding || meals.some(({ id }) => this.editor?.meal === id);
    const add = `${t.addMeal} (${label})`;
    const classes = ["day", date === today && "now", date < today && "past", date === today && this.config.layout === "today" && "hero", editing && "editing"];
    if (this.config.layout !== "week" && !classes.includes("hero")) classes.push("line");
    return el(
      "section",
      { class: classes.filter(Boolean).join(" ") },
      el(
        "div",
        { class: "top" },
        el("h3", {}, label),
        this.editable && el("button", { type: "button", class: "plus", title: add, "aria-label": add, "aria-expanded": String(Boolean(adding)), "data-key": `add ${date}`, onclick: () => (adding ? this.close() : this.edit({ date, slot: this.freeSlot(meals) })) }, "+"),
      ),
      el(
        "div",
        { class: "meals" },
        meals.length === 0 && !this.editable && el("div", { class: "sub" }, t.noMeal),
        ["lunch", "dinner"].map((slot) => {
          const dishes = meals.filter((meal) => meal.slot === slot);
          return dishes.length > 0 && el("div", { class: "meal" }, el("span", { class: "slot" }, t[slot]), el("div", { class: "dishes" }, dishes.map((dish) => this.dish(dish))));
        }),
      ),
      adding && this.editor.node,
    );
  }

  /** Le repas que montre la carte ; sinon le soir, sauf s'il est déjà prévu et pas le midi. */
  freeSlot(meals) {
    if (["lunch", "dinner"].includes(this.config.slots)) return this.config.slots;
    const has = (slot) => meals.some((meal) => meal.slot === slot);
    return has("dinner") && !has("lunch") ? "lunch" : "dinner";
  }

  dish(meal) {
    if (this.editor && this.editor.meal === meal.id) return this.editor.node;
    const { t } = this;
    return el(
      "div",
      { class: "dish" },
      this.editable
        ? el("button", { type: "button", class: "name", title: t.editMeal, "data-key": `meal ${meal.id}`, onclick: () => this.edit(meal) }, meal.name)
        : el("span", { class: "name" }, meal.name),
      webUrl(meal.url) && el("a", { href: meal.url, target: "_blank", rel: "noopener noreferrer", title: t.recipe, "aria-label": `${t.recipe} : ${meal.name}` }, "📖"),
    );
  }

  close() {
    this.editor = null;
    this.render();
  }

  /** Ouvre le formulaire d'un plat ; sans `id`, c'est un ajout. */
  edit(meal) {
    this.editor = { meal: meal.id, date: meal.date, anyDay: meal.anyDay, node: this.mealForm(meal) };
    this.render();
    this.editor?.node.querySelector("input").focus();
    this.loadRecipes();
  }

  /** Noms proposés pendant la saisie. Sans eux, un libellé s'écrit quand même. */
  async loadRecipes() {
    try {
      this.recipes = (await this._hass.connection.sendMessagePromise({ type: "the_foyer/recipes", entity_id: this.entityId })).names;
    } catch {
      this.recipes ??= [];
    }
  }

  suggestions(text) {
    const wanted = plain(text.trim());
    if (wanted === "") return [];
    const start = [];
    const inside = [];
    for (const name of this.recipes ?? []) {
      const known = plain(name);
      if (known === wanted) return [];
      if (known.startsWith(wanted)) start.push(name);
      else if (known.includes(wanted)) inside.push(name);
    }
    return [...start, ...inside].slice(0, 5);
  }

  mealForm(meal) {
    const { t } = this;
    const entityId = this.entityId;
    let { slot } = meal;
    const name = el("input", { type: "text", maxlength: 120, value: meal.name ?? "", placeholder: t.what, "aria-label": t.what, autocomplete: "off", enterkeyhint: "done" });
    const date = el("input", { type: "date", value: meal.date, required: true, title: t.day, "aria-label": t.day });
    const names = el("div", { class: "names" });
    const save = el("button", { type: "submit", class: "main", disabled: !meal.id }, meal.id ? t.save : t.add);
    const slots = ["lunch", "dinner"].map((key) => el("button", { type: "button", "aria-pressed": String(key === slot), onclick: () => {
      slot = key;
      slots.forEach((button, index) => button.setAttribute("aria-pressed", String(["lunch", "dinner"][index] === slot)));
    } }, t[key]));
    const typed = () => {
      save.disabled = name.value.trim() === "";
      names.replaceChildren(...this.suggestions(name.value).map((suggestion) => el("button", { type: "button", onclick: () => {
        name.value = suggestion;
        typed();
        name.focus();
      } }, suggestion)));
    };
    name.addEventListener("input", typed);

    const send = async (message) => {
      if (save.disabled) return;
      save.disabled = true;
      try {
        await this._hass.connection.sendMessagePromise({ entity_id: entityId, ...(meal.id && { meal_id: meal.id }), ...message });
        this.close();
      } catch (error) {
        this.fail(error);
        save.disabled = false;
      }
    };
    const submit = (event) => {
      event.preventDefault();
      if (name.value.trim() !== "" && date.value) send({ type: "the_foyer/save_meal", date: date.value, slot, name: name.value.trim() });
    };
    return el(
      "form",
      { onsubmit: submit, onkeydown: (event) => event.key === "Escape" && this.close() },
      name,
      names,
      el("div", { class: "extra" }, el("div", { class: "slots", role: "group" }, slots), (meal.id || meal.anyDay) && date),
      el(
        "div",
        { class: "actions" },
        save,
        meal.id && el("button", { type: "button", class: "danger", onclick: () => {
          save.disabled = false;
          send({ type: "the_foyer/delete_meal" });
        } }, t.remove),
        el("button", { type: "button", onclick: () => this.close() }, t.cancel),
      ),
    );
  }
}

/* ---------------------------------------------------------------- Carte « agenda » */

const clockIn = (hass) => new Date().toLocaleString("sv-SE", { timeZone: hass?.config?.time_zone }).slice(0, 16).replace(" ", "T");

const mondayOf = (day) => dayAfter(day, -((new Date(day).getUTCDay() + 6) % 7));

const monthAfter = (day, count) => {
  const date = new Date(`${day.slice(0, 7)}-01`);
  date.setUTCMonth(date.getUTCMonth() + count);
  return date.toISOString().slice(0, 10);
};

/** Dernier jour occupé. La fin n'est pas comprise : un événement qui finit à minuit s'arrête la veille. */
const lastDay = ({ start, end, all_day: allDay }) => {
  const day = end.slice(0, 10);
  return day > start.slice(0, 10) && (allDay || end.endsWith("T00:00")) ? dayAfter(day, -1) : day;
};

const eventKey = (event) => `${event.id} ${event.date}`;

const REPEATS = { "": null, day: "FREQ=DAILY", week: "FREQ=WEEKLY", fortnight: "FREQ=WEEKLY;INTERVAL=2", month: "FREQ=MONTHLY", year: "FREQ=YEARLY" };

class FoyerAgendaCard extends FoyerCard {
  static getConfigForm() {
    return form([
      choice("layout", "list", pageTexts().agendaLayout),
      { name: "calendars", selector: { entity: { multiple: true, reorder: true, filter: { integration: "the_foyer", domain: "calendar" } } } },
      flag("editable"),
      section("agendaDays", "mdi:calendar-range", [
        { name: "days", default: 7, selector: { number: { min: 1, max: 31, mode: "box" } } },
        choice("start", "today"),
        flag("hide_empty_days"),
        { name: "max_events", selector: { number: { min: 1, max: 50, mode: "box" } } },
      ]),
      section("details", "mdi:text-box-outline", [flag("show_end"), flag("show_location"), flag("show_description", false), flag("show_people")]),
      section("header", "mdi:page-layout-header", [TITLE, ICON, flag("show_header"), flag("show_navigation"), flag("show_legend"), flag("show_link")]),
      section("style", "mdi:palette", STYLE_FIELDS()),
    ]);
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this.config = config;
    this.rebuild();
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  connectedCallback() {
    super.connectedCallback();
    // Ce qui est passé s'estompe au fil de la journée.
    this.minute = setInterval(() => !this.panel && this.render(), 60_000);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    clearInterval(this.minute);
    clearTimeout(this.retry);
  }

  build() {
    this.setAttribute("kind", "agenda");
    this.body = el("div", { class: "body" });
    /** Semaines, mois ou périodes de décalage par rapport à aujourd'hui. */
    this.page = 0;
    this.picked = null;
    /** Détail, suppression ou formulaire ouvert, sous un événement, un jour ou l'en-tête. */
    this.panel = null;
    this.masked ??= new Set();
    this.card.append(this.body);
  }

  /** Premier jour affiché, et celui qui suit le dernier. */
  period() {
    const { today, page } = this;
    const { layout, start } = this.config;
    if (layout === "month") {
      this.month = monthAfter(today, page);
      const first = mondayOf(this.month);
      const end = monthAfter(this.month, 1);
      return [first, dayAfter(first, Math.ceil(daysBetween(first, end) / 7) * 7)];
    }
    const count = this.config.days ?? 7;
    const first = dayAfter(start === "monday" ? mondayOf(today) : today, page * count);
    return [first, dayAfter(first, count)];
  }

  /** Demande les événements de la période, une fois par changement. */
  async load(first, end, calendars) {
    const { connection } = this._hass;
    const key = `${first} ${end} ${calendars.map(([id, { revision }]) => `${id} ${revision}`).join()}`;
    if (key === this.loading || key === this.failed || (key === this.loaded && connection === this.source)) return;
    this.loading = key;
    clearTimeout(this.retry);
    try {
      const { events } = await connection.sendMessagePromise({ type: "the_foyer/events", start: first, end });
      if (this.loading !== key) return;
      Object.assign(this, { events, span: `${first} ${end}`, loaded: key, source: connection, failed: null });
    } catch {
      if (this.loading !== key) return;
      this.failed = key;
      this.retry = setTimeout(() => {
        this.failed = null;
        if (this.isConnected) this.render();
      }, 10_000);
    }
    this.loading = null;
    this.render();
  }

  draw(entities) {
    const { t, today } = this;
    const { layout, calendars: wanted } = this.config;
    const all = Object.entries(entities ?? {}).filter(([, entity]) => entity.kind === "agenda");
    const calendars = wanted?.length ? wanted.map((id) => all.find(([known]) => known === id)).filter(Boolean) : all;
    if (calendars.length === 0) {
      const outdated = entities && ours(this._hass).some((id) => id.startsWith("calendar.")) && all.length === 0;
      this.body.replaceChildren(...this.header("📅", t.agenda), el("p", { class: "message" }, !entities ? t.loading : outdated ? t.noAgenda : t.missingAgenda));
      return;
    }

    this.calendars = new Map(calendars);
    this.editable = this.config.editable !== false;
    this.now = clockIn(this._hass);
    const [first, end] = this.period();
    this.load(first, end, calendars);
    const ready = this.span === `${first} ${end}`;
    const events = (ready ? this.events : [])
      .map((event) => ({ ...event, last: lastDay(event), calendars: event.entities.filter((id) => this.calendars.has(id)) }))
      .filter((event) => event.calendars.some((id) => !this.masked.has(id)));
    const days = Array.from({ length: daysBetween(first, end) }, (_, index) => dayAfter(first, index));

    // Supprimé ailleurs, ou masqué, pendant qu'on le regardait.
    const { panel } = this;
    if (ready && panel && !panel.node && !events.some((event) => eventKey(event) === panel.key)) this.panel = null;
    if (this.picked && !days.includes(this.picked)) this.picked = null;

    const content = layout === "month" ? this.monthView(days, events) : layout === "week" ? this.weekView(days, events) : this.listView(days, events);
    const open = this.panel?.at === "top";
    const add = (wide) => this.editable && el("button", { type: "button", class: wide ? "wide" : "plus", title: t.addEvent, "aria-label": t.addEvent, "aria-expanded": String(open), "data-key": "add", onclick: () => (open ? this.close() : this.add(this.picked ?? (days.includes(today) ? today : layout === "month" ? this.month : first), "top")) }, wide ? `+ ${t.addEvent}` : "+");
    const bare = !this.shows("header") && add(true);
    this.body.replaceChildren(
      ...this.header("📅", t.agenda, null, calendars[0][1].url, add(false)),
      ...(bare ? [bare] : []),
      ...this.notice(calendars.every(([, { available }]) => available) && !(ready && this.failed)),
      ...(this.shows("navigation") ? [this.navigation(first, end)] : []),
      ...(this.shows("legend") && calendars.length > 1 ? [this.legend(calendars)] : []),
      ...(open ? [el("div", { class: "sheet" }, this.panel.node)] : []),
      ...(ready ? content : [el("p", { class: "message" }, this.failed ? t.unread : t.loading)]),
    );
  }

  navigation(first, end) {
    const { t } = this;
    const format = (options) => new Intl.DateTimeFormat(language(this._hass), { timeZone: "UTC", ...options });
    const label = this.config.layout === "month"
      ? format({ month: "long", year: "numeric" }).format(new Date(this.month))
      : format({ day: "numeric", month: "short" }).formatRange(new Date(first), new Date(dayAfter(end, -1)));
    const go = (page) => {
      this.page = page;
      this.picked = null;
      if (!this.panel?.node) this.panel = null;
      this.render();
    };
    const turn = (step, text, sign) => el("button", { type: "button", class: "turn", title: text, "aria-label": text, "data-key": `turn ${step}`, onclick: () => go(this.page + step) }, sign);
    return el("nav", {}, turn(-1, t.previous, "‹"), el("span", { class: "period", "aria-live": "polite" }, label), this.page !== 0 && el("button", { type: "button", class: "back", "data-key": "turn 0", onclick: () => go(0) }, t.today), turn(1, t.next, "›"));
  }

  /** Un appui sur un calendrier le masque, le temps de la visite. */
  legend(calendars) {
    return el("div", { class: "legend" }, calendars.map(([id, { name, color }]) => el("button", { type: "button", "aria-pressed": String(!this.masked.has(id)), "data-key": `legend ${id}`, onclick: () => {
      this.masked.has(id) ? this.masked.delete(id) : this.masked.add(id);
      this.render();
    } }, el("i", { style: `background: ${cssColor(color)}` }), name)));
  }

  on(day, events) {
    return events.filter((event) => event.start.slice(0, 10) <= day && event.last >= day)
      .sort((a, b) => Number(this.wholeDay(b, day)) - Number(this.wholeDay(a, day)) || a.start.localeCompare(b.start));
  }

  wholeDay(event, day) {
    return event.all_day || (event.start.slice(0, 10) < day && event.last > day);
  }

  listView(days, events) {
    const { t, today, panel } = this;
    const hideEmpty = this.config.hide_empty_days !== false;
    let left = this.expanded.has("events") ? Infinity : (this.config.max_events ?? Infinity);
    let more = 0;
    const seen = new Set();
    const sections = [];
    for (const day of days) {
      // Un événement de plusieurs jours n'est écrit qu'une fois.
      const found = this.on(day, events).filter((event) => !seen.has(eventKey(event)));
      found.forEach((event) => seen.add(eventKey(event)));
      const shown = found.slice(0, Math.max(0, left));
      left -= shown.length;
      more += found.length - shown.length;
      const cut = found.length > 0 && shown.length === 0;
      if (panel?.at !== day && !(panel?.node && panel.day === day) && (cut || (shown.length === 0 && hideEmpty && day !== today))) continue;
      const format = (options) => new Intl.DateTimeFormat(language(this._hass), { timeZone: "UTC", ...options }).format(new Date(day));
      sections.push(el(
        "section",
        { class: `date${day === today ? " now" : ""}${day < today ? " past" : ""}` },
        el("h3", { class: "tile", "aria-label": format({ weekday: "long", day: "numeric", month: "long" }) }, el("span", {}, format({ weekday: "short" })), el("b", {}, format({ day: "numeric" })), el("span", {}, format({ month: "short" }))),
        el("div", { class: "events" }, shown.map((event) => this.event(event, day)), shown.length === 0 && el("div", { class: "sub none" }, day === today ? t.nothingToday : t.noMeal)),
        this.dayPlus(day),
        this.panelOf(day, shown),
      ));
    }
    const hidden = this.expanded.has("events") ? events.length - (this.config.max_events ?? Infinity) : more;
    return [...sections, ...(sections.length === 0 ? [el("p", { class: "message" }, t.noEvents)] : []), this.more("events", hidden)].filter(Boolean);
  }

  weekView(days, events) {
    return [el("div", { class: "week" }, days.map((day) => this.daySection(day, this.on(day, events))))];
  }

  /** Ce qui est ouvert ce jour-là : un ajout, ou l'un de ces événements. */
  panelOf(day, events) {
    const { panel } = this;
    if (panel?.at === day) return panel.node;
    if (!panel?.key || panel.day !== day) return null;
    const event = events.find((one) => eventKey(one) === panel.key);
    return panel.node ?? (event ? this.details(event, day) : null);
  }

  daySection(day, events) {
    const { t, today } = this;
    const open = this.panelOf(day, events);
    return el(
      "section",
      { class: `day${day === today ? " now" : ""}${day < today ? " past" : ""}${open ? " editing" : ""}` },
      el("div", { class: "top" }, el("h3", {}, this.dayName(day)), this.dayPlus(day)),
      events.length === 0 && !open ? el("div", { class: "sub none" }, t.noMeal) : el("div", { class: "events" }, events.map((event) => this.event(event, day))),
      open,
    );
  }

  dayName(day) {
    const { t, today } = this;
    const near = { 0: t.today, 1: t.tomorrow }[daysBetween(today, day)];
    const label = near && this.config.layout !== "week" ? near : new Intl.DateTimeFormat(language(this._hass), { timeZone: "UTC", weekday: this.config.layout === "week" ? "short" : "long", day: "numeric", ...(this.config.layout !== "week" && { month: "long" }) }).format(new Date(day));
    return label.charAt(0).toUpperCase() + label.slice(1);
  }

  dayPlus(day) {
    if (!this.editable) return null;
    const open = this.panel?.at === day && !this.panel.key;
    const label = `${this.t.addEvent} (${new Intl.DateTimeFormat(language(this._hass), { timeZone: "UTC", weekday: "long", day: "numeric", month: "long" }).format(new Date(day))})`;
    return el("button", { type: "button", class: "plus", title: label, "aria-label": label, "aria-expanded": String(open), "data-key": `add ${day}`, onclick: () => (open ? this.close() : this.add(day, day)) }, "+");
  }

  monthView(days, events) {
    const { today } = this;
    const lang = language(this._hass);
    const picked = this.picked ?? (this.page === 0 ? today : this.month);
    const names = days.slice(0, 7).map((day) => el("span", { class: "weekday" }, new Intl.DateTimeFormat(lang, { timeZone: "UTC", weekday: "short" }).format(new Date(day))));
    const cells = days.map((day) => {
      const found = this.on(day, events);
      const classes = ["cell", day === today && "now", day === picked && "picked", day.slice(0, 7) !== this.month.slice(0, 7) && "other"].filter(Boolean).join(" ");
      const date = new Intl.DateTimeFormat(lang, { timeZone: "UTC", weekday: "long", day: "numeric", month: "long" }).format(new Date(day));
      return el(
        "button",
        { type: "button", class: classes, "aria-pressed": String(day === picked), "aria-label": `${date}, ${this.t.count(found.length)}`, "data-key": `day ${day}`, onclick: () => {
          this.picked = day;
          if (!this.panel?.node) this.panel = null;
          this.render();
        } },
        el("span", { class: "number" }, String(Number(day.slice(8)))),
        el("span", { class: "marks" }, found.slice(0, 3).map((event) => el("span", { class: "mark" }, this.stripe(event), el("span", {}, event.title))), found.length > 3 && el("span", { class: "mark extra-mark" }, `+${found.length - 3}`)),
      );
    });
    // Formulaire ouvert pour un autre jour : il reste visible, avec sa saisie.
    const { panel } = this;
    const moved = panel?.node && panel.at !== "top" && (panel.at ?? panel.day) !== picked;
    return [el("div", { class: "month" }, names, cells), moved && el("div", { class: "sheet" }, panel.node), this.daySection(picked, this.on(picked, events))].filter(Boolean);
  }

  /** Une couleur par calendrier. */
  stripe(event) {
    const colors = event.calendars.map((id) => cssColor(this.calendars.get(id).color) ?? "var(--accent)");
    const share = 100 / colors.length;
    return el("i", { class: "stripe", style: `background: ${colors.length === 1 ? colors[0] : `linear-gradient(${colors.map((color, index) => `${color} ${index * share}% ${(index + 1) * share}%`).join(", ")})`}` });
  }

  time(moment) {
    const lang = language(this._hass);
    const wanted = this._hass.locale?.time_format;
    return new Intl.DateTimeFormat(lang, { timeZone: "UTC", hour: "2-digit", minute: "2-digit", ...(wanted === "12" && { hourCycle: "h12" }), ...(wanted === "24" && { hourCycle: "h23" }) }).format(new Date(`${moment}Z`));
  }

  shortDate(day) {
    return new Intl.DateTimeFormat(language(this._hass), { timeZone: "UTC", weekday: "short", day: "numeric", month: "short" }).format(new Date(day));
  }

  /** Quand, vu de ce jour-là. */
  when(event, day) {
    const { t } = this;
    const first = event.start.slice(0, 10);
    const until = event.last > day && `${t.until} ${this.shortDate(event.last)}`;
    if (this.wholeDay(event, day)) return until || t.allDay;
    if (first < day) return `${t.untilTime} ${this.time(event.end)}`;
    if (until) return `${this.time(event.start)}, ${until}`;
    return event.end === event.start || !this.shows("end") ? this.time(event.start) : `${this.time(event.start)} – ${this.time(event.end)}`;
  }

  event(event, day) {
    const { t, panel, now } = this;
    const key = eventKey(event);
    const here = `${key} ${day}`;
    const open = panel?.key === key && panel.day === day;
    const past = event.all_day ? event.last < this.today : event.end < now || (event.end === event.start && event.start < now);
    const current = !event.all_day && event.start <= now && event.end > now;
    return el(
      "button",
      { type: "button", class: `event${past ? " past" : ""}`, "data-key": `event ${here}`, "aria-expanded": String(open), onclick: () => {
        if (open) return this.close();
        this.panel = { key, day, at: null };
        this.render();
        this.shadowRoot.querySelector(".card-details button")?.focus();
      } },
      this.stripe(event),
      el(
        "span",
        { class: "text" },
        el("span", { class: "name" }, event.title),
        el(
          "span",
          { class: "details" },
          el("span", { class: current ? "current" : "" }, current ? `${t.current} · ${this.when(event, day)}` : this.when(event, day)),
          event.repeats && el("span", { title: t.repeats }, "🔁"),
          this.shows("location") && event.location && el("span", { class: "where" }, `📍 ${event.location}`),
          this.config.show_description === true && event.description && el("span", { class: "note" }, event.description),
        ),
      ),
      this.shows("people") && el("span", { class: "people" }, event.calendars.slice(0, 4).map((id) => this.face(id))),
    );
  }

  face(id, size = "") {
    const calendar = this.calendars.get(id);
    const face = avatar(calendar, size);
    if (!calendar.avatar) face.setAttribute("style", `background: ${cssColor(calendar.color)}; color: #fff`);
    return face;
  }

  details(event, day) {
    const { t } = this;
    const scopes = event.repeats ? Object.entries(t.scopes) : [["all", t.confirmDelete]];
    const erase = async (scope) => {
      if (this.sending) return;
      this.sending = true;
      try {
        await this.send({ type: "the_foyer/delete_event", entity_ids: event.entities, event_id: event.id, date: event.date, scope });
        this.close();
      } catch (error) {
        this.fail(error);
      }
      this.sending = false;
    };
    const deleting = this.panel.deleting;
    const first = event.start.slice(0, 10);
    const whole = event.all_day
      ? (first === event.last ? `${this.shortDate(first)}, ${t.allDay.toLowerCase()}` : `${this.shortDate(first)} – ${this.shortDate(event.last)}`)
      : event.end === event.start ? `${this.shortDate(first)}, ${this.time(event.start)}`
        : first === event.end.slice(0, 10) ? `${this.shortDate(first)}, ${this.time(event.start)} – ${this.time(event.end)}`
          : `${this.shortDate(first)}, ${this.time(event.start)} – ${this.shortDate(event.end.slice(0, 10))}, ${this.time(event.end)}`;
    return el(
      "div",
      { class: "card-details", onkeydown: ({ key }) => key === "Escape" && this.close() },
      el("div", { class: "title" }, this.stripe(event), el("strong", {}, event.title)),
      el("div", {}, `🕒 ${whole}`, event.repeats && ` · 🔁 ${t.repeats}`),
      event.location && el("div", {}, "📍 ", el("a", { href: `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(event.location)}`, target: "_blank", rel: "noopener noreferrer" }, event.location)),
      el("div", { class: "who-for" }, event.calendars.map((id) => el("span", {}, this.face(id), this.calendars.get(id).name))),
      event.description && el("div", { class: "note" }, event.description),
      deleting && event.repeats && el("div", { class: "sub" }, t.deleteWhat),
      el(
        "div",
        { class: "actions" },
        this.editable && !deleting && el("button", { type: "button", class: "main", onclick: () => this.edit(event, day) }, t.editMeal),
        this.editable && !deleting && el("button", { type: "button", class: "danger", onclick: () => {
          this.panel.deleting = true;
          this.render();
          this.shadowRoot.querySelector(".card-details .danger")?.focus();
        } }, t.delete),
        deleting && scopes.map(([scope, label]) => el("button", { type: "button", class: "danger", onclick: () => erase(scope) }, label)),
        el("button", { type: "button", onclick: () => this.close() }, deleting ? t.cancel : t.close),
      ),
    );
  }

  send(message) {
    return this._hass.connection.sendMessagePromise(message);
  }

  close() {
    this.panel = null;
    this.render();
  }

  add(day, at) {
    // L'heure pleine qui vient, ou 9 h un autre jour.
    const hour = day === this.today ? Math.min(Number(this.now.slice(11, 13)) + 1, 22) : 9;
    const clock = (value) => `${day}T${String(value).padStart(2, "0")}:00`;
    // À qui, si la question se pose : ni devinée ni oubliée.
    const shown = [...this.calendars.keys()].filter((id) => !this.masked.has(id));
    this.panel = { at, node: this.eventForm({ title: "", start: clock(hour), end: clock(hour + 1), entities: shown.length === 1 ? shown : [] }) };
    this.showForm();
  }

  edit(event, day) {
    this.panel = { key: eventKey(event), day, at: null, node: this.eventForm(event) };
    this.showForm();
  }

  showForm() {
    this.render();
    this.panel?.node.querySelector("input").focus();
  }

  eventForm(event) {
    const { t } = this;
    const allDay = event.all_day === true;
    const chosen = new Set(event.entities);
    // Tous les calendriers : ceux que la carte ne montre pas y sont aussi, s'ils portent l'événement.
    const calendars = Object.entries(this.store.entities).filter(([id, entity]) => entity.kind === "agenda" && (this.calendars.has(id) || chosen.has(id)));
    const field = (type, value, label, attributes = {}) => el("input", { type, value, title: label, "aria-label": label, ...attributes });
    const title = field("text", event.title, t.eventTitle, { placeholder: t.eventTitle, maxlength: 200, autocomplete: "off", enterkeyhint: "done" });
    const whole = field("checkbox", null, t.allDay, { checked: allDay });
    const startDay = field("date", event.start.slice(0, 10), t.startDay, { required: true });
    const startTime = field("time", allDay ? "09:00" : event.start.slice(11), t.startTime, { required: true });
    const endDay = field("date", allDay ? dayAfter(event.end, -1) : event.end.slice(0, 10), t.endDay, { required: true });
    const endTime = field("time", allDay ? "10:00" : event.end.slice(11), t.endTime, { required: true });
    const place = field("text", event.location ?? "", t.place, { placeholder: t.place, maxlength: 200, autocomplete: "off" });
    const note = el("textarea", { rows: 2, maxlength: 5000, placeholder: t.note, "aria-label": t.note }, event.description ?? "");
    const repeat = !event.repeats && el("select", { title: t.repeat, "aria-label": t.repeat }, Object.entries(t.frequencies).map(([value, label]) => el("option", { value }, label)));
    const scope = event.repeats && el("select", { title: t.changeWhat, "aria-label": t.changeWhat }, Object.entries(t.scopes).map(([value, label]) => el("option", { value }, label)));
    const save = el("button", { type: "submit", class: "main" }, event.id ? t.save : t.add);
    const problem = el("p", { class: "problem", role: "status" });

    // Le début entraîne la fin : la durée reste la même.
    const at = (day, time) => Date.parse(`${day.value}T${whole.checked ? "00:00" : time.value || "00:00"}Z`);
    let length = at(endDay, endTime) - at(startDay, startTime);
    const check = () => {
      startTime.hidden = endTime.hidden = whole.checked;
      startTime.disabled = endTime.disabled = whole.checked;
      const late = startDay.value && endDay.value && at(endDay, endTime) < at(startDay, startTime);
      problem.textContent = late ? t.endFirst : title.value.trim() !== "" && chosen.size === 0 ? t.pickSomeone : "";
      save.disabled = Boolean(late) || title.value.trim() === "" || chosen.size === 0;
    };
    const moved = () => {
      const start = at(startDay, startTime);
      if (Number.isNaN(start)) return;
      const end = new Date(start + Math.max(0, length)).toISOString();
      endDay.value = end.slice(0, 10);
      if (!whole.checked) endTime.value = end.slice(11, 16);
      check();
    };
    const measured = () => {
      length = at(endDay, endTime) - at(startDay, startTime);
      check();
    };
    [startDay, startTime].forEach((input) => input.addEventListener("change", moved));
    [endDay, endTime, whole].forEach((input) => input.addEventListener("change", measured));
    title.addEventListener("input", check);

    const picks = calendars.map(([id, calendar]) => el("button", { type: "button", "aria-pressed": String(chosen.has(id)), onclick: ({ currentTarget }) => {
      chosen.has(id) ? chosen.delete(id) : chosen.add(id);
      currentTarget.setAttribute("aria-pressed", String(chosen.has(id)));
      check();
    } }, el("i", { style: `background: ${cssColor(calendar.color)}` }), calendar.name));

    const submit = async (submitted) => {
      submitted.preventDefault();
      if (save.disabled || !startDay.value || !endDay.value) return;
      save.disabled = true;
      const node = this.panel?.node;
      try {
        await this.send({
          type: "the_foyer/save_event",
          entity_ids: [...chosen],
          title: title.value.trim(),
          start: whole.checked ? startDay.value : `${startDay.value}T${startTime.value.slice(0, 5)}`,
          // La fin d'une journée entière est le lendemain du dernier jour.
          end: whole.checked ? dayAfter(endDay.value, 1) : `${endDay.value}T${endTime.value.slice(0, 5)}`,
          location: place.value.trim(),
          description: note.value.trim(),
          ...(event.id && { event_id: event.id, date: event.date, scope: scope ? scope.value : "all" }),
          ...(repeat && { rrule: REPEATS[repeat.value] }),
        });
        if (this.panel?.node === node) this.panel = null;
        this.render();
      } catch (error) {
        this.fail(error);
        check();
      }
    };
    check();
    return el(
      "form",
      { class: "event-form", onsubmit: submit, onkeydown: ({ key }) => key === "Escape" && this.close() },
      title,
      calendars.length > 1 && el("div", { class: "legend", role: "group", "aria-label": t.whoFor }, el("span", { class: "sub" }, t.whoFor), picks),
      el("label", { class: "whole" }, whole, t.allDay),
      el("div", { class: "moment" }, el("span", {}, t.from), startDay, startTime),
      el("div", { class: "moment" }, el("span", {}, t.to), endDay, endTime),
      repeat && el("div", { class: "moment" }, el("span", {}, "🔁"), repeat),
      place,
      note,
      scope && el("div", { class: "moment" }, el("span", {}, "🔁"), scope),
      problem,
      el("div", { class: "actions" }, save, el("button", { type: "button", onclick: () => this.close() }, t.cancel)),
    );
  }
}

/* ---------------------------------------------------------------- Déclaration */

const ours = (hass) => Object.values(hass?.entities ?? {}).filter((entity) => entity.platform === "the_foyer").map((entity) => entity.entity_id).sort();

const pageTexts = () => TEXTS[language(document.querySelector("home-assistant")?.hass)];

/** Contenu déjà reçu par les cartes de la page, attendu un court instant. */
const pageEntities = async () => {
  const connection = document.querySelector("home-assistant")?.hass?.connection;
  if (!connection) return null;
  const store = Store.of(connection);
  if (store.entities) return store.entities;
  let stop;
  await Promise.race([new Promise((resolve) => (stop = store.listen(resolve))), new Promise((resolve) => setTimeout(resolve, 1500))]);
  stop();
  return store.entities;
};

/** Aide d'un réglage. Une liste de choix encore vide n'affiche rien : on y dit ce qui s'applique. */
const helper = ({ name, default: fallback, selector }) => {
  const { help, usually } = pageTexts();
  const usual = selector?.select?.options.find(({ value }) => value === fallback);
  return [usual && `${usually} ${usual.label}.`, help[name]].filter(Boolean).join(" ");
};

const form = (schema) => ({ schema, computeLabel: (field) => pageTexts().form[field.name] ?? field.title, computeHelper: helper });

const flag = (name, fallback = true) => ({ name, default: fallback, selector: { boolean: {} } });

const choice = (name, fallback, labels = pageTexts().choices[name]) => ({ name, default: fallback, selector: { select: { mode: "dropdown", options: Object.entries(labels).map(([value, label]) => ({ value, label })) } } });

/** Partie repliable ; « flatten » range ses réglages à la racine de la carte. */
const section = (key, icon, schema) => ({ type: "expandable", name: `section_${key}`, flatten: true, title: pageTexts().sections[key], icon, schema });

const TITLE = { name: "title", selector: { text: {} } };
const ICON = { name: "icon", selector: { icon: {} } };
const STYLE_FIELDS = () => [flag("theme_colors"), { name: "theme", selector: { theme: {} } }, { name: "color", selector: { ui_color: {} } }, choice("text_size", "normal"), choice("density", "normal"), flag("transparent", false), choice("glass", "auto")];

const define = (type, constructor, texts) => {
  if (customElements.get(type)) return;
  customElements.define(type, constructor);
  window.customCards = window.customCards ?? [];
  window.customCards.push({
    type,
    preview: true,
    documentationURL: "https://github.com/ergorock/the-foyer-home-assistant",
    // Lus à l'ouverture du sélecteur, une fois la langue connue.
    get name() { return texts().name; },
    get description() { return texts().text; },
  });
};

define("the-foyer-list-card", FoyerListCard, () => pageTexts().list);
define("the-foyer-family-card", FoyerFamilyCard, () => pageTexts().familyCard);
define("the-foyer-menu-card", FoyerMenuCard, () => pageTexts().menuCard);
define("the-foyer-agenda-card", FoyerAgendaCard, () => pageTexts().agendaCard);
