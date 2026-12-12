# Verified protocol (Sunset lamp, "Sunset lights")

Verified on hardware 2026-12-11 by observation (frames sent to `fff3`, replies on `fff4`). Initial frame layout was suggested by third-party source (see `protocol-hypotheses.md`); everything in the table below was checked on our lamp.

Frame: `55 | cmd | ff | len | payload | checksum`, checksum = `(0xFF - sum(all preceding bytes)) & 0xFF` (matches every frame we sent that worked; lamp acceptance of bad checksums not yet tested deliberately).

| Function | Frame | Result |
|---|---|---|
| Off | `55 01 ff 06 00 a4` | Confirmed off |
| On | `55 01 ff 06 01 a3` | Confirmed on |
| Brightness | `55 05 ff 07 VV VV cs` (0–1000, big-endian) | Changes brightness; effect small when colour layer already dim — needs cleaner test |
| **Colour** | `55 03 ff 09 RR GG BB 00 cs` | **Confirmed RGB**: `ff000000`→red, `00ff0000`→green, `0000ff00`→blue/purple, `ff800000`→orange, `ffffff00`→white (all LEDs, slightly diffused) |

## Corrections to hypotheses
- Colour payload is **RGB bytes, not HSV**. The hypothesised hue/saturation interpretation was wrong: it only produced colours because the bytes were read as G/B levels.
- 4th payload byte: `00 00 00 ff` produced **off**; meaning unknown (kept at 00).

## Notifications (`fff4`)
Every write gets a 6-byte reply `56 <cmd> ff 06 00 XX`. `XX` varies (e.g. `23`, `25`, `27`, `29`, `a7`, `a9`) and is not yet decoded; it is not a simple checksum of the preceding bytes.

## Open questions
- Brightness semantics (separate from RGB scaling?).
- Meaning of 4th colour byte and the reply `XX` byte.
- Whether checksums are validated.
- Scenes/projection/speed commands.
- Connection is exclusive: the lamp stops advertising while connected, and an interrupted client may need the lamp power-cycled.
