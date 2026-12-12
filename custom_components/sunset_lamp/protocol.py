"""Frame builders for the Sunset lamp, verified experimentally (see docs/protocol.md)."""

from __future__ import annotations

WRITE_UUID = "0000fff3-0000-1000-8000-00805f9b34fb"
NOTIFY_UUID = "0000fff4-0000-1000-8000-00805f9b34fb"


def checksum(body: bytes) -> int:
    return (0xFF - sum(body)) & 0xFF


def _frame(body: bytes) -> bytes:
    return body + bytes([checksum(body)])


def power(on: bool) -> bytes:
    return _frame(bytes([0x55, 0x01, 0xFF, 0x06, 1 if on else 0]))


def rgb(red: int, green: int, blue: int) -> bytes:
    for v in (red, green, blue):
        if not 0 <= v <= 255:
            raise ValueError("channel out of range 0-255")
    return _frame(bytes([0x55, 0x03, 0xFF, 0x09, red, green, blue, 0x00]))


def brightness(percent: int) -> bytes:
    """Master brightness, one byte 0-100 (verified: dims and restores the lamp)."""
    if not 0 <= percent <= 100:
        raise ValueError("brightness out of range 0-100")
    return _frame(bytes([0x55, 0x05, 0xFF, 0x06, percent]))


def ha_to_percent(value_255: int) -> int:
    """Map HA brightness 1-255 to 1-100 %, rounding up so low values stay lit."""
    return max(1, min(100, -(-value_255 * 100 // 255)))


def percent_to_ha(percent: int) -> int:
    return max(1, round(percent * 255 / 100))


def status_request() -> bytes:
    """Status query; the frame that was tested on hardware (the lamp ignores checksums)."""
    return bytes.fromhex("5500ff05a5")


def parse_status(data: bytes) -> tuple[bool, int] | None:
    """Parse a status reply into (is_on, brightness_percent), or None if not a status reply."""
    if len(data) < 6 or data[:4] != bytes([0x56, 0x00, 0xFF, 0x0F]):
        return None
    return data[4] == 1, data[5]
