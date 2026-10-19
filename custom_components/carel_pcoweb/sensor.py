"""Capteurs Carel pCOWeb (lecture seule)."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, VARIABLES, CarelVariable
from .entity import CarelPcoWebEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    """Crée les capteurs des variables non binaires.

    Un réglage écrivable (`number=True`) est exclu : il est exposé par la
    plateforme `number`, pas ici — sinon le même registre porterait deux
    entités, dont une en lecture seule à côté d'une écrivable.
    """
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CarelPcoWebSensor(runtime.coordinators.for_variable(variable), variable, entry, runtime.description)
        for variable in VARIABLES
        if not variable.binary and not variable.number
    )


class CarelPcoWebSensor(CarelPcoWebEntity, SensorEntity):
    """Un capteur de valeur."""

    def __init__(self, coordinator, variable: CarelVariable, entry: ConfigEntry, description: str | None) -> None:
        """Initialise le capteur."""
        super().__init__(coordinator, variable, entry.entry_id, entry.data["host"], description)
        if variable.device_class:
            self._attr_device_class = SensorDeviceClass(variable.device_class)
        if variable.state_class:
            self._attr_state_class = SensorStateClass(variable.state_class)
        if variable.unit:
            self._attr_native_unit_of_measurement = variable.unit
        if variable.enums:
            self._attr_options = list(variable.enums.values())

    @property
    def native_value(self):
        """Valeur convertie (un registre simple, ou plusieurs assemblés)."""
        return self.variable.value(self.raw_map)
