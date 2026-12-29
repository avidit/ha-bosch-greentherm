"""DataUpdateCoordinator for Bosch Greentherm."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import BoschAuthError, BoschConnectionError, BoschGreenthermApi
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, OPTIONAL_PATHS, POLL_PATHS

_LOGGER = logging.getLogger(__name__)


class BoschGreenthermCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any] | None]]):
    """Polls the heater and holds the latest records keyed by path."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: BoschGreenthermApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.api = api
        self.entry = entry

    async def _async_update_data(self) -> dict[str, dict[str, Any] | None]:
        try:
            return await self.hass.async_add_executor_job(
                self.api.get_many, POLL_PATHS, OPTIONAL_PATHS
            )
        except BoschAuthError as err:
            # trigger reauth flow
            raise UpdateFailed(f"Authentication failed: {err}") from err
        except BoschConnectionError as err:
            raise UpdateFailed(f"Error talking to heater: {err}") from err

    def record(self, path: str) -> dict[str, Any] | None:
        """Return the latest record dict for a path (or None)."""
        return (self.data or {}).get(path)

    def value(self, path: str) -> Any:
        rec = self.record(path)
        return None if rec is None else rec.get("value")
