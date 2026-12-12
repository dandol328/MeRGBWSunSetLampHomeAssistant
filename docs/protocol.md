# Verified protocol (Sunset lamp, "Sunset lights")

Verified on hardware 2026-12-11 by observation (frames sent to `fff3`, replies on `fff4`). Initial frame layout was suggested by third-party source (see `protocol-hypotheses.md`); everything in the table below was checked on our lamp.

Frame: `55 | cmd | ff | len | payload | checksum`, checksum = `(0xFF - sum(all preceding bytes)) & 0xFF`. **The lamp does not validate it**: a colour frame with a deliberately wrong checksum (`5503ff09ff00000000`) turned it red and was acknowledged normally. We still send correct checksums.

| Function | Frame | Result |
|---|---|---|
| Off | `55 01 ff 06 00 a4` | Confirmed off |
| On | `55 01 ff 06 01 a3` | Confirmed on |
| **Brightness** | `55 05 ff 06 PP cs` (PP = 0-100 percent) | **Confirmed master dimmer** (format from a third-party README): 50, 30, 20 dimmed the lamp; 100 restored full brightness immediately in a timed test; the status reply reports the same percent. My earlier failed tests used a different two-byte format (`55 05 ff 07 VV VV cs`), which dimmed/blanked the lamp and did not restore. |

Colour frames render at the lamp's current brightness level.
| **Colour** | `55 03 ff 09 RR GG BB 00 cs` | **Confirmed RGB**: `ff000000`→red, `00ff0000`→green, `0000ff00`→blue/purple, `ff800000`→orange, `ffffff00`→white (all LEDs, slightly diffused) |

## Corrections to hypotheses
- Colour payload is **RGB bytes, not HSV**. The hypothesised hue/saturation interpretation was wrong: it only produced colours because the bytes were read as G/B levels.
- 4th payload byte: `00 00 00 ff` produced **off**; meaning unknown (kept at 00).

## Notifications (`fff4`)
Every write gets a 6-byte reply `56 <cmd> ff 06 00 XX`. `XX` varies (e.g. `23`, `25`, `27`, `29`, `a7`, `a9`) and is not yet decoded; it is not a simple checksum of the preceding bytes.

## Status query (verified)
Frame `55 00 ff 05 a5` (taken from a public third-party README, then verified on our lamp) gets reply `56 00 ff 0f <power> <brightness%> 00 … xx`. Observed: off → `5600ff0f0064000000000000000044`, on → `5600ff0f0164000000000000000045`. Byte 4 = power (00/01), byte 5 = the lamp's own brightness percent (0x64). Colour is not reported. The advertisement and the ack `XX` byte do not reflect power state (checked on vs off). The integration uses this to read power after each command and on a 5-minute poll.

## Open questions
- Meaning of 4th colour byte and the reply `XX` byte.
- Scenes/projection/speed commands.
- Connection is exclusive: the lamp stops advertising while connected, and an interrupted client may need the lamp power-cycled.

## Colour range (verified)
A 12-colour sweep (full brightness) showed the lamp is **not** limited to preset colours: arbitrary
RGB values give distinct intermediate hues (orange, lime, purple, pink, etc.). Output is not
colour-accurate, which is typical of RGB LEDs: yellow `(255,255,0)` looks greenish-yellow, cyan
looks teal, sky blue `(0,128,255)` looks blue, magenta looks pinkish. White `(255,255,255)` and
`(255,200,120)` both look white. Whether the 4th colour byte drives a separate white channel is
still untested.

## Behaviour while off (verified)
While off, colour and brightness frames get no acknowledgement and are discarded (status brightness stayed 100); after power on the lamp showed its previous colour and brightness. Power and status frames work either way. So send power on first, then colour, then brightness.

**Timing and flash (verified):** after power on the lamp briefly shows its *previous* colour and brightness (observed: a bright blue flash before the new dim green). Frames sent 0.1 s apart (on, colour, brightness) left the lamp **off** with brightness unchanged; the same sequence with 0.6 s gaps worked (status: on, 30 %). The integration uses a 0.6 s gap.
