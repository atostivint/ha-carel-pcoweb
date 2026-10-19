"""Configuration de l'intégration : une étape, avec vérification réelle."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector

from .client import CarelPcoWebClient, CarelPcoWebConnectionError, CarelPcoWebError
from .const import (
    CONF_COMMUNITY,
    CONF_ENABLE_WRITES,
    CONF_PORT,
    CONF_SCAN_FAST,
    CONF_SCAN_SLOW,
    CONF_SYS_DESCR,
    CONF_WRITE_COMMUNITY,
    DEFAULT_COMMUNITY,
    DEFAULT_ENABLE_WRITES,
    DEFAULT_PORT,
    DEFAULT_SCAN_FAST,
    DEFAULT_SCAN_SLOW,
    DEFAULT_WRITE_COMMUNITY,
    DOMAIN,
    MIN_SCAN_FAST,
    NAME,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(CONF_PORT, default=DEFAULT_PORT): vol.All(int, vol.Range(min=1, max=65535)),
        vol.Optional(CONF_COMMUNITY, default=DEFAULT_COMMUNITY): str,
    }
)


def _options_schema(options: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Optional(
                CONF_SCAN_FAST, default=options.get(CONF_SCAN_FAST, DEFAULT_SCAN_FAST)
            ): vol.All(int, vol.Range(min=MIN_SCAN_FAST, max=3600)),
            vol.Optional(
                CONF_SCAN_SLOW, default=options.get(CONF_SCAN_SLOW, DEFAULT_SCAN_SLOW)
            ): vol.All(int, vol.Range(min=60, max=24 * 3600)),
            vol.Optional(
                CONF_COMMUNITY, default=options.get(CONF_COMMUNITY, DEFAULT_COMMUNITY)
            ): str,
            # --- Écriture ------------------------------------------------
            # La porte, et la communauté RW. Les deux sont dans le même
            # formulaire parce qu'elles vont ensemble : armer l'écriture sans
            # communauté d'écriture ne donne rien, et une communauté sans la
            # porte n'expose rien.
            vol.Optional(
                CONF_ENABLE_WRITES,
                default=options.get(CONF_ENABLE_WRITES, DEFAULT_ENABLE_WRITES),
            ): bool,
            vol.Optional(
                CONF_WRITE_COMMUNITY,
                default=options.get(CONF_WRITE_COMMUNITY, DEFAULT_WRITE_COMMUNITY),
            ): str,
        }
    )


class CarelPcoWebConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Assistant de configuration."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Étape unique : l'adresse du contrôleur."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            client = CarelPcoWebClient(
                host, user_input.get(CONF_COMMUNITY, DEFAULT_COMMUNITY), user_input.get(CONF_PORT, DEFAULT_PORT)
            )
            try:
                # Le moteur SNMP se prépare hors de la boucle d'événements.
                await client.async_setup()
                description, mac = await client.async_probe()
            except CarelPcoWebConnectionError as err:
                _LOGGER.debug("Sonde pCOWeb sur %s : %s", host, err)
                errors["base"] = "cannot_connect"
            except CarelPcoWebError as err:
                _LOGGER.exception("Erreur inattendue en sondant %s : %s", host, err)
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id((mac or host).lower().replace(":", ""))
                self._abort_if_unique_id_configured()
                data = dict(user_input)
                data[CONF_HOST] = host
                data[CONF_SYS_DESCR] = description[:120]
                return self.async_create_entry(title=f"{NAME} ({host})", data=data)
        return self.async_show_form(step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        """Options : cadences et communauté."""
        return CarelPcoWebOptionsFlow()


class CarelPcoWebOptionsFlow(config_entries.OptionsFlow):
    """Réglages fins des deux cadences."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Formulaire des options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init", data_schema=_options_schema(dict(self.config_entry.options))
        )
