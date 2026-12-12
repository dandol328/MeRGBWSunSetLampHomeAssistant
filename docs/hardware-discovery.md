# Hardware discovery

Date: 2026-12-11

## Desktop (Windows)
- Python 3.15.2; project venv at `.venv` with bleak 3.1.0, pyserial 3.5, pytest, ruff (`requirements-dev.txt`).
- Bluetooth adapter: MediaTek Bluetooth Adapter (USB 0489:E124). Initially failed (code 43) with the generic Windows driver; fixed by installing the correct vendor driver. Bleak scan now works (`tools/ble_discover.py scan`).
- Wireshark is installed at `C:\Program Files\Wireshark` (tshark/dumpcap presence not yet confirmed; no Bluetooth capture interface expected on Windows without extra tooling).
- `adb` not on PATH.

## Flipper Zero
- USB serial: COM3 (VID 0483 / PID 5740), CLI at 230400 baud works (read-only `device_info`).
- Hardware: Flipper Zero rev 12; firmware 0.98.3 (Official).
- BLE radio alive; stack type 3, v1.17.3.
- Stock firmware has no general BLE scanner/sniffer; any sniffing would need custom firmware/app (requires approval).

## Next steps / decisions needed
1. Fix the desktop adapter (reinstall/update driver, toggle in Device Manager, try another USB BT dongle) — system changes, awaiting approval.
2. Capture options for the MeRGBW app: Android HCI snoop log (needs Android phone), or a dedicated nRF52840 sniffer dongle.
3. Alternative scanner: Home Assistant Green's Bluetooth proxy/adapter.
