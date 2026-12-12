"""Interactive lamp probe: sends one hex frame at a time and logs fff4 notifications.

Usage: python tools/lamp_probe.py ADDRESS            (interactive prompt)
       python tools/lamp_probe.py ADDRESS 5501ff0600a4 5501ff0601a3   (send in sequence)

Frames are sent exactly as given (no checksum added); use `cs HEX` in the prompt to
compute the claimed checksum for a frame body. All traffic is logged to local/probe.log.
"""

from __future__ import annotations

import asyncio
import pathlib
import sys
import time

from bleak import BleakClient

WRITE = "0000fff3-0000-1000-8000-00805f9b34fb"
NOTIFY = "0000fff4-0000-1000-8000-00805f9b34fb"
LOG = pathlib.Path("local/probe.log")


def checksum(body: bytes) -> int:
    return (0xFF - sum(body)) & 0xFF


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line)
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


async def send(client: BleakClient, frame: bytes) -> None:
    log(f"TX {frame.hex()}")
    await client.write_gatt_char(WRITE, frame, response=False)
    await asyncio.sleep(0.7)


async def main(address: str, frames: list[str]) -> None:
    async with BleakClient(address, timeout=20) as client:
        await client.start_notify(NOTIFY, lambda _s, d: log(f"RX {bytes(d).hex()}"))
        log("connected")
        if frames:
            for h in frames:
                await send(client, bytes.fromhex(h))
                await asyncio.sleep(1.5)
            return
        loop = asyncio.get_running_loop()
        while True:
            line = (await loop.run_in_executor(None, input, "hex> ")).strip()
            if not line or line == "q":
                return
            if line.startswith("cs "):
                body = bytes.fromhex(line[3:])
                print((body + bytes([checksum(body)])).hex())
                continue
            await send(client, bytes.fromhex(line))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2:]))
