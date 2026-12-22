"""Intégration Vacances scolaires : calendrier officiel de l'Éducation nationale."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .coordinator import VacancesCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_URL = f"/{DOMAIN}/vacances-scolaires-card.js"
CARD_FILE = Path(__file__).parent / "frontend" / "vacances-scolaires-card.js"

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR, Platform.CALENDAR]

type VacancesConfigEntry = ConfigEntry[VacancesCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Sert la carte du tableau de bord et la charge dans l'interface."""
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(CARD_FILE), True)])
    integration = await async_get_integration(hass, DOMAIN)
    # Le numéro de version force le navigateur à recharger le fichier après une mise à jour
    add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: VacancesConfigEntry) -> bool:
    coordinator = VacancesCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    @callback
    def _minuit(_now) -> None:
        # Les états dépendent de la date du jour : on les recalcule à minuit.
        coordinator.async_update_listeners()

    entry.async_on_unload(async_track_time_change(hass, _minuit, hour=0, minute=0, second=5))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: VacancesConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
