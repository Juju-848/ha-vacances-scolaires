"""Constantes de l'intégration Vacances scolaires."""

from datetime import timedelta

DOMAIN = "vacances_scolaires"

CONF_ZONE = "zone"
CONF_NOM = "nom"

DEFAULT_ZONE = "Zone B"
DEFAULT_NOM = "Vacances scolaires"

API_URL = (
    "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "fr-en-calendrier-scolaire/records"
)
ATTRIBUTION = "Données : ministère de l'Éducation nationale (data.education.gouv.fr)"

UPDATE_INTERVAL = timedelta(hours=12)
# Vacances déjà terminées gardées pour l'historique du calendrier.
HISTORIQUE_JOURS = 400

# Utilisée si la liste des zones ne peut pas être lue sur l'API.
ZONES_SECOURS: dict[str, list[str]] = {
    "Zone A": ["Besançon", "Bordeaux", "Clermont-Ferrand", "Dijon", "Grenoble", "Limoges", "Lyon", "Poitiers"],
    "Zone B": ["Aix-Marseille", "Amiens", "Lille", "Nancy-Metz", "Nantes", "Nice", "Normandie",
               "Orléans-Tours", "Reims", "Rennes", "Strasbourg"],
    "Zone C": ["Créteil", "Montpellier", "Paris", "Toulouse", "Versailles"],
    "Corse": ["Corse"],
}
