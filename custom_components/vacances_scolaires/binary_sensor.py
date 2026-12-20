"""Capteurs binaires : vacances aujourd'hui / demain."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import VacancesConfigEntry
from .coordinator import VacancesCoordinator
from .entity import VacancesEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VacancesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    c = entry.runtime_data
    async_add_entities([VacancesBinary(c, "en_cours", "En cours", 0), VacancesBinary(c, "demain", "Demain", 1)])


class VacancesBinary(VacancesEntity, BinarySensorEntity):
    def __init__(self, coordinator: VacancesCoordinator, key: str, name: str, decalage: int) -> None:
        super().__init__(coordinator, key, name)
        self._decalage = decalage
        self._attr_icon = "mdi:beach" if decalage == 0 else "mdi:calendar-arrow-right"

    def _vacances(self):
        jour = self.coordinator.aujourdhui() + timedelta(days=self._decalage)
        return self.coordinator.en_cours(jour)

    @property
    def is_on(self) -> bool:
        return self._vacances() is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = self.coordinator.infos()
        vac = self._vacances()
        if vac is None:
            return attrs | {"vacances": None}
        attrs |= {"vacances": vac.nom, "debut": vac.debut.isoformat(), "rentree": vac.rentree.isoformat()}
        if self._decalage == 0:
            attrs["jours_avant_rentree"] = (vac.rentree - self.coordinator.aujourdhui()).days
        return attrs
