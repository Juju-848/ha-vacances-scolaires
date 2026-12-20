# Vacances scolaires pour Home Assistant

Intégration qui lit le **calendrier scolaire officiel** publié par le ministère de l'Éducation nationale sur [data.education.gouv.fr](https://data.education.gouv.fr/explore/dataset/fr-en-calendrier-scolaire/) (jeu de données `fr-en-calendrier-scolaire`). Pas de clé, pas de compte.

Elle remplace l'ancienne app AppDaemon `SchoolHolidayApp` (capteur `sensor.school_holiday`).

## Installation (Marketplace)

1. Dans Home Assistant, ouvre le **Marketplace**, puis le menu ⋮ → **Ajouter grâce à un lien GitHub** (dépôt personnalisé, type *Intégration*).
2. Colle `https://github.com/Juju-848/ha-vacances-scolaires` et valide.
3. Ouvre **Vacances scolaires** dans le Marketplace et clique sur **Télécharger**.
4. **Redémarre** Home Assistant (Paramètres → ⋮ → Redémarrer).
5. **Paramètres → Appareils et services → Ajouter une intégration → Vacances scolaires**, puis choisis ton académie (Orléans-Tours par défaut).

Tu peux ajouter l'intégration plusieurs fois pour suivre d'autres académies : donne alors un autre nom (ex. « Vacances Lyon ») pour obtenir des entités `…vacances_lyon_…`.

<details><summary>Installation manuelle (sans Marketplace)</summary>

Copie le dossier `custom_components/vacances_scolaires` dans `/config/custom_components/` (via Samba ou Studio Code Server), redémarre, puis fais l'étape 5 ci-dessus.
</details>

## Entités créées

| Entité | État | Attributs utiles |
|---|---|---|
| `binary_sensor.vacances_scolaires_en_cours` | `on` pendant les vacances | vacances, debut, rentree, jours_avant_rentree |
| `binary_sensor.vacances_scolaires_demain` | `on` si demain est un jour de vacances | vacances, debut, rentree |
| `sensor.vacances_scolaires_prochaines_vacances` | ex. « Vacances d'Hiver » | debut, fin (dernier jour), rentree, duree_jours, jours_avant, **a_venir** (liste), academie, zone |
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

## Carte de tableau de bord

[`dashboard/carte_vacances.yaml`](dashboard/carte_vacances.yaml) : carte Markdown native (rien à installer) qui affiche les vacances en cours ou le compte à rebours, puis les 6 prochaines périodes. **Modifier le tableau de bord → Ajouter une carte → Manuel**, puis colle le contenu.

Le calendrier `calendar.vacances_scolaires` peut aussi être ajouté à une carte *Calendrier* native.

## Exemples

Pas de réveil les jours de vacances :

```yaml
automation:
  - alias: Réveil école
    triggers:
      - trigger: time
        at: "07:00:00"
    conditions:
      - condition: time
        weekday: [mon, tue, wed, thu, fri]
      - condition: state
        entity_id: binary_sensor.vacances_scolaires_en_cours
        state: "off"
    actions:
      - action: light.turn_on
        target:
          entity_id: light.chambre
```

### Passer de l'ancienne app AppDaemon

| Avant (`sensor.school_holiday`) | Maintenant |
|---|---|
| état `"true"` / `"false"` | `binary_sensor.vacances_scolaires_en_cours` : `on` / `off` |
| attribut `upcoming_holidays` (texte) | attribut `a_venir` de `sensor.vacances_scolaires_prochaines_vacances` (liste de `{nom, debut, fin, rentree, duree_jours}`) |

Une fois les automatisations adaptées, désactive l'app dans `apps.yaml` d'AppDaemon.

## Tests

```bash
pip install -r requirements_test.txt
pytest
```
