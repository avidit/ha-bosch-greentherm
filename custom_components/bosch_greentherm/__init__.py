"""The Bosch Greentherm (local API) integration."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .api import BoschGreenthermApi
from .const import CONF_HOST, CONF_PASSWORD, CONF_USER_ID, DOMAIN
from .coordinator import BoschGreenthermCoordinator

PLATFORMS: list[Platform] = [Platform.WATER_HEATER, Platform.SENSOR]

type BoschConfigEntry = ConfigEntry[BoschGreenthermCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: BoschConfigEntry) -> bool:
    """Set up from a config entry."""
    api = BoschGreenthermApi(
        entry.data[CONF_HOST],
        entry.data[CONF_USER_ID],
        entry.data[CONF_PASSWORD],
    )
    coordinator = BoschGreenthermCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BoschConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
