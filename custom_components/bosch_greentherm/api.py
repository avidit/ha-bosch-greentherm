"""Minimal client for the Bosch Greentherm local REST API.

The heater (older WifiDongle_PB_v2 module) serves an HTTPS REST API on port 443:
  - Self-signed Bosch CA  -> certificate verification disabled.
  - HTTP Basic auth: username = gateway User ID, password = personal app password.
  - Responses are plain JSON (no payload encryption on this firmware).
  - It speaks *legacy* TLS (OpenSSL 1.0.1). Modern TLS stacks reject it unless we
    enable OP_LEGACY_SERVER_CONNECT and lower the security level. curl fails here;
    Python's ssl works, so we use a blocking http.client call inside the executor.
"""
from __future__ import annotations

import base64
import http.client
import json
import ssl
from typing import Any


class BoschAuthError(Exception):
    """Raised on HTTP 401/403 (bad credentials / not registered)."""


class BoschConnectionError(Exception):
    """Raised on network/TLS/parse failures."""


def _build_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    except Exception:  # noqa: BLE001
        pass
    try:
        ctx.set_ciphers("DEFAULT@SECLEVEL=0")
    except ssl.SSLError:
        pass
    ctx.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0)
    return ctx


class BoschGreenthermApi:
    """Blocking client; call the methods from an executor."""

    def __init__(self, host: str, user_id: str, password: str) -> None:
        self._host = host
        self._auth = base64.b64encode(f"{user_id}:{password}".encode()).decode()
        self._ctx = _build_context()

    # ---- blocking primitives (run in executor) ----
    def request(self, path: str, value: Any | None = None) -> dict[str, Any] | None:
        headers = {
            "Authorization": f"Basic {self._auth}",
            "User-Agent": "TeleHeater",
        }
        method = "GET"
        body = None
        if value is not None:
            method = "PUT"
            headers["Content-Type"] = "application/json"
            if isinstance(value, bool):
                body = json.dumps({"value": value})
            elif isinstance(value, (int, float)):
                body = json.dumps({"value": value})
            else:
                body = json.dumps({"value": str(value)})
        conn = http.client.HTTPSConnection(self._host, 443, context=self._ctx, timeout=10)
        try:
            conn.request(method, path, body=body, headers=headers)
            resp = conn.getresponse()
            raw = resp.read()
            if resp.status in (401, 403):
                raise BoschAuthError(f"HTTP {resp.status} for {path}")
            if resp.status >= 400:
                raise BoschConnectionError(f"HTTP {resp.status} for {path}")
            if not raw:
                return None
            return json.loads(raw.decode("utf-8", "ignore"))
        except (OSError, ssl.SSLError, http.client.HTTPException) as err:
            raise BoschConnectionError(str(err)) from err
        except json.JSONDecodeError as err:
            raise BoschConnectionError(f"bad JSON from {path}: {err}") from err
        finally:
            conn.close()

    def get_value(self, path: str) -> Any:
        data = self.request(path)
        return None if data is None else data.get("value")

    def get_many(self, paths: list[str]) -> dict[str, dict[str, Any] | None]:
        return {p: self.request(p) for p in paths}

    def set_value(self, path: str, value: Any) -> None:
        self.request(path, value=value)
