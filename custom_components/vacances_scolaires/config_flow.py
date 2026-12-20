"""Assistant de configuration Vacances scolaires."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    ACADEMIES_SECOURS,
    CONF_ACADEMIE,
    CONF_NOM,
    DEFAULT_ACADEMIE,
    DEFAULT_NOM,
    DOMAIN,
)
from .coordinator import async_fetch_academies, async_fetch_vacances

_LOGGER = logging.getLogger(__name__)
ERREURS_RESEAU = (aiohttp.ClientError, TimeoutError, ValueError)


class VacancesConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            academie = user_input[CONF_ACADEMIE]
            await self.async_set_unique_id(academie)
            self._abort_if_unique_id_configured()
            try:
                vacances = await async_fetch_vacances(self.hass, academie)
            except ERREURS_RESEAU:
                errors["base"] = "cannot_connect"
            else:
                if vacances:
                    return self.async_create_entry(
                        title=f"{user_input[CONF_NOM]} ({academie})", data=user_input
                    )
                errors[CONF_ACADEMIE] = "no_data"

        try:
            academies = await async_fetch_academies(self.hass)
        except ERREURS_RESEAU as err:
            _LOGGER.debug("Liste des académies indisponible : %s", err)
            academies = []
        academies = academies or ACADEMIES_SECOURS

        defaults = user_input or {}
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_ACADEMIE, default=defaults.get(CONF_ACADEMIE, DEFAULT_ACADEMIE)
                    ): SelectSelector(
                        SelectSelectorConfig(
                            options=academies,
                            mode=SelectSelectorMode.DROPDOWN,
                            custom_value=True,
                            sort=False,
                        )
                    ),
                    vol.Required(CONF_NOM, default=defaults.get(CONF_NOM, DEFAULT_NOM)): TextSelector(),
                }
            ),
            errors=errors,
        )
