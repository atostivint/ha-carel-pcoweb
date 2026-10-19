"""Réglages ÉCRIVABLES du contrôleur Carel pCOWeb.

Une seule plateforme, une seule entité : le décalage parallèle de la courbe de
chauffe (registre `.3[1]`). Elle n'est créée que si l'option `enable_writes`
de l'entrée de configuration est cochée — porte fermée par défaut, et fermée
après une mise à jour de l'intégration.

Ce que cette plateforme garantit, et qui est testé sans contrôleur :

* la valeur native exposée est le NIVEAU de l'afficheur (`brut − 19`), pas la
  valeur brute du registre ;
* toute écriture est bornée avant de partir : un niveau hors 0…38 brut est
  refusé côté Home Assistant, jamais envoyé au régulateur ;
* la valeur renvoyée par le contrôleur est comparée à celle demandée, et publiée
  telle quelle : l'entité ne montre jamais un réglage que la carte n'a pas pris ;
* la lecture de contrôle passe par le coordinateur (communauté RO), l'écriture
  par la communauté RW : les deux chemins ne se croisent pas.
"""

from __future__ import annotations

import logging

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import CarelPcoWebError
from .const import (
    CONF_ENABLE_WRITES,
    CONF_WRITE_COMMUNITY,
    DEFAULT_ENABLE_WRITES,
    DEFAULT_WRITE_COMMUNITY,
    DOMAIN,
    VARIABLES,
    CarelVariable,
)
from .entity import CarelPcoWebEntity

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1


def writes_enabled(entry: ConfigEntry) -> bool:
    """L'écriture est-elle armée sur cette entrée de configuration ?

    Fonction à part pour que la porte soit vérifiable en un seul endroit — et
    testable sans Home Assistant.
    """
    return bool(entry.options.get(CONF_ENABLE_WRITES, DEFAULT_ENABLE_WRITES))


def write_community(entry: ConfigEntry) -> str:
    """Communauté RW de l'entrée (distincte de la communauté de lecture)."""
    return entry.options.get(CONF_WRITE_COMMUNITY, DEFAULT_WRITE_COMMUNITY)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Crée les réglages écrivables — rien du tout si la porte est fermée."""
    if not writes_enabled(entry):
        _LOGGER.debug(
            "%s : écriture non armée (option %s), aucun réglage exposé",
            DOMAIN,
            CONF_ENABLE_WRITES,
        )
        return
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CarelPcoWebNumber(runtime, entry, variable)
        for variable in VARIABLES
        if variable.number
    )


class CarelPcoWebNumber(CarelPcoWebEntity, NumberEntity):
    """Un réglage du régulateur, écrit par SNMP avec la communauté RW."""

    _attr_mode = NumberMode.BOX

    def __init__(self, runtime, entry: ConfigEntry, variable: CarelVariable) -> None:
        """Initialise le réglage."""
        super().__init__(
            runtime.coordinators.for_variable(variable),
            variable,
            entry.entry_id,
            entry.data["host"],
            runtime.description,
        )
        self._runtime = runtime
        self._entry = entry
        # Dernière valeur CONFIRMÉE par le contrôleur à l'écriture, en attente de
        # la scrutation. Voir `native_value`.
        self._pending: float | None = None
        self._attr_native_min_value = variable.number_min
        self._attr_native_max_value = variable.number_max
        self._attr_native_step = variable.number_step
        if variable.unit:
            self._attr_native_unit_of_measurement = variable.unit

    @property
    def native_value(self) -> float | None:
        """Niveau affiché, tel que l'écran du régulateur le montre.

        Après une écriture, la relecture par le coordinateur peut arriver jusqu'à
        un cycle de scrutation plus tard (30 s par défaut, mesuré le 19/10/2026 :
        l'entité restait sur l'ancienne valeur et l'interface semblait revenir en
        arrière alors que le régulateur avait pris la consigne). On publie donc la
        valeur que le contrôleur a **renvoyée** à l'écriture — jamais celle qui a
        été demandée — jusqu'à ce que la scrutation la confirme. Si la scrutation
        annonce autre chose, c'est elle qui gagne : la carte reste la seule
        autorité.
        """
        value = self.variable.number_value(self.raw_value)
        if self._pending is not None:
            if value == self._pending:
                self._pending = None
            else:
                return self._pending
        return value

    async def async_set_native_value(self, value: float) -> None:
        """Écrit un niveau dans le régulateur, puis vérifie ce qu'il a pris."""
        try:
            raw = self.variable.number_raw(value)
        except (TypeError, ValueError) as err:
            raise HomeAssistantError(str(err)) from err

        try:
            accepted = await self._runtime.client.async_set_int(
                self.variable.oid, raw, write_community(self._entry)
            )
        except CarelPcoWebError as err:
            raise HomeAssistantError(
                f"Écriture refusée par le contrôleur : {err}"
            ) from err

        if accepted != raw:
            raise HomeAssistantError(
                f"Le contrôleur a répondu {accepted} au lieu de {raw} : "
                "réglage non appliqué"
            )
        _LOGGER.info(
            "%s : %s écrit à %s (niveau %s)",
            self.entity_id,
            self.variable.oid,
            accepted,
            value,
        )
        # Le contrôleur a répondu : on publie SA valeur tout de suite (pas celle
        # demandée), puis on relance une lecture pour que la scrutation confirme.
        self._pending = self.variable.number_value(accepted)
        self.async_write_ha_state()
        await self.coordinator.async_refresh()
