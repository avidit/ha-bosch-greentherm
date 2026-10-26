# Bosch Greentherm (local) — Home Assistant integration

Local, cloud-free control of **Bosch Greentherm T9900 SE/i** tankless water heaters that use the
older Wi-Fi module (`WifiDongle_PB_v2`, the one paired via the discontinued **Bosch Water** app).
Talks directly to the heater's on-device HTTPS REST API — no Bosch cloud, no app running.

[![Open your Home Assistant instance and open this repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=avidit&repository=ha-bosch-greentherm&category=integration)
[![Open your Home Assistant instance and start setting up this integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=bosch_greentherm)

> Not affiliated with or endorsed by Bosch. Use at your own risk.

## Features
- **Water heater entity** (thermostat card): set target temperature (95–180 °F) and operation mode.
- **Sensors**: water flow, burner power, flame current, active failure, run hours, burner cycles.
- 100% local polling. Works even though the heater speaks legacy TLS (handled internally).

## Requirements
- A Greentherm with the older Wi-Fi module, **already registered** via the Bosch Water app (that's
  how you set the personal password this integration authenticates with). A factory reset clears it;
  you must re-register with the app and set a new personal password.
- The heater reachable on your LAN. Home Assistant 2024.5+.

### About the Bosch Water app
This integration does **not** need the app for day-to-day use — only to **register the heater and set
a personal password** (done once; required again only after a factory reset). The app is the now-
[discontinued "Bosch Water" app](https://play.google.com/store/apps/details?id=com.bosch.tt.dw.water.bosch)
(its successor, HomeCom Easy, needs the newer "Connect-Key" module and will not pair this older one).
Because it may no longer be downloadable, keep your **own** copy of the APK somewhere safe if you have
it. This repo intentionally does **not** redistribute the APK (it's Bosch's proprietary software).

## Install

**Home Assistant 2026.11+ (built-in Marketplace):**
1. Settings → **Marketplace** → ⋮ → **Custom repositories** → add
   `https://github.com/avidit/ha-bosch-greentherm`, type **Integration**.
2. Install **Bosch Greentherm (local)**, then restart Home Assistant.

**Older Home Assistant (HACS):**
1. HACS → ⋮ → **Custom repositories** → add the same URL, category **Integration**.
2. Install, then restart.

**Manual:** copy `custom_components/bosch_greentherm/` into your `/config/custom_components/` and restart.

Then: Settings → Devices & Services → **Add Integration** → "Bosch Greentherm".

## Configuration
The setup dialog asks for:
- **Host** — the heater's IP (e.g. `192.168.1.19`) or its mDNS name `waterheater-XXXXXX.local`
  (`XXXXXX` = last 6 hex of the heater's MAC). The mDNS name survives DHCP IP changes.
- **User ID** — the gateway **User ID** printed on the heater sticker (a 9-digit number).
- **Personal password** — the password you set in the Bosch Water app.

Tip: give the heater a DHCP reservation, or use the mDNS name, so the address stays stable.

## How it works / notes
- Transport: HTTPS on port 443, self-signed Bosch CA (verification skipped).
- Auth: HTTP Basic, `User ID` : `personal password`. Responses are plain JSON.
- The heater's TLS (OpenSSL 1.0.1) needs legacy renegotiation + a low security level; the integration
  configures Python's SSL context accordingly (`OP_LEGACY_SERVER_CONNECT`, `SECLEVEL=0`). This is why
  a plain `curl`/`rest` sensor fails but this integration works.
- Reads are polled every 30 s; writes are sent immediately then re-polled.

## Limitations
- Read coverage is the common DHW/system values; more paths can be added easily in `const.py`.
- Some sensor paths return empty on certain models (e.g. tank/outlet temp on a pure tankless unit).
- Tested against firmware `10.05.00` on a T9900i SE 199 (US).

## Credits
Protocol reverse-engineered from the Bosch Water app and native comlib. PRs welcome.
