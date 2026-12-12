# Verified protocol (Sunset lamp, "Sunset lights")

Verified on hardware 2026-12-11 by observation (frames sent to `fff3`, replies on `fff4`). Initial frame layout was suggested by third-party source (see `protocol-hypotheses.md`); everything in the table below was checked on our lamp.

Frame: `55 | cmd | ff | len | payload | checksum`, checksum = `(0xFF - sum(all preceding bytes)) & 0xFF` (matches every frame we sent that worked; lamp acceptance of bad checksums not yet tested deliberately).

| Function | Frame | Result |
|---|---|---|
| Off | `55 01 ff 06 00 a4` | Confirmed off |
| On | `55 01 ff 06 01 a3` | Confirmed on |
| Opcode `05` ("brightness" per third-party source) | `55 05 ff 07 VV VV cs` | **Does not behave as master brightness on our lamp.** From full: 100→off, 500→very dim, 1000→very dim (slightly brighter). Never returned to full; RGB frames do not restore it (only the lamp's physical brightness buttons did). Semantics unknown — avoid using it. |

**Brightness strategy:** scale the RGB channel values (e.g. 50% white = `ff`→`80` per channel). Verified that RGB frames render at the lamp's current physical brightness level.
| **Colour** | `55 03 ff 09 RR GG BB 00 cs` | **Confirmed RGB**: `ff000000`→red, `00ff0000`→green, `0000ff00`→blue/purple, `ff800000`→orange, `ffffff00`→white (all LEDs, slightly diffused) |

## Corrections to hypotheses
- Colour payload is **RGB bytes, not HSV**. The hypothesised hue/saturation interpretation was wrong: it only produced colours because the bytes were read as G/B levels.
- 4th payload byte: `00 00 00 ff` produced **off**; meaning unknown (kept at 00).

## Notifications (`fff4`)
Every write gets a 6-byte reply `56 <cmd> ff 06 00 XX`. `XX` varies (e.g. `23`, `25`, `27`, `29`, `a7`, `a9`) and is not yet decoded; it is not a simple checksum of the preceding bytes.

## Status query (verified)
Frame `55 00 ff 05 a5` (taken from a public third-party README, then verified on our lamp) gets reply `56 00 ff 0f <power> <brightness%> 00 … xx`. Observed: off → `5600ff0f0064000000000000000044`, on → `5600ff0f0164000000000000000045`. Byte 4 = power (00/01), byte 5 = the lamp's own brightness percent (0x64). Colour is not reported. The advertisement and the ack `XX` byte do not reflect power state (checked on vs off). The integration uses this to read power after each command and on a 5-minute poll.

## Open questions
- Brightness opcode 05: a third-party README gives a one-byte percent payload (`55 05 ff 06 <0-100> cs`); my earlier failed tests sent two-byte values. Needs retesting.
- Meaning of 4th colour byte and the reply `XX` byte.
- Whether checksums are validated.
- Scenes/projection/speed commands.
- Connection is exclusive: the lamp stops advertising while connected, and an interrupted client may need the lamp power-cycled.
