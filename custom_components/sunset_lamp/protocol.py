"""Frame builders for the Sunset lamp, verified experimentally (see docs/protocol.md)."""

from __future__ import annotations

WRITE_UUID = "0000fff3-0000-1000-8000-00805f9b34fb"
NOTIFY_UUID = "0000fff4-0000-1000-8000-00805f9b34fb"

BRIGHTNESS_MAX = 1000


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


def brightness(value: int) -> bytes:
    """Opcode 0x05. NOT a reliable master brightness on this lamp (see docs/protocol.md); unused."""
    if not 0 <= value <= BRIGHTNESS_MAX:
        raise ValueError("brightness out of range 0-1000")
    return _frame(bytes([0x55, 0x05, 0xFF, 0x07, value >> 8, value & 0xFF]))


def scaled_rgb(red: int, green: int, blue: int, brightness_255: int) -> bytes:
    """RGB frame with channels scaled by brightness (0-255); the verified way to dim."""
    if not 0 <= brightness_255 <= 255:
        raise ValueError("brightness out of range 0-255")
    return rgb(*(round(c * brightness_255 / 255) for c in (red, green, blue)))
