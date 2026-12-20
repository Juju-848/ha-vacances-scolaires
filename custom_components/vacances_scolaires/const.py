"""Constantes de l'intégration Vacances scolaires."""

from datetime import timedelta

DOMAIN = "vacances_scolaires"

CONF_ACADEMIE = "academie"
CONF_NOM = "nom"

DEFAULT_ACADEMIE = "Orléans-Tours"
DEFAULT_NOM = "Vacances scolaires"

API_URL = (
    "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "fr-en-calendrier-scolaire/records"
)
ATTRIBUTION = "Données : ministère de l'Éducation nationale (data.education.gouv.fr)"

UPDATE_INTERVAL = timedelta(hours=12)
# Vacances déjà terminées gardées pour l'historique du calendrier.
HISTORIQUE_JOURS = 400

# Utilisée si la liste des académies ne peut pas être lue sur l'API.
ACADEMIES_SECOURS = [
    "Aix-Marseille", "Amiens", "Besançon", "Bordeaux", "Clermont-Ferrand",
    "Corse", "Créteil", "Dijon", "Grenoble", "Lille", "Limoges", "Lyon",
    "Montpellier", "Nancy-Metz", "Nantes", "Nice", "Normandie",
    "Orléans-Tours", "Paris", "Poitiers", "Reims", "Rennes", "Strasbourg",
    "Toulouse", "Versailles",
]
