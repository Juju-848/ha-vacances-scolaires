"""Extraits au format de l'API data.education.gouv.fr (Explore v2.1)."""


def rec(desc, start, end, pop="-", annee="2026-2027"):
    return {
        "description": desc, "population": pop, "start_date": start, "end_date": end,
        "location": "Orléans-Tours", "zones": "Zone B", "annee_scolaire": annee,
    }


RECORDS = [
    rec("Vacances d'Été", "2026-07-03T22:00:00+00:00", "2026-08-31T22:00:00+00:00", "Élèves", "2025-2026"),
    rec("Vacances d'Été", "2026-07-03T22:00:00+00:00", "2026-08-30T22:00:00+00:00", "Enseignants", "2025-2026"),
    rec("Vacances de la Toussaint", "2026-10-16T22:00:00+00:00", "2026-11-01T23:00:00+00:00"),
    rec("Vacances de Noël", "2026-12-18T23:00:00+00:00", "2027-01-03T23:00:00+00:00"),
    rec("Vacances de Noël", "2026-12-18T23:00:00+00:00", "2027-01-03T23:00:00+00:00"),  # doublon
    rec("Vacances d'Hiver", "2027-02-12T23:00:00+00:00", "2027-02-28T23:00:00+00:00"),
    rec("Vacances de Printemps", "2027-04-09T22:00:00+00:00", "2027-04-25T22:00:00+00:00"),
    rec("Pont de l'Ascension", "2027-05-06T22:00:00+00:00", "2027-05-06T22:00:00+00:00"),  # tel que publié
    rec("Vacances d'Été", "2027-07-02T22:00:00+00:00", None, "-"),  # date de fin manquante
    rec("Début des Vacances d'Été", "2028-07-03T22:00:00+00:00", "2028-07-03T22:00:00+00:00", "-", "2027-2028"),
]

ZONES = [
    {"zones": "Zone B", "location": "Rennes"}, {"zones": "Martinique", "location": "Martinique"},
    {"zones": "Zone A", "location": "Lyon"}, {"zones": "Zone B", "location": "Orléans-Tours"},
    {"zones": "Corse", "location": "Corse"},
]
