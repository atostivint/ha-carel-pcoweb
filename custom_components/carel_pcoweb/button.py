"""Boutons MOMENTANÉS du contrôleur Carel pCOWeb.

Un bouton n'a pas d'état : il envoie un ordre. Ici, l'ordre est une **impulsion**
sur un registre digital — écrire la valeur active, attendre, remettre la valeur
de repos — et non un niveau laissé en place.

C'est la différence avec l'interrupteur YAML d'origine du reset haute pression :
`switch.turn_off` écrivait `1` sur `.1[79]` et rien ne remettait jamais `0`. Le
registre restait donc dans l'état « ordre actif » jusqu'à une intervention
ultérieure, ce qui n'est pas le comportement d'un bouton poussoir.

Même porte que `number` et `switch` : la plateforme n'existe que si l'option
`enable_writes` est cochée, et l'écriture utilise la communauté RW de l'entrée.
"""

from __future__ import annotations

import asyncio
import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import CarelPcoWebError
from .const import BUTTONS, CONF_ENABLE_WRITES, DOMAIN, CarelVariable
from .entity import CarelPcoWebEntity, write_community, writes_enabled

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1

# Durée pendant laquelle la valeur active reste écrite.
#
# Ce n'est PAS une valeur constructeur : aucune source ne documente la durée
# d'un reset sur ce registre. Un second suffit à couvrir plusieurs cycles du
# programme pCO (qui relit ses variables en continu) tout en restant bref. Si le
# contrôleur s'avérait déclencher sur front, cette attente serait simplement
# inutile ; si un essai réel montrait qu'un cycle est manqué, c'est la seule
# valeur à ajuster, et elle est ici, pas dispersée dans le code.
PULSE_SECONDS = 1.0


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Crée les boutons — rien du tout si la porte d'écriture est fermée."""
    if not writes_enabled(entry):
        _LOGGER.debug(
            "%s : écriture non armée (option %s), aucun bouton exposé",
            DOMAIN,
            CONF_ENABLE_WRITES,
        )
        return
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CarelPcoWebButton(runtime, entry, variable) for variable in BUTTONS
    )


class CarelPcoWebButton(CarelPcoWebEntity, ButtonEntity):
    """Un ordre momentané : impulsion sur un registre, puis retour au repos."""

    def __init__(self, runtime, entry: ConfigEntry, variable: CarelVariable) -> None:
        """Initialise le bouton."""
        super().__init__(
            runtime.coordinators.for_variable(variable),
            variable,
            entry.entry_id,
            entry.data["host"],
            runtime.description,
        )
        self._runtime = runtime
        self._entry = entry

    async def async_press(self) -> None:
        """Écrit la valeur active, attend, puis remet la valeur de repos.

        Les deux écritures sont vérifiées sur la valeur **renvoyée** par la
        carte. Si la remise au repos échoue, l'exception le dit explicitement :
        le registre peut être resté sur la valeur active, et ce n'est pas un
        détail à taire.
        """
        active = self.variable.button_pulse_raw
        rest = self.variable.button_rest_raw

        try:
            accepted = await self._runtime.client.async_set_int(
                self.variable.oid, active, write_community(self._entry)
            )
        except CarelPcoWebError as err:
            raise HomeAssistantError(
                f"Impulsion refusée par le contrôleur : {err}"
            ) from err
        if accepted != active:
            raise HomeAssistantError(
                f"Le contrôleur a répondu {accepted} au lieu de {active} : "
                "impulsion non appliquée"
            )

        await asyncio.sleep(PULSE_SECONDS)

        try:
            released = await self._runtime.client.async_set_int(
                self.variable.oid, rest, write_community(self._entry)
            )
        except CarelPcoWebError as err:
            raise HomeAssistantError(
                f"Le registre {self.variable.oid} est resté à {active} : "
                f"remise au repos impossible ({err})"
            ) from err
        if released != rest:
            raise HomeAssistantError(
                f"Le registre {self.variable.oid} est resté à {released} "
                f"au lieu de {rest} : impulsion non refermée"
            )

        _LOGGER.info(
            "%s : impulsion %s → %s → %s sur %s",
            self.entity_id,
            active,
            rest,
            released,
            self.variable.oid,
        )
        await self.coordinator.async_refresh()
