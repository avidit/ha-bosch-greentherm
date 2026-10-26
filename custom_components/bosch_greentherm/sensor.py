"""Sensors for Bosch Greentherm."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import BoschConfigEntry
from .const import (
    DOMAIN,
    PATH_CYCLES,
    PATH_FAULT,
    PATH_FLAME,
    PATH_HOURS,
    PATH_POWER,
    PATH_WATERFLOW,
)
from .coordinator import BoschGreenthermCoordinator


@dataclass(frozen=True, kw_only=True)
class BoschSensor(SensorEntityDescription):
    path: str
    convert: Callable[[Any], Any] = lambda v: v


SENSORS: tuple[BoschSensor, ...] = (
    BoschSensor(
        key="waterflow", path=PATH_WATERFLOW, name="Water flow",
        native_unit_of_measurement="L/min", icon="mdi:water",
        state_class=SensorStateClass.MEASUREMENT, convert=float,
    ),
    BoschSensor(
        key="burner_power", path=PATH_POWER, name="Burner power",
        native_unit_of_measurement=PERCENTAGE, icon="mdi:fire",
        state_class=SensorStateClass.MEASUREMENT, convert=float,
    ),
    BoschSensor(
        key="flame_current", path=PATH_FLAME, name="Flame current",
        native_unit_of_measurement="µA", icon="mdi:flash",
        state_class=SensorStateClass.MEASUREMENT, convert=float,
    ),
    BoschSensor(
        key="active_failure", path=PATH_FAULT, name="Active failure",
        icon="mdi:alert-circle-outline",
    ),
    BoschSensor(
        key="run_hours", path=PATH_HOURS, name="Run hours",
        native_unit_of_measurement=UnitOfTime.HOURS, icon="mdi:timer-outline",
        state_class=SensorStateClass.TOTAL_INCREASING, convert=float,
    ),
    BoschSensor(
        key="cycles", path=PATH_CYCLES, name="Burner cycles",
        icon="mdi:counter",
        state_class=SensorStateClass.TOTAL_INCREASING, convert=int,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BoschConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    uid = entry.unique_id or entry.entry_id
    async_add_entities(BoschGreenthermSensor(coordinator, uid, desc) for desc in SENSORS)


class BoschGreenthermSensor(CoordinatorEntity[BoschGreenthermCoordinator], SensorEntity):
    _attr_has_entity_name = True
    entity_description: BoschSensor

    def __init__(
        self, coordinator: BoschGreenthermCoordinator, uid: str, desc: BoschSensor
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = desc
        self._attr_unique_id = f"{uid}_{desc.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, uid)},
            manufacturer="Bosch",
            model="Greentherm T9900i SE",
            name="Bosch Greentherm",
        )

    @property
    def native_value(self) -> Any:
        val = self.coordinator.value(self.entity_description.path)
        if val is None:
            return None
        try:
            return self.entity_description.convert(val)
        except (TypeError, ValueError):
            return val
