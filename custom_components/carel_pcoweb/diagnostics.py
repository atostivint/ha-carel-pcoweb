"""Données de diagnostic, sans secret."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_COMMUNITY, DOMAIN


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """Renvoie l'état sans la communauté SNMP."""
    runtime = hass.data[DOMAIN][entry.entry_id]
    redacted = {k: ("**REDACTED**" if k == CONF_COMMUNITY else v) for k, v in entry.data.items()}
    return {
        "entry": {"data": redacted, "options": dict(entry.options)},
        "description": runtime.description,
        "fast_tier": dict(runtime.coordinators.fast.data or {}),
        "slow_tier": dict(runtime.coordinators.slow.data or {}),
        "last_update_ok": runtime.coordinators.fast.last_update_success,
    }
