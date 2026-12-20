"""Entité de base Vacances scolaires."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, CONF_NOM, DEFAULT_NOM, DOMAIN
from .coordinator import VacancesCoordinator


class VacancesEntity(CoordinatorEntity[VacancesCoordinator]):
    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(self, coordinator: VacancesCoordinator, key: str, name: str | None) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data.get(CONF_NOM, DEFAULT_NOM),
            model=f"Académie {coordinator.academie}",
            manufacturer="Éducation nationale",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://www.education.gouv.fr/calendrier-scolaire-100148",
        )
