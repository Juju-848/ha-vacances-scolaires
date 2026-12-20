"""Coordinateur : lit le calendrier scolaire sur data.education.gouv.fr."""

from __future__ import annotations

from datetime import date, timedelta
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import API_URL, CONF_ZONE, DOMAIN, HISTORIQUE_JOURS, UPDATE_INTERVAL
from .parse import Vacances, a_venir, en_cours, parse_records, parse_zones

_LOGGER = logging.getLogger(__name__)
TIMEOUT = aiohttp.ClientTimeout(total=30)


CHAMPS = "description,population,start_date,end_date,annee_scolaire,zones"


async def async_fetch_vacances(hass: HomeAssistant, zone: str) -> list[Vacances]:
    """Télécharge les vacances d'une zone (depuis un peu plus d'un an).

    Chaque académie de la zone a sa ligne : le regroupement côté serveur
    ne renvoie qu'une ligne par période.
    """
    depuis = dt_util.now().date() - timedelta(days=HISTORIQUE_JOURS)
    params = {
        "refine": f'zones:"{zone}"',
        "where": f"end_date >= date'{depuis.isoformat()}'",
        "select": CHAMPS,
        "group_by": CHAMPS,
        "order_by": "start_date",
        "limit": "100",
    }
    session = async_get_clientsession(hass)
    async with session.get(API_URL, params=params, timeout=TIMEOUT) as resp:
        resp.raise_for_status()
        data = await resp.json()
    return parse_records(data.get("results") or [], dt_util.get_default_time_zone())


async def async_fetch_zones(hass: HomeAssistant) -> dict[str, list[str]]:
    depuis = dt_util.now().date() - timedelta(days=HISTORIQUE_JOURS)
    params = {
        "select": "zones,location",
        "group_by": "zones,location",
        "where": f"end_date >= date'{depuis.isoformat()}'",
        "limit": "100",
    }
    session = async_get_clientsession(hass)
    async with session.get(API_URL, params=params, timeout=TIMEOUT) as resp:
        resp.raise_for_status()
        data = await resp.json()
    return parse_zones(data.get("results") or [])


class VacancesCoordinator(DataUpdateCoordinator[list[Vacances]]):
    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.zone: str = entry.data[CONF_ZONE]

    async def _async_update_data(self) -> list[Vacances]:
        try:
            vacances = await async_fetch_vacances(self.hass, self.zone)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            if self.data:
                # Le calendrier change rarement : on garde les dates déjà connues.
                _LOGGER.warning("Calendrier scolaire injoignable, dates précédentes conservées : %s", err)
                return self.data
            raise UpdateFailed(f"Calendrier scolaire injoignable : {err}") from err
        if not vacances:
            if self.data:
                return self.data
            raise UpdateFailed(f"Aucune vacance trouvée pour la zone {self.zone}")
        return vacances

    # Calculs du jour, utilisés par les entités.
    @staticmethod
    def aujourdhui() -> date:
        return dt_util.now().date()

    def en_cours(self, jour: date | None = None) -> Vacances | None:
        return en_cours(self.data or [], jour or self.aujourdhui())

    def a_venir(self) -> list[Vacances]:
        return a_venir(self.data or [], self.aujourdhui())

    def prochaines(self) -> Vacances | None:
        return next(iter(self.a_venir()), None)

    def infos(self) -> dict[str, Any]:
        return {"zone": self.zone}
