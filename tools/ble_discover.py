"""BLE discovery utility: scan for devices and enumerate GATT (read-only, no writes).

Usage:
  python tools/ble_discover.py scan [--time 10] [--name SUBSTR]
  python tools/ble_discover.py gatt ADDRESS [--read] [--out local/gatt.json]

Output written with --out should go in an ignored directory (e.g. local/).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import sys

from bleak import BleakClient, BleakScanner


async def scan(duration: float, name: str | None) -> None:
    found = await BleakScanner.discover(timeout=duration, return_adv=True)
    rows = sorted(found.values(), key=lambda x: -x[1].rssi)
    for dev, adv in rows:
        label = adv.local_name or dev.name or ""
        if name and name.lower() not in label.lower():
            continue
        print(f"{dev.address}  rssi={adv.rssi:4d}  name={label!r}")
        if adv.service_uuids:
            print(f"    services: {adv.service_uuids}")
        for cid, data in adv.manufacturer_data.items():
            print(f"    mfg 0x{cid:04x}: {data.hex()}")
        for uuid, data in adv.service_data.items():
            print(f"    svcdata {uuid}: {data.hex()}")


async def gatt(address: str, do_read: bool, out: str | None) -> None:
    result: dict = {"address": address, "services": []}
    async with BleakClient(address, timeout=20) as client:
        for svc in client.services:
            s = {"uuid": svc.uuid, "description": svc.description, "characteristics": []}
            for ch in svc.characteristics:
                c = {
                    "uuid": ch.uuid,
                    "handle": ch.handle,
                    "properties": ch.properties,
                    "descriptors": [d.uuid for d in ch.descriptors],
                }
                if do_read and "read" in ch.properties:
                    try:
                        c["value"] = (await client.read_gatt_char(ch)).hex()
                    except Exception as exc:  # noqa: BLE001
                        c["read_error"] = str(exc)
                s["characteristics"].append(c)
            result["services"].append(s)
    text = json.dumps(result, indent=2)
    print(text)
    if out:
        await asyncio.to_thread(pathlib.Path(out).write_text, text, "utf-8")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--time", type=float, default=10)
    s.add_argument("--name")
    g = sub.add_parser("gatt")
    g.add_argument("address")
    g.add_argument("--read", action="store_true", help="read readable characteristics")
    g.add_argument("--out")
    a = p.parse_args()
    if a.cmd == "scan":
        asyncio.run(scan(a.time, a.name))
    else:
        asyncio.run(gatt(a.address, a.read, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
