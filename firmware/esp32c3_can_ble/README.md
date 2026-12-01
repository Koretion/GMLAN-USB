# GMLAN USB firmware 1.0.1

[Español](README.es.md)

**Listen-only** firmware for the ESP32-C3 SuperMini. It receives HS-CAN, MS-CAN
and SW-CAN at the same time and sends the frames over USB or, when no program is
reading from USB, over Bluetooth LE. The GMLAN USB PCB and the
[module-based build](../../DIY/README.md) use the same pins.

> **Testing:** on 1 December 2026, the author reported that all three buses
> worked in an Opel Astra H using the module-based build. For the published
> `.bin`, the same code was rebuilt without local computer paths. **That exact
> file has not been tested on a board, and the firmware has not been tested on the
> PCB yet.**

## Pins

| Signal | GPIO |
| --- | ---: |
| SPI `SCK` / `MOSI` / `MISO` | 6 / 7 / 5 |
| HS-CAN `CS` / `INT` | 10 / 3 |
| MS-CAN `CS` / `INT` | **1** / 20 |
| SW-CAN receive (TWAI) | 0 |
| SW-CAN transmit (TWAI), unused | 4 |

| Bus | Controller | Speed |
| --- | --- | ---: |
| HS-CAN | MCP2515 (8 MHz) | 500 kbit/s |
| MS-CAN | MCP2515 (8 MHz) | 95.238 kbit/s |
| SW-CAN | ESP32-C3 TWAI | 33.333 kbit/s |

These speeds are for the Astra H used in testing. Change the code if your car
uses different ones.

## Safety and privacy

- All three controllers use listen-only mode, and the code does not send CAN
  frames. On the PCB, jumpers JP1–JP3 are supplied closed: remove them if you also
  want to disconnect transmit in hardware.
- **Bluetooth does not require pairing or encrypt the data.** If no program has
  the USB port open, someone nearby could connect and read the car data. It cannot
  be used to send commands to the car or update the firmware.
- The firmware can be updated over USB. SHA-256 detects damaged files, but **does
  not prove who made them**. Only download files from this repository.

## First installation

Install the firmware from source the first time, with the buses disconnected. The
release `.bin` contains **only the application**: it is not enough for a new board
and **must not be written to address `0x0`**.

1. In Arduino IDE, install **esp32 by Espressif Systems 3.3.11** and **mcp_can
   1.5.1** (Cory J. Fowler).
2. Open `esp32c3_can_ble.ino`. Choose **ESP32C3 Dev Module**, enable **USB CDC On
   Boot** and select the board's port.
3. Upload the sketch. If the port does not appear, hold `BOOT` while connecting
   USB.

You can also use Arduino CLI from the repository's main folder. Replace `COM3`
with your port:

```text
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/esp32c3_can_ble
arduino-cli upload -p COM3 --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/esp32c3_can_ble
```

## Updating

Use `esp32c3_can_ble.ino.bin` to update a compatible board from
[Astra H Launcher](https://github.com/Koretion/Astra-H-Launcher). Stop the car
before updating, and do not disconnect USB until it has finished.

SHA-256 of the published file:

```text
393579990178d85c5b1c89598fb78d865406a8b2f3a2720e26a7d450ca73fdc8
```

The launcher compares version numbers, not file contents. If a board already has
another 1.0.1 build, the launcher **will not offer this one as an update**.

## Communication

- **USB CDC:** binary records with an `A5 5A` header, type, 16-bit length, data and
  CRC16-CCITT. Numbers are little-endian. The status of all three buses is also
  sent every second.
- **Bluetooth LE:** advertised as `TS10-CAN-C3`. USB always takes priority. If
  there is too much data for Bluetooth, only known signals are sent.
- The firmware keeps the latest state of some signals in RAM. A program can
  request it over USB by sending `TS10_STATE` followed by a newline. This data is
  lost when the board is powered off.

For the exact format, see `usbRecord()`, `sendStats()` and nearby functions in
[`esp32c3_can_ble.ino`](esp32c3_can_ble.ino).

## License

Copyright © 2026 Koretion. The code in this folder is licensed under
**GPL-3.0-or-later**. Libraries keep their own licenses. See
[LICENSES.md](../../LICENSES.md).
