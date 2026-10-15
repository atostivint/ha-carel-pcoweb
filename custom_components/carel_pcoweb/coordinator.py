"""Coordonne les lectures du contrôleur, en deux étages.

Un seul client est partagé : les requêtes ne partent jamais en parallèle.
Deux étages parce que ça n'a pas de sens de relire un compteur d'heures
toutes les 30 secondes sur un contrôleur ARM de 16 Mo.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import CarelPcoWebClient, CarelPcoWebError
from .const import DOMAIN, TIER_FAST, TIER_SLOW, CarelVariable, oids_for_tier

_LOGGER = logging.getLogger(__name__)


class CarelPcoWebCoordinator(DataUpdateCoordinator[dict[str, str | None]]):
    """Un étage de rafraîchissement."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: CarelPcoWebClient,
        tier: str,
        interval: int,
    ) -> None:
        """Initialise le coordinateur d'un étage."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} ({tier})",
            update_interval=timedelta(seconds=interval),
        )
        self.client = client
        self.tier = tier

    async def _async_update_data(self) -> dict[str, str | None]:
        """Lit toutes les variables de l'étage en une passe."""
        try:
            return await self.client.async_get(oids_for_tier(self.tier))
        except CarelPcoWebError as err:
            raise UpdateFailed(str(err)) from err

    def raw(self, variable: CarelVariable):
        """Valeur brute d'une variable."""
        return (self.data or {}).get(variable.oid)


class CarelPcoWebCoordinators:
    """Les deux étages, avec un client commun."""

    def __init__(self, hass: HomeAssistant, client: CarelPcoWebClient, fast: int, slow: int) -> None:
        """Initialise les deux étages."""
        self.client = client
        self.fast = CarelPcoWebCoordinator(hass, client, TIER_FAST, fast)
        self.slow = CarelPcoWebCoordinator(hass, client, TIER_SLOW, slow)

    async def async_config_entry_first_refresh(self) -> None:
        """Première lecture : l'étage lent d'abord, pour ne pas empiler deux requêtes."""
        await self.slow.async_config_entry_first_refresh()
        await self.fast.async_config_entry_first_refresh()

    def for_variable(self, variable: CarelVariable) -> CarelPcoWebCoordinator:
        """Étage auquel appartient une variable."""
        return self.slow if variable.tier == TIER_SLOW else self.fast

    async def async_shutdown(self) -> None:
        """Arrête les deux étages."""
        for coordinator in (self.fast, self.slow):
            await coordinator.async_shutdown()
