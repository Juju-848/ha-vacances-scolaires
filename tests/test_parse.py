import sys
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
from samples import RECORDS, ZONES  # noqa: E402

from custom_components.vacances_scolaires.parse import (  # noqa: E402
    a_venir, en_cours, parse_records, parse_zones,
)

PARIS = ZoneInfo("Europe/Paris")


def test_parse_dedoublonne_et_convertit():
    vac = parse_records(RECORDS, PARIS)
    assert [v.nom for v in vac] == [
        "Vacances d'Été", "Vacances de la Toussaint", "Vacances de Noël",
        "Vacances d'Hiver", "Vacances de Printemps", "Pont de l'Ascension",
    ]
    ete = vac[0]
    assert ete.debut == date(2026, 7, 4) and ete.rentree == date(2026, 9, 1)  # date Élèves
    noel = vac[2]
    assert noel.debut == date(2026, 12, 19) and noel.rentree == date(2027, 1, 4)
    assert noel.dernier_jour == date(2027, 1, 3) and noel.duree_jours == 16
    assert noel.zone == "Zone B"
    pont = vac[-1]
    assert (pont.debut, pont.rentree, pont.duree_jours) == (date(2027, 5, 7), date(2027, 5, 8), 1)


def test_en_cours_et_a_venir():
    vac = parse_records(RECORDS, PARIS)
    assert en_cours(vac, date(2026, 12, 18)) is None  # vendredi, dernier jour de cours
    assert en_cours(vac, date(2026, 12, 19)).nom == "Vacances de Noël"
    assert en_cours(vac, date(2027, 1, 3)).nom == "Vacances de Noël"
    assert en_cours(vac, date(2027, 1, 4)) is None  # rentrée
    assert a_venir(vac, date(2026, 12, 20))[0].nom == "Vacances d'Hiver"


def test_zones():
    assert parse_zones(ZONES) == {
        "Zone A": ["Lyon"], "Zone B": ["Orléans-Tours", "Rennes"],
        "Corse": ["Corse"], "Martinique": ["Martinique"],
    }
