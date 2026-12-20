"""Capteurs : prochaines vacances, dates et compte à rebours."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import VacancesConfigEntry
from .coordinator import VacancesCoordinator
from .entity import VacancesEntity


def _prochaine_rentree(c: VacancesCoordinator) -> date | None:
    vac = c.en_cours() or c.prochaines()
    return vac.rentree if vac else None


def _jours_avant(c: VacancesCoordinator) -> int | None:
    if c.en_cours():
        return 0
    vac = c.prochaines()
    return (vac.debut - c.aujourdhui()).days if vac else None


@dataclass(frozen=True, kw_only=True)
class VacancesSensorDescription(SensorEntityDescription):
    value_fn: Callable[[VacancesCoordinator], Any]


SENSORS: tuple[VacancesSensorDescription, ...] = (
    VacancesSensorDescription(
        key="prochaines_vacances",
        name="Prochaines vacances",
        icon="mdi:calendar-star",
        value_fn=lambda c: (v := c.prochaines()) and v.nom,
    ),
    VacancesSensorDescription(
        key="debut_prochaines_vacances",
        name="Début des prochaines vacances",
        icon="mdi:calendar-start",
        device_class=SensorDeviceClass.DATE,
        value_fn=lambda c: (v := c.prochaines()) and v.debut,
    ),
    VacancesSensorDescription(
        key="prochaine_rentree",
        name="Prochaine rentrée",
        icon="mdi:school",
        device_class=SensorDeviceClass.DATE,
        value_fn=_prochaine_rentree,
    ),
    VacancesSensorDescription(
        key="jours_avant_vacances",
        name="Jours avant les vacances",
        icon="mdi:timer-sand",
        native_unit_of_measurement="j",
        value_fn=_jours_avant,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VacancesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    c = entry.runtime_data
    async_add_entities(VacancesSensor(c, d) for d in SENSORS)


class VacancesSensor(VacancesEntity, SensorEntity):
    entity_description: VacancesSensorDescription

    def __init__(self, coordinator: VacancesCoordinator, description: VacancesSensorDescription) -> None:
        super().__init__(coordinator, description.key, description.name)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.key != "prochaines_vacances":
            return None
        c = self.coordinator
        attrs = c.infos()
        vac = c.prochaines()
        if vac:
            attrs |= vac.as_dict() | {"jours_avant": (vac.debut - c.aujourdhui()).days}
        attrs["a_venir"] = [v.as_dict() for v in c.a_venir()]
        return attrs
