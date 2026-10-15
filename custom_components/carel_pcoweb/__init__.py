"""Intégration Carel pCOWeb (pompe à chaleur Dimplex) — lecture seule."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .client import CarelPcoWebClient
from .const import (
    CONF_COMMUNITY,
    CONF_HOST,
    CONF_PORT,
    CONF_SCAN_FAST,
    CONF_SCAN_SLOW,
    CONF_SYS_DESCR,
    DEFAULT_COMMUNITY,
    DEFAULT_PORT,
    DEFAULT_SCAN_FAST,
    DEFAULT_SCAN_SLOW,
    DOMAIN,
)
from .coordinator import CarelPcoWebCoordinators

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]


@dataclass
class CarelPcoWebRuntime:
    """Ce que l'entrée garde en mémoire."""

    client: CarelPcoWebClient
    coordinators: CarelPcoWebCoordinators
    description: str | None = None


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Met en place une entrée de configuration."""
    host = entry.data[CONF_HOST]
    client = CarelPcoWebClient(
        host,
        entry.options.get(CONF_COMMUNITY, entry.data.get(CONF_COMMUNITY, DEFAULT_COMMUNITY)),
        entry.options.get(CONF_PORT, entry.data.get(CONF_PORT, DEFAULT_PORT)),
    )
    coordinators = CarelPcoWebCoordinators(
        hass,
        client,
        entry.options.get(CONF_SCAN_FAST, DEFAULT_SCAN_FAST),
        entry.options.get(CONF_SCAN_SLOW, DEFAULT_SCAN_SLOW),
    )
    # Moteur SNMP prêt avant la première lecture (les MIB pysnmp se chargent
    # hors de la boucle d'événements, une seule fois).
    await client.async_setup()
    await coordinators.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = CarelPcoWebRuntime(
        client=client,
        coordinators=coordinators,
        description=entry.data.get(CONF_SYS_DESCR),
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Décharge une entrée."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        runtime: CarelPcoWebRuntime = hass.data[DOMAIN].pop(entry.entry_id)
        await runtime.coordinators.async_shutdown()
    return unloaded


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Recharge l'entrée quand les options changent."""
    await hass.config_entries.async_reload(entry.entry_id)
