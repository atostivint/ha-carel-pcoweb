"""Capteurs binaires Carel pCOWeb (marché/arrêt, alarmes)."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, VARIABLES, CarelVariable
from .entity import CarelPcoWebEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    """Crée les capteurs binaires."""
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CarelPcoWebBinarySensor(runtime.coordinators.for_variable(variable), variable, entry, runtime.description)
        for variable in VARIABLES
        if variable.binary
    )


class CarelPcoWebBinarySensor(CarelPcoWebEntity, BinarySensorEntity):
    """Un état logique du contrôleur."""

    def __init__(self, coordinator, variable: CarelVariable, entry: ConfigEntry, description: str | None) -> None:
        """Initialise le capteur binaire."""
        super().__init__(coordinator, variable, entry.entry_id, entry.data["host"], description)
        if variable.binary_class:
            self._attr_device_class = BinarySensorDeviceClass(variable.binary_class)

    @property
    def is_on(self) -> bool | None:
        """État logique."""
        return self.variable.is_on(self.raw_value)
