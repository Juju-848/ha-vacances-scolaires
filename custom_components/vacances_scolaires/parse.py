"""Lecture des réponses de l'API calendrier scolaire (sans dépendance à Home Assistant)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, tzinfo
from typing import Any

# « - » = toute la population, « Élèves » = date propre aux élèves.
# « Enseignants » (prérentrée, etc.) est ignoré.
POPULATIONS = {None, "", "-", "Élèves"}


@dataclass(frozen=True)
class Vacances:
    """Une période de vacances, en dates locales."""

    nom: str
    debut: date  # premier jour sans cours
    rentree: date  # jour de reprise des cours
    annee_scolaire: str
    zone: str

    @property
    def dernier_jour(self) -> date:
        return self.rentree - timedelta(days=1)

    @property
    def duree_jours(self) -> int:
        return (self.rentree - self.debut).days

    def contient(self, jour: date) -> bool:
        return self.debut <= jour < self.rentree

    def as_dict(self) -> dict[str, Any]:
        return {
            "nom": self.nom,
            "debut": self.debut.isoformat(),
            "fin": self.dernier_jour.isoformat(),
            "rentree": self.rentree.isoformat(),
            "duree_jours": self.duree_jours,
        }


def _dt(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _local_date(value: datetime, tz: tzinfo) -> date:
    if value.tzinfo is None:
        return value.date()
    return value.astimezone(tz).date()


def parse_records(records: list[dict[str, Any]], tz: tzinfo) -> list[Vacances]:
    """Transforme les enregistrements de l'API en liste triée et dédoublonnée."""
    retenues: dict[tuple[str, str], tuple[bool, Vacances]] = {}
    for rec in records:
        population = rec.get("population")
        if population not in POPULATIONS:
            continue
        nom = (rec.get("description") or "").strip()
        debut, fin = _dt(rec.get("start_date")), _dt(rec.get("end_date"))
        if not nom or debut is None or fin is None:
            continue
        if nom.casefold().startswith("début des"):
            # Seule la date de début est connue (années lointaines) : ignorée
            # jusqu'à ce que le ministère publie la période complète.
            continue
        vac = Vacances(
            nom=nom,
            debut=_local_date(debut, tz),
            rentree=_local_date(fin, tz),
            annee_scolaire=str(rec.get("annee_scolaire") or ""),
            zone=str(rec.get("zones") or ""),
        )
        if vac.rentree < vac.debut:
            continue
        if vac.rentree == vac.debut:
            # Pont publié avec début = fin : un seul jour sans cours.
            vac = replace(vac, rentree=vac.debut + timedelta(days=1))
        key = (vac.annee_scolaire, vac.nom)
        eleves = population == "Élèves"
        # En cas de doublon, la date « Élèves » l'emporte sur la date générale.
        if key not in retenues or (eleves and not retenues[key][0]):
            retenues[key] = (eleves, vac)
    return sorted((v for _, v in retenues.values()), key=lambda v: v.debut)


def en_cours(vacances: list[Vacances], jour: date) -> Vacances | None:
    return next((v for v in vacances if v.contient(jour)), None)


def a_venir(vacances: list[Vacances], jour: date) -> list[Vacances]:
    """Vacances qui commencent après `jour`."""
    return [v for v in vacances if v.debut > jour]


def parse_zones(records: list[dict[str, Any]]) -> dict[str, list[str]]:
    """{zone: [académies]} : zones A, B, C d'abord, puis Corse et outre-mer."""
    zones: dict[str, set[str]] = {}
    for r in records:
        zone, academie = r.get("zones"), r.get("location")
        if zone:
            zones.setdefault(str(zone).strip(), set())
            if academie:
                zones[str(zone).strip()].add(str(academie).strip())
    ordre = sorted(zones, key=lambda z: (not z.startswith("Zone "), z.casefold()))
    return {z: sorted(zones[z], key=str.casefold) for z in ordre}
