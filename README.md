# Sunset Lamp (MeRGBW BLE) for Home Assistant

Independent, reverse-engineered Home Assistant integration for the Tsrarey Sunset Lamp
Projection (BLE name `Sunset lights`, controlled by the MeRGBW app). The protocol was derived
from our own hardware testing; see [docs/protocol.md](docs/protocol.md).

**Status: experimental (0.1.0).** Not yet tested inside Home Assistant.

## Features
- On / off
- RGB colour
- Brightness (the lamp's own 0-100 % master brightness)
- Power state and brightness are read back from the lamp after each command and every 5
  minutes; colour is never reported, so it is the last colour sent

Not supported yet: scenes/effects, music mode, speed.

## Install (HACS custom repository)
1. HACS -> three-dot menu -> Custom repositories.
2. Add `https://github.com/dandol328/MeRGBWSunSetLampHomeAssistant`, category **Integration**.
3. Download "Sunset Lamp (MeRGBW BLE)" and restart Home Assistant.
4. Settings -> Devices & services: the lamp should appear as discovered; otherwise Add
   Integration -> Sunset Lamp.

Manual: copy `custom_components/sunset_lamp` into your HA `config/custom_components/`.

## Caveats
- The lamp accepts **one BLE connection at a time** and stops advertising while connected.
  The integration connects per command and disconnects. Close the MeRGBW app (and turn off
  the phone's Bluetooth) while using it.
- The lamp sometimes stops advertising after dropped connections; power-cycle it.
- Home Assistant needs a Bluetooth adapter or ESPHome Bluetooth proxy in range.
- Turning on briefly flashes the lamp's previous colour and brightness before the new values
  apply; the lamp ignores colour/brightness while off, so this can't be avoided.

## Dashboard
The light entity gives an on/off toggle in its more-info dialog. For a dedicated button, add a
card (replace the entity id with yours):

```yaml
type: vertical-stack
cards:
  - type: tile
    entity: light.front_room_sunset_light
    features:
      - type: light-brightness
    tap_action:
      action: toggle
    icon_tap_action:
      action: toggle
  - type: horizontal-stack
    cards:
      - type: button
        name: "On"
        icon: mdi:lightbulb-on
        tap_action:
          action: perform-action
          perform_action: light.turn_on
          target: {entity_id: light.front_room_sunset_light}
      - type: button
        name: "Off"
        icon: mdi:lightbulb-off
        tap_action:
          action: perform-action
          perform_action: light.turn_off
          target: {entity_id: light.front_room_sunset_light}
```

## Development
```
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m ruff check .
```
Tools: `tools/ble_discover.py` (scan/GATT), `tools/lamp_probe.py` (raw frames),
`tools/lamp_ctl.py` (standalone controller). Raw captures and device addresses stay in the
git-ignored `local/` directory.
