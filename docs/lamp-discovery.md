# Lamp BLE discovery (observed 2026-12-11)

Address is withheld from public docs (stored locally in `local/`, git-ignored).

## Advertisement
- Local name: `Sunset lights`
- Advertised service UUID: `00003519-0000-1000-8000-00805f9b34fb`
- Manufacturer data (company id 0x0000), 27 bytes, observed once, meaning unknown:
  `<6 address bytes redacted>0010054c542d303600000000000001000000100000`
  (starts with the device's own address bytes (redacted); contains ASCII `LT-06`, bytes 0x4c 0x54 0x2d 0x30 0x36 — interpretation unverified)
- RSSI about -80 dBm from the desktop.

## GATT (read-only enumeration; no writes performed)
| Service | Characteristic | Handle | Properties |
|---|---|---|---|
| `0000fff0-…` (vendor) | `0000fff3-…` | 2 | write, write-without-response |
| `0000fff0-…` (vendor) | `0000fff4-…` | 4 | notify (CCCD 0x2902) |

No readable characteristics; no Device Information service exposed.

## Hypotheses (unverified)
- fff3 is likely the command channel and fff4 the notification/response channel. Must be confirmed by capturing the official app.
- Note the advertised service (0x3519) differs from the GATT service (0xfff0).

## Next
- Capture official MeRGBW app traffic (HA Green proxy or desktop) to learn command format. No commands will be written to the lamp until captured evidence exists.
