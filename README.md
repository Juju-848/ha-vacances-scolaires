<p align="center"><img src="docs/logo.png" width="128" alt="Logo Vacances scolaires"></p>

# Vacances scolaires pour Home Assistant

Intégration qui lit le **calendrier scolaire officiel** publié par le ministère de l'Éducation nationale sur [data.education.gouv.fr](https://data.education.gouv.fr/explore/dataset/fr-en-calendrier-scolaire/) (jeu de données `fr-en-calendrier-scolaire`). Pas de clé, pas de compte.

Toutes les zones sont disponibles : **A, B, C**, Corse et outre-mer.

## Installation (Marketplace)

1. Dans Home Assistant, ouvre le **Marketplace**, puis le menu ⋮ → **Ajouter grâce à un lien GitHub** (dépôt personnalisé, type *Intégration*).
2. Colle `https://github.com/Juju-848/ha-vacances-scolaires` et valide.
3. Ouvre **Vacances scolaires** dans le Marketplace et clique sur **Télécharger**.
4. **Redémarre** Home Assistant (Paramètres → ⋮ → Redémarrer).
5. **Paramètres → Appareils et services → Ajouter une intégration → Vacances scolaires**, puis choisis ta **zone** (A, B, C, Corse ou outre-mer). La liste indique les académies de chaque zone.

Tu peux ajouter l'intégration plusieurs fois pour suivre d'autres zones (pratique pour les grands-parents ou une garde alternée) : donne alors un autre nom (ex. « Vacances zone A ») pour obtenir des entités `…vacances_zone_a_…`.

<details><summary>Installation manuelle (sans Marketplace)</summary>

Copie le dossier `custom_components/vacances_scolaires` dans `/config/custom_components/` (via Samba ou Studio Code Server), redémarre, puis fais l'étape 5 ci-dessus.
</details>

## Entités créées

| Entité | État | Attributs utiles |
|---|---|---|
| `binary_sensor.vacances_scolaires_en_cours` | `on` pendant les vacances | vacances, debut, rentree, jours_avant_rentree |
| `binary_sensor.vacances_scolaires_demain` | `on` si demain est un jour de vacances | vacances, debut, rentree |
| `sensor.vacances_scolaires_prochaines_vacances` | ex. « Vacances d'Hiver » | debut, fin (dernier jour), rentree, duree_jours, jours_avant, **a_venir** (liste), zone |
| `sensor.vacances_scolaires_debut_des_prochaines_vacances` | date | |
| `sensor.vacances_scolaires_prochaine_rentree` | date (celle des vacances en cours, sinon des prochaines) | |
| `sensor.vacances_scolaires_jours_avant_les_vacances` | nombre de jours (0 pendant les vacances) | |
| `calendar.vacances_scolaires` | `on` pendant les vacances | un évènement « journée entière » par période |

### Bon à savoir
- Les dates suivent la règle officielle : les vacances commencent **après la classe** (le samedi) et se terminent la veille de la **rentrée** (le lundi). Le jour de rentrée n'est pas compté comme jour de vacances.
- Le « Pont de l'Ascension » est inclus quand il figure au calendrier.
- Pour les années lointaines, le ministère ne publie parfois que le « Début des Vacances d'Été » : cette ligne est ignorée jusqu'à la publication des dates complètes.
- Les dates « Élèves » sont utilisées ; celles réservées aux enseignants sont ignorées.
- Mise à jour toutes les 12 h, et recalcul des états chaque nuit à minuit. Si le site est injoignable, les dates déjà connues sont conservées.

## Carte du tableau de bord

<img src="docs/apercu_carte.png" width="700" alt="Aperçu de la carte pendant les vacances et en période scolaire">

La carte est fournie avec l'intégration (à partir de la version 0.1.1), il n'y a aucune ressource à ajouter. Elle affiche l'état du moment (vacances ou école), le compte à rebours et les prochaines vacances. Un clic déplie les suivantes.

**Modifier le tableau de bord → Ajouter une carte → « Vacances scolaires »**, ou en manuel :

```yaml
type: custom:vacances-scolaires-card
```

| Option | Défaut | Rôle |
|---|---|---|
| `entity` | `sensor.vacances_scolaires_prochaines_vacances` | capteur de la zone à afficher |
| `a_venir` | `replie` | vacances suivantes : `replie`, `deplie` ou `masque` |
| `nombre` | `6` | nombre de vacances suivantes |

Si la carte n'apparaît pas après une mise à jour, recharge la page (Ctrl + F5) ou vide le cache de l'application mobile.

### Variante Markdown

Carte **Markdown native** (rien à installer) : pendant les vacances elle affiche la date de rentrée, sinon le compte à rebours avant les prochaines vacances, puis les 6 périodes suivantes. **Modifier le tableau de bord → Ajouter une carte → Manuel**, puis colle :

```yaml
# Carte Markdown native : Modifier le tableau de bord → Ajouter une carte → Manuel, puis coller.
type: markdown
title: Vacances scolaires
content: |
  {% set p = 'sensor.vacances_scolaires_prochaines_vacances' %}
  {% set enc = 'binary_sensor.vacances_scolaires_en_cours' %}
  {% set mois = ['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'] %}
  {% macro jour(d) %}{% set d = as_datetime(d) %}{{ d.day }} {{ mois[d.month - 1] }}{% endmacro %}
  {% if is_state(enc, 'on') %}
  ## 🏖️ {{ state_attr(enc, 'vacances') }}
  Rentrée le **{{ jour(state_attr(enc, 'rentree')) }}** (dans {{ state_attr(enc, 'jours_avant_rentree') }} j)
  {% elif states(p) not in ['unknown', 'unavailable'] %}
  ## 🎒 {{ states(p) }} dans {{ state_attr(p, 'jours_avant') }} j
  Du {{ jour(state_attr(p, 'debut')) }} au {{ jour(state_attr(p, 'fin')) }}
  {% endif %}

  | Vacances | Début | Rentrée |
  |:--|:--:|:--:|
  {% for v in (state_attr(p, 'a_venir') or [])[:6] -%}
  | {{ v.nom }} | {{ jour(v.debut) }} | {{ jour(v.rentree) }} |
  {% endfor %}

  <sub>{{ state_attr(p, 'zone') }} – calendrier officiel de l'Éducation nationale</sub>
```

Le fichier est aussi dans [`dashboard/carte_vacances.yaml`](dashboard/carte_vacances.yaml). Si tu as changé le nom à l'installation, remplace `vacances_scolaires` dans les deux premières lignes.

Le calendrier `calendar.vacances_scolaires` peut aussi s'ajouter à une carte *Calendrier* native.

## Tests

```bash
pip install -r requirements_test.txt
pytest
```
