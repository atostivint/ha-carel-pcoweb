"""Sélecteurs ÉCRIVABLES du contrôleur Carel pCOWeb.

Une seule entité : le **mode de fonctionnement** du régulateur (`…9839.2.1.3.6.0`,
`.3[6]`), que la liste de points Dimplex 08/2023 nomme `BA_aktiv` — « Betriebsmodus »,
R/W, bornes 0…6. Jusqu'ici, seul le couple Auto/arrêt était atteignable, par
`switch.dimplex_switch_auto` (`1`/`0`) ; les modes Vacances, Fête et 2e générateur
n'avaient aucun chemin depuis Home Assistant.

Ce que cette plateforme garantit, et qui est testé sans contrôleur :

* la porte est la même que pour `number` et `switch` : rien n'existe si
  `enable_writes` n'est pas cochée ;
* les options affichées viennent de la table `enums` du capteur `mode` — un seul
  endroit décide du sens d'un code, donc le sélecteur et le capteur ne peuvent pas
  se contredire ;
* une option inconnue est refusée avant tout envoi : aucun code non observé ne
  part vers le régulateur ;
* l'état publié est celui **lu** sur le contrôleur, jamais celui demandé, et la
  valeur **renvoyée** par la carte est comparée à celle écrite : une réponse
  `noError` sur un autre code est un refus déguisé ;
* lecture par la communauté RO (coordinateur), écriture par la communauté RW.

Rapport avec `switch.dimplex_switch_auto`, qui écrit le MÊME registre : il est
conservé tel quel (des tableaux de bord et une automatisation le citent), et les
deux entités lisent la même valeur, donc elles ne divergent pas. Le sélecteur est
la commande de référence ; l'interrupteur ne sait dire que Auto (`1`) et Été (`0`).
Voir `DECISIONS.md` § 23.
"""

from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import CarelPcoWebError
from .const import CONF_ENABLE_WRITES, DOMAIN, SELECTS, CarelVariable
from .entity import CarelPcoWebEntity, write_community, writes_enabled

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Crée les sélecteurs — rien du tout si la porte d'écriture est fermée."""
    if not writes_enabled(entry):
        _LOGGER.debug(
            "%s : écriture non armée (option %s), aucun sélecteur exposé",
            DOMAIN,
            CONF_ENABLE_WRITES,
        )
        return
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CarelPcoWebSelect(runtime, entry, variable) for variable in SELECTS
    )


class CarelPcoWebSelect(CarelPcoWebEntity, SelectEntity):
    """Le mode de fonctionnement du régulateur, écrit par SNMP avec la communauté RW."""

    def __init__(self, runtime, entry: ConfigEntry, variable: CarelVariable) -> None:
        """Initialise le sélecteur."""
        super().__init__(
            runtime.coordinators.for_variable(variable),
            variable,
            entry.entry_id,
            entry.data["host"],
            runtime.description,
        )
        self._runtime = runtime
        self._entry = entry
        self._attr_options = list(variable.select_options)
        # Dernière option CONFIRMÉE par le contrôleur à l'écriture, en attente de
        # la scrutation. Voir `current_option`.
        self._pending: str | None = None

    @property
    def current_option(self) -> str | None:
        """Mode lu sur le contrôleur.

        Après une écriture, la relecture par le coordinateur peut arriver un cycle
        plus tard (30 s par défaut). On publie donc l'option que la carte a
        **renvoyée** à l'écriture — jamais celle qui a été demandée — jusqu'à ce
        que la scrutation la confirme. Si la scrutation annonce autre chose, c'est
        elle qui gagne : la carte reste la seule autorité.

        Un code absent de la table (le refroidissement, non catalogué ici) rend
        `None`, c'est-à-dire « inconnu » : l'entité ne fabrique pas de libellé.
        """
        option = self.variable.select_option(self.raw_value)
        if self._pending is not None:
            if option == self._pending:
                self._pending = None
            else:
                return self._pending
        return option

    async def async_select_option(self, option: str) -> None:
        """Écrit le code du mode choisi, puis vérifie ce que la carte a pris."""
        try:
            raw = self.variable.select_raw(option)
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
                "changement de mode non appliqué"
            )
        _LOGGER.info(
            "%s : %s écrit à %s (mode %s)",
            self.entity_id,
            self.variable.oid,
            accepted,
            option,
        )
        # Le contrôleur a répondu : on publie SON état tout de suite (pas celui
        # demandé), puis on relance une lecture pour que la scrutation confirme.
        self._pending = self.variable.select_option(accepted)
        self.async_write_ha_state()
        await self.coordinator.async_refresh()
