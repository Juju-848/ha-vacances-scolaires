"""Calendrier des vacances scolaires (évènements sur la journée entière)."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import VacancesConfigEntry
from .coordinator import VacancesCoordinator
from .entity import VacancesEntity
from .parse import Vacances


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VacancesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([VacancesCalendar(entry.runtime_data)])


class VacancesCalendar(VacancesEntity, CalendarEntity):
    _attr_icon = "mdi:calendar-blank-multiple"

    def __init__(self, coordinator: VacancesCoordinator) -> None:
        super().__init__(coordinator, "calendrier", None)

    def _event(self, vac: Vacances) -> CalendarEvent:
        return CalendarEvent(
            start=vac.debut,
            end=vac.rentree,  # date de fin exclusive : la rentrée n'est pas incluse
            summary=vac.nom,
            description=(
                f"Académie {self.coordinator.academie} – "
                f"reprise des cours le {vac.rentree.strftime('%d/%m/%Y')}"
            ),
            uid=f"{self.coordinator.academie}-{vac.annee_scolaire}-{vac.nom}",
        )

    @property
    def event(self) -> CalendarEvent | None:
        vac = self.coordinator.en_cours() or self.coordinator.prochaines()
        return self._event(vac) if vac else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        debut, fin = start_date.date(), end_date.date()
        return [
            self._event(v)
            for v in self.coordinator.data or []
            if v.debut <= fin and v.rentree > debut
        ]
