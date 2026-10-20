"""Commutateurs ÉCRIVABLES du contrôleur Carel pCOWeb.

Reprise des deux interrupteurs `platform: snmp` de `/config/switch.yaml`, qui
écrivaient déjà sur le contrôleur avec la communauté RW `carel` — mais depuis le
cœur de Home Assistant, avec ses limites : pas de relecture, pas de porte
d'écriture, et un chargement de MIB bloquant au démarrage. Ici :

* la porte est la même que pour `number` : rien n'existe si `enable_writes`
  n'est pas cochée ;
* l'état publié est celui **lu** sur le contrôleur, jamais celui demandé ;
* après une écriture, la valeur **renvoyée** par la carte est comparée à celle
  envoyée, puis publiée en attendant la scrutation suivante ;
* les `entity_id` du YAML sont réattribués (`switch.dimplex_switch_auto`,
  `switch.dimplex_switch_highpressure_reset`) pour que les tableaux de bord et
  l'automatisation « Alarme HP Dimplex » continuent de fonctionner tels quels ;
* l'inversion du reset HP (`on` = 0, `off` = 1) est conservée : c'est la
  convention du YAML d'origine, pas une erreur de signe.
"""

from __future__ import annotations

import logging

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import CarelPcoWebError
from .const import CONF_ENABLE_WRITES, DOMAIN, SWITCHES, CarelVariable
from .entity import CarelPcoWebEntity, write_community, writes_enabled

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Crée les commutateurs — rien du tout si la porte d'écriture est fermée."""
    if not writes_enabled(entry):
        _LOGGER.debug(
            "%s : écriture non armée (option %s), aucun commutateur exposé",
            DOMAIN,
            CONF_ENABLE_WRITES,
        )
        return
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CarelPcoWebSwitch(runtime, entry, variable) for variable in SWITCHES
    )


class CarelPcoWebSwitch(CarelPcoWebEntity, SwitchEntity):
    """Un commutateur du régulateur, écrit par SNMP avec la communauté RW."""

    def __init__(self, runtime, entry: ConfigEntry, variable: CarelVariable) -> None:
        """Initialise le commutateur."""
        super().__init__(
            runtime.coordinators.for_variable(variable),
            variable,
            entry.entry_id,
            entry.data["host"],
            runtime.description,
        )
        self._runtime = runtime
        self._entry = entry
        # État CONFIRMÉ par le contrôleur à l'écriture, en attente de la
        # scrutation. Voir `is_on`.
        self._pending: bool | None = None
        # `entity_id` historique : les cartes du tableau de bord et
        # l'automatisation HP le citent en dur.
        if variable.legacy_entity_id:
            self.entity_id = variable.legacy_entity_id

    @property
    def is_on(self) -> bool | None:
        """État lu sur le contrôleur.

        Après une écriture, la relecture par le coordinateur peut arriver un
        cycle plus tard (l'étage lent du reset HP est à 5 min). On publie donc
        l'état que la carte a **renvoyé** à l'écriture, jamais celui demandé,
        jusqu'à ce que la scrutation le confirme. Si la scrutation annonce
        autre chose, c'est elle qui gagne : la carte reste la seule autorité.
        """
        state = self.variable.is_switch_on(self.raw_value)
        if self._pending is not None:
            if state == self._pending:
                self._pending = None
            else:
                return self._pending
        return state

    async def async_turn_on(self, **kwargs) -> None:
        """Écrit la valeur brute « allumé » du registre."""
        await self._async_write(True)

    async def async_turn_off(self, **kwargs) -> None:
        """Écrit la valeur brute « éteint » du registre."""
        await self._async_write(False)

    async def _async_write(self, turn_on: bool) -> None:
        """Écrit, vérifie la réponse, publie l'état relu puis rafraîchit."""
        raw = self.variable.switch_raw(turn_on)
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
                "commutation non appliquée"
            )
        _LOGGER.info(
            "%s : %s écrit à %s (%s)",
            self.entity_id,
            self.variable.oid,
            accepted,
            "allumé" if turn_on else "éteint",
        )
        # Le contrôleur a répondu : on publie SON état tout de suite (pas celui
        # demandé), puis on relance une lecture pour que la scrutation confirme.
        self._pending = self.variable.is_switch_on(accepted)
        self.async_write_ha_state()
        await self.coordinator.async_refresh()
