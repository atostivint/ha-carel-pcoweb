"""Intégration Carel pCOWeb (pompe à chaleur Dimplex) — lecture, écriture sur option."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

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
    RENAMED_KEYS,
)
from .coordinator import CarelPcoWebCoordinators

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.NUMBER,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.BUTTON,
]


@dataclass
class CarelPcoWebRuntime:
    """Ce que l'entrée garde en mémoire."""

    client: CarelPcoWebClient
    coordinators: CarelPcoWebCoordinators
    description: str | None = None


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Met en place une entrée de configuration."""
    host = entry.data[CONF_HOST]
    # Avant toute création d'entité : rattacher les entités existantes aux clés
    # actuelles, pour ne pas laisser d'anciennes entités orphelines derrière un
    # renommage (et pour garder leur historique).
    _async_migrate_renamed_entities(hass, entry)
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


def _async_migrate_renamed_entities(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Donne sa clé actuelle à une entité enregistrée sous une ancienne clé.

    Sans cette reprise, un renommage de clé crée une seconde entité : la
    première devient orpheline (plus alimentée) et garde l'historique, la
    seconde repart de zéro. Ici l'entité existante est conservée telle quelle —
    même `entity_id`, donc même historique — et reçoit le nouvel identifiant
    interne. L'opération ne fait rien si l'entité n'existe pas ou si la clé
    actuelle est déjà prise (deuxième démarrage, installation neuve).
    """
    registry = er.async_get(hass)
    par_cle = {
        e.unique_id: e
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
        if e.unique_id
    }
    for ancienne, actuelle in RENAMED_KEYS.items():
        cle_ancienne = f"{entry.entry_id}_{ancienne}"
        cle_actuelle = f"{entry.entry_id}_{actuelle}"
        entite = par_cle.get(cle_ancienne)
        if entite is None or cle_actuelle in par_cle:
            continue
        registry.async_update_entity(entite.entity_id, new_unique_id=cle_actuelle)
        par_cle[cle_actuelle] = entite
        _LOGGER.info(
            "Reprise d'entité : %s (%s → %s)",
            entite.entity_id,
            ancienne,
            actuelle,
        )
