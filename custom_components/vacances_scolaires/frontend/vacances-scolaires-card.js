/*
 * Vacances scolaires – carte de tableau de bord.
 * Chargée automatiquement par l'intégration vacances_scolaires (aucune ressource à ajouter).
 *
 *   custom:vacances-scolaires-card   État du moment (vacances ou école), prochaines vacances, et suivantes repliables
 */

const CARD_VERSION = "0.1.1";

// Home Assistant remplace le registre des éléments (window.customElements) à son démarrage.
// Une carte déclarée avant ce moment lui reste inconnue (« Erreur de configuration »).
await customElements.whenDefined("home-assistant");

const DEFAULTS = {
  entity: "sensor.vacances_scolaires_prochaines_vacances",
  a_venir: "replie",
  nombre: 6,
};

/* ------------------------------------------------------------------ outils */

const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

/* Date du jour (AAAA-MM-JJ) dans le fuseau de Home Assistant */
function todayKey(hass) {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat("en", { timeZone: hass.config?.time_zone, year: "numeric", month: "2-digit", day: "2-digit" })
      .formatToParts(new Date())
      .map((x) => [x.type, x.value])
  );
  return `${p.year}-${p.month}-${p.day}`;
}

/* Les dates sont des jours civils : calculées en UTC, elles ne se décalent jamais */
const civil = (key) => new Date(`${key}T12:00:00Z`);
const fmt = (key, opts) => new Intl.DateTimeFormat("fr", { timeZone: "UTC", ...opts }).format(civil(key));
const daysBetween = (a, b) => Math.round((civil(b) - civil(a)) / 86400000);
const nDays = (n) => `${n} jour${n > 1 ? "s" : ""}`;
const first = (s) => s.replace(/^1(?= )/, "1er");
const long = (key) => first(fmt(key, { day: "numeric", month: "long" }));
const longDay = (key) => `${fmt(key, { weekday: "long" })} ${long(key)}`;
const short = (key) => first(fmt(key, { day: "numeric", month: "short" }));

/* Couleurs et icône de chaque période, d'après son nom officiel */
const THEMES = [
  [/no[eë]l/i, { icon: "mdi:pine-tree", color: "#d0483e", from: "#4a1020", to: "#b23a3a" }],
  [/hiver|f[eé]vrier/i, { icon: "mdi:snowflake", color: "#3f93d8", from: "#0f2f57", to: "#2f7fc0" }],
  [/printemps|p[aâ]ques/i, { icon: "mdi:flower-tulip", color: "#d45c94", from: "#54204a", to: "#bb4a80" }],
  [/[eé]t[eé]|austral/i, { icon: "mdi:white-balance-sunny", color: "#ea9a1d", from: "#8a3110", to: "#cf7412" }],
  [/toussaint/i, { icon: "mdi:leaf-maple", color: "#cf6a2c", from: "#46200f", to: "#a9501f" }],
  [/ascension|pont/i, { icon: "mdi:bridge", color: "#2f9e82", from: "#0f3b34", to: "#23806a" }],
];
const OTHER = { icon: "mdi:beach", color: "#2e9bb0", from: "#0f3a47", to: "#23808f" };
const SCHOOL = { icon: "mdi:school", from: "#1d2a4d", to: "#3d5590" };
const themeFor = (name) => THEMES.find(([re]) => re.test(name))?.[1] || OTHER;

/* ------------------------------------------------------------------ styles */

const STYLES = `
  :host { display: block; }
  ha-card { overflow: hidden; container-type: inline-size; }
  .tabular { font-variant-numeric: tabular-nums; }
  .empty { padding: 24px 16px; text-align: center; color: var(--secondary-text-color); }

  .hero { position: relative; overflow: hidden; color: #fff; padding: 16px;
    background: linear-gradient(135deg, var(--from), var(--to)); }
  .hero.toggle { cursor: pointer; }
  .hero .deco { position: absolute; right: -22px; bottom: -34px; --mdc-icon-size: 150px; opacity: .13; pointer-events: none; }
  .hero > *:not(.deco) { position: relative; }
  .top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .pill { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; padding: 4px 10px; border-radius: 999px;
    font-size: 12px; font-weight: 700; background: rgba(255,255,255,.18); }
  .pill ha-icon { --mdc-icon-size: 15px; display: inline-flex; }
  .hero.on .pill { background: #fff; color: var(--from); }
  .zone { font-size: 12px; opacity: .85; }
  .main { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; margin-top: 14px; }
  .main .txt { min-width: 0; }
  h2 { margin: 0; font-size: 23px; line-height: 1.15; font-weight: 800; letter-spacing: -.01em; overflow-wrap: anywhere; }
  .sub { margin-top: 5px; font-size: 14px; line-height: 1.35; opacity: .9; }
  .count { flex: none; text-align: right; line-height: 1; }
  .count b { display: block; font-size: 42px; font-weight: 800; letter-spacing: -.03em; }
  .count.word b { font-size: 25px; letter-spacing: -.01em; }
  .count span { display: block; margin-top: 4px; font-size: 12px; opacity: .9; }
  .bar { margin-top: 14px; height: 6px; border-radius: 3px; background: rgba(255,255,255,.24); overflow: hidden; }
  .bar i { display: block; height: 100%; border-radius: 3px; background: #fff; }

  .more { display: flex; align-items: center; gap: 8px; width: 100%; padding: 12px 16px; border: 0; background: none; cursor: pointer;
    font: inherit; font-size: 14px; font-weight: 600; text-align: left; color: var(--primary-text-color); }
  .more:hover { background: color-mix(in srgb, var(--primary-text-color) 5%, transparent); }
  .more:focus-visible { outline: 2px solid var(--primary-color); outline-offset: -2px; }
  .more span { flex: 1; }
  .more ha-icon { --mdc-icon-size: 22px; color: var(--secondary-text-color); transition: transform .25s ease; }
  .open .more ha-icon { transform: rotate(180deg); }
  .fold { display: grid; grid-template-rows: 0fr; visibility: hidden; transition: grid-template-rows .25s ease, visibility .25s; }
  .open .fold { grid-template-rows: 1fr; visibility: visible; }
  .fold > div { overflow: hidden; min-height: 0; }
  .rows { padding: 0 16px 10px; }
  .next { padding: 7px 16px; border-bottom: 1px solid var(--divider-color); }
  .next:last-child { border-bottom: 0; }
  .year { padding: 10px 0 2px; font-size: 12px; font-weight: 700; color: var(--secondary-text-color); }
  .year:first-child { padding-top: 0; }
  .row { display: flex; align-items: center; gap: 12px; padding: 7px 0; }
  .row .ic { flex: none; width: 36px; height: 36px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center;
    --mdc-icon-size: 20px; color: var(--c); background: color-mix(in srgb, var(--c) 17%, transparent); }
  .row .t { flex: 1; min-width: 0; font-size: 13px; color: var(--secondary-text-color); }
  .row .t b { display: block; font-size: 14px; font-weight: 600; color: var(--primary-text-color); }
  .row .d { flex: none; text-align: right; font-size: 13px; color: var(--secondary-text-color); white-space: nowrap; }
  @container (min-width: 480px) {
    .hero { padding: 20px; }
    h2 { font-size: 28px; }
    .count b { font-size: 50px; }
    .count.word b { font-size: 32px; }
    .more { padding-inline: 20px; }
    .rows, .next { padding-inline: 20px; }
  }
  @media (prefers-reduced-motion: reduce) { .fold, .more ha-icon { transition: none; } }
`;

/* ------------------------------------------------------------------ carte */

class VacancesScolairesCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  static getStubConfig(hass) {
    // Zone renommée à l'installation : on propose le capteur qui existe vraiment
    const found = Object.keys(hass?.states || {}).find((id) => /^sensor\..*_prochaines_vacances$/.test(id) && hass.states[id].attributes.a_venir);
    return { entity: hass?.states[DEFAULTS.entity] ? DEFAULTS.entity : found || DEFAULTS.entity };
  }

  static getConfigElement() {
    return document.createElement("vacances-scolaires-card-editor");
  }

  setConfig(config) {
    if (!config) throw new Error("Configuration invalide");
    this._config = { ...DEFAULTS, ...config };
    this._open = this._config.a_venir === "deplie";
    this._last = undefined;
    this._render();
  }

  /* Le capteur « en cours » porte le même préfixe que celui des prochaines vacances */
  _currentId() {
    return this._config.entity.replace(/^sensor\./, "binary_sensor.").replace(/_prochaines_vacances$/, "_en_cours");
  }

  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (old && [this._config?.entity, this._currentId()].every((id) => old.states[id] === hass.states[id])) return;
    this._render();
  }

  connectedCallback() {
    // Le compte à rebours change à minuit
    this._timer = setInterval(() => this._render(), 60000);
    this._render();
  }

  disconnectedCallback() {
    clearInterval(this._timer);
  }

  getCardSize() {
    return this._open ? 8 : 4;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _html() {
    const next = this._hass.states[this._config.entity];
    if (!next) {
      return `<div class="empty">Entité ${esc(this._config.entity)} introuvable.<br>L'intégration Vacances scolaires est-elle installée ?</div>`;
    }
    if (next.state === "unavailable") return `<div class="empty">Calendrier scolaire indisponible pour le moment.</div>`;

    const today = todayKey(this._hass);
    const current = this._hass.states[this._currentId()];
    const upcoming = (next.attributes.a_venir || []).filter((v) => v.debut > today);
    const cur = current?.state === "on" && current.attributes.rentree > today ? current.attributes : null;
    const hero = cur ? this._holiday(cur, today) : this._school(upcoming[0], today);
    // Les prochaines vacances sont toujours visibles : dans l'en-tête, ou juste dessous pendant des vacances
    const later = this._config.a_venir === "masque" ? [] : upcoming.slice(1, 1 + (Number(this._config.nombre) || DEFAULTS.nombre));
    const theme = cur ? themeFor(cur.vacances) : SCHOOL;

    return `<div class="hero ${cur ? "on" : ""} ${later.length ? "toggle" : ""}" style="--from:${theme.from};--to:${theme.to}">
        <ha-icon class="deco" icon="${theme.icon}"></ha-icon>
        <div class="top">
          <span class="pill"><ha-icon icon="${theme.icon}"></ha-icon>${cur ? "En vacances" : "Période scolaire"}</span>
          <span class="zone">${esc(next.attributes.zone)}</span>
        </div>
        ${hero}
      </div>
      ${cur && upcoming.length ? `<div class="next">${this._row(upcoming[0], today, true)}</div>` : ""}
      ${later.length ? this._list(later, today, cur ? upcoming[0].debut : today) : ""}`;
  }

  _main(title, sub, big, label) {
    return `<div class="main"><div class="txt"><h2>${esc(title)}</h2><div class="sub">${sub}</div></div>
      <div class="count tabular ${label ? "" : "word"}"><b>${big}</b>${label ? `<span>${label}</span>` : ""}</div></div>`;
  }

  _holiday(cur, today) {
    const left = daysBetween(today, cur.rentree);
    const total = daysBetween(cur.debut, cur.rentree);
    const pct = Math.round(((total - left + 1) / total) * 100);
    const sub = left === 1 ? "La rentrée, c'est demain" : `Rentrée ${longDay(cur.rentree)}`;
    return `${this._main(cur.vacances, sub, left, left > 1 ? "jours restants" : "jour restant")}
      <div class="bar" role="img" aria-label="Jour ${total - left + 1} sur ${total}"><i style="width:${pct}%"></i></div>`;
  }

  _school(v, today) {
    if (!v) return this._main("Pas de vacances annoncées", "Le prochain calendrier n'est pas encore publié", "", "");
    const n = daysBetween(today, v.debut);
    const sub = v.debut === v.fin ? `Le ${longDay(v.debut)}` : `Du ${long(v.debut)} au ${long(v.fin)}`;
    return n === 1 ? this._main(v.nom, sub, "Demain", "") : this._main(v.nom, sub, n, "jours à attendre");
  }

  _row(v, today, next = false) {
    const t = themeFor(v.nom);
    const n = daysBetween(today, v.debut);
    const dates = next
      ? `Début ${longDay(v.debut)}`
      : `${v.debut === v.fin ? short(v.debut) : `${short(v.debut)} au ${short(v.fin)}`}, ${nDays(v.duree_jours)}`;
    return `<div class="row"><span class="ic" style="--c:${t.color}"><ha-icon icon="${t.icon}"></ha-icon></span>
      <span class="t">${next ? "Ensuite" : ""}<b>${esc(v.nom)}</b>${dates}</span>
      <span class="d tabular">${n === 1 ? "demain" : `dans ${n} j`}</span></div>`;
  }

  _list(list, today, after) {
    let year = after.slice(0, 4);
    const rows = list
      .map((v) => {
        const y = v.debut.slice(0, 4);
        const head = y !== year ? `<div class="year">${y}</div>` : "";
        year = y;
        return head + this._row(v, today);
      })
      .join("");
    return `<button class="more" aria-controls="liste"><span>Vacances suivantes</span><ha-icon icon="mdi:chevron-down"></ha-icon></button>
      <div class="fold" id="liste"><div><div class="rows">${rows}</div></div></div>`;
  }

  /* Seule la classe change : le contenu reste en place et l'ouverture est animée */
  _applyOpen() {
    this.shadowRoot.querySelector("ha-card").classList.toggle("open", this._open);
    this.shadowRoot.querySelector(".more")?.setAttribute("aria-expanded", String(this._open));
  }

  _render() {
    if (!this._config || !this._hass) return;
    const html = this._html();
    if (html === this._last) return;
    this._last = html;
    this.shadowRoot.innerHTML = `<style>${STYLES}</style><ha-card>${html}</ha-card>`;
    this.shadowRoot.querySelectorAll(".hero.toggle, .more").forEach((el) =>
      el.addEventListener("click", () => {
        this._open = !this._open;
        this._applyOpen();
      })
    );
    this._applyOpen();
  }
}

/* ------------------------------------------------------------------ éditeur visuel */

const LABELS = {
  entity: "Zone (capteur des prochaines vacances)",
  a_venir: "Vacances suivantes",
  nombre: "Nombre de vacances suivantes",
};

const SCHEMA = [
  { name: "entity", selector: { entity: { domain: "sensor", integration: "vacances_scolaires" } } },
  {
    type: "grid",
    name: "",
    schema: [
      {
        name: "a_venir",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "replie", label: "Repliées au départ" },
              { value: "deplie", label: "Dépliées au départ" },
              { value: "masque", label: "Masquées" },
            ],
          },
        },
      },
      { name: "nombre", selector: { number: { min: 1, max: 12, mode: "box" } } },
    ],
  },
];

class VacancesScolairesCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.schema = SCHEMA;
      this._form.computeLabel = (s) => LABELS[s.name] || s.name;
      this._form.addEventListener("value-changed", (ev) => {
        ev.stopPropagation();
        this._config = { ...ev.detail.value, type: this._config.type };
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = { ...DEFAULTS, ...this._config };
  }
}

/* ------------------------------------------------------------------ enregistrement */

window.customCards = window.customCards || [];
if (!customElements.get("vacances-scolaires-card")) {
  customElements.define("vacances-scolaires-card", VacancesScolairesCard);
  customElements.define("vacances-scolaires-card-editor", VacancesScolairesCardEditor);
  window.customCards.push({
    type: "vacances-scolaires-card",
    name: "Vacances scolaires",
    description: "Vacances ou école, prochaines vacances et suite du calendrier repliable.",
    preview: true,
    documentationURL: "https://github.com/Juju-848/ha-vacances-scolaires",
  });
}

console.info(`%c VACANCES-SCOLAIRES-CARD %c ${CARD_VERSION} `, "background:#3d5590;color:#fff;font-weight:700", "background:#1d2a4d;color:#fff");
