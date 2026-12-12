"""Tiny standalone controller.

  python tools/lamp_ctl.py ADDRESS on|off
  python tools/lamp_ctl.py ADDRESS rgb R G B
  python tools/lamp_ctl.py ADDRESS brightness 0-1000
"""

from __future__ import annotations

import asyncio
import pathlib
import sys

from bleak import BleakClient

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from sunset_lamp import protocol


async def run(address: str, frame: bytes) -> None:
    async with BleakClient(address, timeout=20) as client:
        await client.start_notify(
            protocol.NOTIFY_UUID, lambda _s, d: print("RX", bytes(d).hex())
        )
        print("TX", frame.hex())
        await client.write_gatt_char(protocol.WRITE_UUID, frame, response=False)
        await asyncio.sleep(1)


def main() -> int:
    address, cmd, *args = sys.argv[1:]
    if cmd in ("on", "off"):
        frame = protocol.power(cmd == "on")
    elif cmd == "rgb":
        frame = protocol.rgb(*map(int, args))
    elif cmd == "brightness":
        frame = protocol.brightness(int(args[0]))
    else:
        print(__doc__)
        return 1
    asyncio.run(run(address, frame))
    return 0


if __name__ == "__main__":
    sys.exit(main())
