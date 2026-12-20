"""Assistant de configuration Vacances scolaires."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import CONF_NOM, CONF_ZONE, DEFAULT_NOM, DEFAULT_ZONE, DOMAIN, ZONES_SECOURS
from .coordinator import async_fetch_vacances, async_fetch_zones

_LOGGER = logging.getLogger(__name__)
ERREURS_RESEAU = (aiohttp.ClientError, TimeoutError, ValueError)


def _libelle(zone: str, academies: list[str]) -> str:
    autres = [a for a in academies if a != zone]
    return f"{zone} – {', '.join(autres)}" if autres else zone


class VacancesConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            zone = user_input[CONF_ZONE]
            await self.async_set_unique_id(zone)
            self._abort_if_unique_id_configured()
            try:
                vacances = await async_fetch_vacances(self.hass, zone)
            except ERREURS_RESEAU:
                errors["base"] = "cannot_connect"
            else:
                if vacances:
                    return self.async_create_entry(
                        title=f"{user_input[CONF_NOM]} ({zone})", data=user_input
                    )
                errors[CONF_ZONE] = "no_data"

        try:
            zones = await async_fetch_zones(self.hass)
        except ERREURS_RESEAU as err:
            _LOGGER.debug("Liste des zones indisponible : %s", err)
            zones = {}
        zones = zones or ZONES_SECOURS

        defaults = user_input or {}
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ZONE, default=defaults.get(CONF_ZONE, DEFAULT_ZONE)): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                SelectOptionDict(value=z, label=_libelle(z, a)) for z, a in zones.items()
                            ],
                            mode=SelectSelectorMode.DROPDOWN,
                            sort=False,
                        )
                    ),
                    vol.Required(CONF_NOM, default=defaults.get(CONF_NOM, DEFAULT_NOM)): TextSelector(),
                }
            ),
            errors=errors,
        )
