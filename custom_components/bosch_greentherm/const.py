"""Constants for the Bosch Greentherm (local API) integration."""
from __future__ import annotations

DOMAIN = "bosch_greentherm"

CONF_HOST = "host"
CONF_USER_ID = "user_id"
CONF_PASSWORD = "password"

DEFAULT_SCAN_INTERVAL = 30  # seconds

USER_AGENT = "TeleHeater"

# Paths polled on every update (relative to https://<host>)
PATH_UUID = "/gateway/uuid"
PATH_FIRMWARE = "/gateway/versionFirmware"
PATH_SETPOINT = "/dhwCircuits/dhw1/manualsetpoint"
PATH_OPERATION_MODE = "/dhwCircuits/dhw1/operationmode"
PATH_WATERFLOW = "/dhwCircuits/dhw1/waterflow"
PATH_POWER = "/heatSources/hs1/actualpower"
PATH_FLAME = "/heatSources/hs1/flamecurrent"
PATH_FAULT = "/heatSources/hs1/activefailure"
PATH_HOURS = "/system/numberhours"
PATH_CYCLES = "/system/numbercycles"

# Paths fetched each poll
POLL_PATHS = [
    PATH_SETPOINT,
    PATH_OPERATION_MODE,
    PATH_WATERFLOW,
    PATH_POWER,
    PATH_FLAME,
    PATH_FAULT,
    PATH_HOURS,
    PATH_CYCLES,
]

# Paths the heater may answer with HTTP 5xx; a failure here must not fail the poll
OPTIONAL_PATHS = frozenset({PATH_HOURS, PATH_CYCLES})
