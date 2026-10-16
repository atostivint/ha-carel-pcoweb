"""Entité de base Carel pCOWeb."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL, NAME, CarelVariable
from .coordinator import CarelPcoWebCoordinator


class CarelPcoWebEntity(CoordinatorEntity[CarelPcoWebCoordinator]):
    """Entité rattachée au contrôleur."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: CarelPcoWebCoordinator, variable: CarelVariable, entry_id: str, host: str, description: str | None) -> None:
        """Initialise l'entité."""
        super().__init__(coordinator)
        self.variable = variable
        self._attr_unique_id = f"{entry_id}_{variable.key}"
        self._attr_translation_key = variable.key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=NAME,
            manufacturer=MANUFACTURER,
            model=MODEL,
            configuration_url=f"http://{host}/config/",
            sw_version=(description or "").replace("Linux ", "").strip() or None,
        )

    @property
    def raw_value(self):
        """Valeur brute de la variable."""
        return self.coordinator.raw(self.variable)

    @property
    def raw_map(self) -> dict[str, object]:
        """Valeurs brutes de TOUS les registres de la variable.

        Un registre composite (mémoire d'alarmes) en lit plusieurs : le capteur
        assemble sa valeur à partir de cette table, pas d'un seul brut.
        """
        data = self.coordinator.data or {}
        return {oid: data.get(oid) for oid in self.variable.oids}

    @property
    def available(self) -> bool:
        """Disponible seulement si le dernier passage a réussi."""
        return super().available and self.raw_value is not None
