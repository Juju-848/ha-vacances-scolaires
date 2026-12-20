"""Intégration Vacances scolaires : calendrier officiel de l'Éducation nationale."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_change

from .coordinator import VacancesCoordinator

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR, Platform.CALENDAR]

type VacancesConfigEntry = ConfigEntry[VacancesCoordinator]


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
