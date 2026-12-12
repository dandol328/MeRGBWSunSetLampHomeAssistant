# Protocol hypotheses from third-party source

Source: github.com/777Timo/MeRgbW-ble-HA (MIT), `custom_components/hexagon_ble/const.py`, read with the project owner's approval on 2026-12-11. It targets a different lamp model ("Hexagon"); owner reports on/off work but colour commands do not work on the Sunset lamp.

**Status: UNVERIFIED on our lamp. Nothing below has been sent to our hardware.** Our own observations (`lamp-discovery.md`) confirm only the same write/notify UUIDs (`fff3` write, `fff4` notify).

## Frame format (claimed)
`55 | cmd | ff | len/type | payload... | checksum`, checksum = `(0xFF - sum(preceding bytes)) & 0xFF`.

| Function | Claimed frame |
|---|---|
| On | `55 01 ff 06 01 a3` |
| Off | `55 01 ff 06 00 a4` |
| Colour (HSV) | `55 03 ff 09 HH HH SS SS cs` — hue 0–360, sat 0–1000, uint16 big-endian |
| Brightness | `55 05 ff 07 VV VV cs` — 0–1000 |
| Scene | `55 06 ff 07 II II cs` |
| Scene speed | `55 0f ff 06 SS cs` (0 = fastest) |
| Music mode | `55 07 ff 06 II cs` (1–6) |
| Music sensitivity | `55 08 ff 06 PP cs` (0–100) |

## Known/likely issue
Colour likely differs on the Sunset lamp (different colour model or opcode). To be determined by experiment (e.g. try RGB vs HSV payloads, watch `fff4` notifications) or by capturing the official app.
