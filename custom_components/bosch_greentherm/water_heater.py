"""Water heater entity for Bosch Greentherm (target temp + operation mode)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.water_heater import (
    WaterHeaterEntity,
    WaterHeaterEntityFeature,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import BoschConfigEntry
from .const import DOMAIN, PATH_OPERATION_MODE, PATH_SETPOINT
from .coordinator import BoschGreenthermCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BoschConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([BoschWaterHeater(entry.runtime_data, entry.unique_id or entry.entry_id)])


class BoschWaterHeater(CoordinatorEntity[BoschGreenthermCoordinator], WaterHeaterEntity):
    """Represents the DHW circuit as a water-heater entity."""

    _attr_has_entity_name = True
    _attr_name = None  # use the device name
    _attr_temperature_unit = UnitOfTemperature.FAHRENHEIT
    _attr_supported_features = (
        WaterHeaterEntityFeature.TARGET_TEMPERATURE
        | WaterHeaterEntityFeature.OPERATION_MODE
    )

    def __init__(self, coordinator: BoschGreenthermCoordinator, uid: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{uid}_water_heater"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, uid)},
            manufacturer="Bosch",
            model="Greentherm T9900i SE",
            name="Bosch Greentherm",
        )

    @property
    def target_temperature(self) -> float | None:
        return self.coordinator.value(PATH_SETPOINT)

    @property
    def min_temp(self) -> float:
        rec = self.coordinator.record(PATH_SETPOINT) or {}
        return float(rec.get("minValue", 95))

    @property
    def max_temp(self) -> float:
        rec = self.coordinator.record(PATH_SETPOINT) or {}
        return float(rec.get("maxValue", 180))

    @property
    def current_operation(self) -> str | None:
        return self.coordinator.value(PATH_OPERATION_MODE)

    @property
    def operation_list(self) -> list[str] | None:
        rec = self.coordinator.record(PATH_OPERATION_MODE) or {}
        return rec.get("allowedValues")

    async def async_set_temperature(self, **kwargs: Any) -> None:
        temp = kwargs.get(ATTR_TEMPERATURE)
        if temp is None:
            return
        await self.hass.async_add_executor_job(
            self.coordinator.api.set_value, PATH_SETPOINT, int(temp)
        )
        await self.coordinator.async_request_refresh()

    async def async_set_operation_mode(self, operation_mode: str) -> None:
        await self.hass.async_add_executor_job(
            self.coordinator.api.set_value, PATH_OPERATION_MODE, operation_mode
        )
        await self.coordinator.async_request_refresh()
