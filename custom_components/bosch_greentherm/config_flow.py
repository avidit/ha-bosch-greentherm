"""Config flow for Bosch Greentherm."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
import homeassistant.helpers.config_validation as cv

from .api import BoschAuthError, BoschConnectionError, BoschGreenthermApi
from .const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_USER_ID,
    DOMAIN,
    PATH_UUID,
)


class BoschGreenthermConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the UI setup."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            api = BoschGreenthermApi(
                user_input[CONF_HOST],
                user_input[CONF_USER_ID],
                user_input[CONF_PASSWORD],
            )
            try:
                uuid = await self.hass.async_add_executor_job(api.get_value, PATH_UUID)
            except BoschAuthError:
                errors["base"] = "invalid_auth"
            except BoschConnectionError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(str(uuid or user_input[CONF_USER_ID]))
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Bosch Greentherm ({uuid})", data=user_input
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): cv.string,
                vol.Required(CONF_USER_ID): cv.string,
                vol.Required(CONF_PASSWORD): cv.string,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
