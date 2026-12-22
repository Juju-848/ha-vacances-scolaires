import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from samples import RECORDS, ZONES  # noqa: E402

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed  # noqa: E402
from homeassistant import config_entries  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.data_entry_flow import FlowResultType  # noqa: E402
import homeassistant.util.dt as dt_util  # noqa: E402

API = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-calendrier-scolaire/records"
DATA = {"zone": "Zone B", "nom": "Vacances scolaires"}


def register(aioclient_mock, records=RECORDS):
    aioclient_mock.get(API, params={"select": "zones,location"}, json={"results": ZONES})
    aioclient_mock.get(API, json={"total_count": len(records), "results": records})


async def _setup(hass, aioclient_mock):
    register(aioclient_mock)
    entry = MockConfigEntry(domain="vacances_scolaires", data=DATA, unique_id="Zone B", title="Vacances scolaires")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_avant_noel(hass: HomeAssistant, aioclient_mock, freezer):
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-12-18T18:00:00+01:00")
    await _setup(hass, aioclient_mock)

    # La requête filtre bien sur la zone et regroupe les académies.
    url = aioclient_mock.mock_calls[-1][1]
    assert url.query["refine"] == 'zones:"Zone B"' and "end_date" in url.query["where"]
    assert "group_by" in url.query

    assert hass.states.get("binary_sensor.vacances_scolaires_en_cours").state == "off"
    demain = hass.states.get("binary_sensor.vacances_scolaires_demain")
    assert demain.state == "on" and demain.attributes["vacances"] == "Vacances de Noël"
    prochaines = hass.states.get("sensor.vacances_scolaires_prochaines_vacances")
    assert prochaines.state == "Vacances de Noël"
    assert prochaines.attributes["debut"] == "2026-12-19"
    assert prochaines.attributes["rentree"] == "2027-01-04"
    assert prochaines.attributes["jours_avant"] == 1
    assert prochaines.attributes["zone"] == "Zone B" and "academie" not in prochaines.attributes
    assert len(prochaines.attributes["a_venir"]) == 4
    assert hass.states.get("sensor.vacances_scolaires_debut_des_prochaines_vacances").state == "2026-12-19"
    assert hass.states.get("sensor.vacances_scolaires_prochaine_rentree").state == "2027-01-04"
    assert hass.states.get("sensor.vacances_scolaires_jours_avant_les_vacances").state == "1"
    assert hass.states.get("calendar.vacances_scolaires").state == "off"

    # Passage de minuit : les états changent sans nouvel appel réseau.
    appels = aioclient_mock.call_count
    freezer.move_to("2026-12-19T00:00:06+01:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert aioclient_mock.call_count == appels
    en_cours = hass.states.get("binary_sensor.vacances_scolaires_en_cours")
    assert en_cours.state == "on" and en_cours.attributes["jours_avant_rentree"] == 16
    assert hass.states.get("sensor.vacances_scolaires_prochaines_vacances").state == "Vacances d'Hiver"
    assert hass.states.get("sensor.vacances_scolaires_jours_avant_les_vacances").state == "0"
    assert hass.states.get("sensor.vacances_scolaires_prochaine_rentree").state == "2027-01-04"
    assert hass.states.get("calendar.vacances_scolaires").state == "on"


async def test_calendrier(hass: HomeAssistant, aioclient_mock, freezer):
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-12-20T10:00:00+01:00")
    await _setup(hass, aioclient_mock)
    resp = await hass.services.async_call(
        "calendar", "get_events",
        {"entity_id": "calendar.vacances_scolaires", "start_date_time": "2026-12-01 00:00:00", "end_date_time": "2027-03-01 00:00:00"},
        blocking=True, return_response=True,
    )
    events = resp["calendar.vacances_scolaires"]["events"]
    assert [(e["summary"], e["start"], e["end"]) for e in events] == [
        ("Vacances de Noël", "2026-12-19", "2027-01-04"),
        ("Vacances d'Hiver", "2027-02-13", "2027-03-01"),
    ]


async def test_api_injoignable_garde_les_donnees(hass: HomeAssistant, aioclient_mock, freezer):
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-12-18T10:00:00+01:00")
    entry = await _setup(hass, aioclient_mock)
    aioclient_mock.clear_requests()
    aioclient_mock.get(API, status=503)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get("sensor.vacances_scolaires_prochaines_vacances").state == "Vacances de Noël"


async def test_config_flow(hass: HomeAssistant, aioclient_mock):
    register(aioclient_mock)
    result = await hass.config_entries.flow.async_init("vacances_scolaires", context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    flow_opts = result["data_schema"].schema["zone"].config["options"]
    result = await hass.config_entries.flow.async_configure(result["flow_id"], DATA)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Vacances scolaires (Zone B)"
    assert ("Zone B", "Zone B – Orléans-Tours, Rennes") in [(o["value"], o["label"]) for o in flow_opts]
    assert result["data"] == DATA

    result = await hass.config_entries.flow.async_init("vacances_scolaires", context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], DATA)
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "already_configured"


async def test_config_flow_sans_donnees(hass: HomeAssistant, aioclient_mock):
    aioclient_mock.get(API, params={"select": "zones,location"}, json={"results": ZONES})
    aioclient_mock.get(API, json={"results": []})
    result = await hass.config_entries.flow.async_init("vacances_scolaires", context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"zone": "Martinique", "nom": "X"})
    assert result["type"] is FlowResultType.FORM and result["errors"] == {"zone": "no_data"}


async def test_carte_servie(hass: HomeAssistant, aioclient_mock, hass_client_no_auth):
    await _setup(hass, aioclient_mock)
    client = await hass_client_no_auth()
    resp = await client.get("/vacances_scolaires/vacances-scolaires-card.js")
    assert resp.status == 200
    assert "vacances-scolaires-card" in await resp.text()
    assert any("vacances-scolaires-card.js?v=" in url for url in hass.data["frontend_extra_module_url"].urls)
