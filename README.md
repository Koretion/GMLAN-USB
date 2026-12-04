# GMLAN USB

**English** · [Español](README.es.md)

[![License](https://img.shields.io/badge/license-CERN--OHL--S--2.0%20%C2%B7%20GPL--3.0%20%C2%B7%20CC--BY--SA--4.0-blue.svg)](LICENSES.md)
[![Status](https://img.shields.io/badge/status-prototype%2C%20pending%20validation-orange.svg)](HARDWARE_VERIFICATION_ES.md)
[![MCU](https://img.shields.io/badge/MCU-ESP32--C3%20SuperMini-E7352C.svg?logo=espressif&logoColor=white)](ESP32C3_ORIENTATION.md)
[![Buses](https://img.shields.io/badge/buses-HS--CAN%20%C2%B7%20MS--CAN%20%C2%B7%20SW--CAN-informational.svg)](#purpose-and-hardware)
[![KiCad](https://img.shields.io/badge/KiCad-10-314CB0.svg?logo=kicad&logoColor=white)](GMLAN_USB.kicad_pro)
[![Hackaday.io](https://img.shields.io/badge/Hackaday.io-project%20page-1A1A1A.svg?logo=hackaday&logoColor=white)](https://hackaday.io/project/207566-gmlan-usb-esp32-c3-cangmlan-interface)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-support%20the%20project-FF5E5B.svg?logo=ko-fi&logoColor=white)](https://ko-fi.com/koretion)

Expansion board for an **ESP32-C3 SuperMini**, intended for developing a USB interface to **HS-CAN, MS-CAN and single-wire GMLAN (SW-CAN)**.

**Status: prototype package prepared; first-assembly validation is pending.**
J1's orientation and pinout are confirmed for the ESP32-C3 SuperMini shown:
component side visible, pins pointing down, USB-C on the left and TX jumpers on
the right. In that position the upper row starts with `5V, GND, 3V3`, matching
the PCB. It includes [listen-only firmware](firmware/esp32c3_can_ble/README.md)
compatible with [Astra H Launcher](https://github.com/Koretion/Astra-H-Launcher).
Its code has been tested in an Opel Astra H with the [module-based build](DIY/README.md),
which uses the same GPIOs. **The PCB has not yet been tested** on the bench or in
a car. Vehicle profiles and a DBC database are not included.

| J1 with USB-C on the left | Pins from left to right |
| --- | --- |
| Upper row | `5V, GND, 3V3, GPIO4, GPIO3, GPIO2 (NC), GPIO1, GPIO0` |
| Lower row | `GPIO5, GPIO6, GPIO7, GPIO8 (NC), GPIO9 (NC), GPIO10, GPIO20, GPIO21 (NC)` |

The complete locked definition is in
[ESP32-C3 SuperMini orientation](ESP32C3_ORIENTATION.md).
The manufacturer cross-check, exact channel topology and remaining physical
tests are recorded in the [Spanish hardware verification](HARDWARE_VERIFICATION_ES.md).

## Board views

![GMLAN USB 3D render with fitted components](GMLAN_USB_3D.png)

| Top | Bottom |
| --- | --- |
| ![GMLAN USB top view](GMLAN_USB_Top.png) | ![GMLAN USB bottom view](GMLAN_USB_Bottom.png) |

KiCad renders of the design, not photographs of a tested assembly. Top and bottom 3D views with components are in [GMLAN_USB_3D_Top.png](GMLAN_USB_3D_Top.png) and [GMLAN_USB_3D_Bottom.png](GMLAN_USB_3D_Bottom.png).

## Purpose and hardware

With suitable firmware, this board is intended for capturing CAN frames, forwarding them over USB and developing vehicle electronics integrations. Possible investigations include steering-wheel controls, radio, displays and vehicle status, where the messages are accessible and their encoding is known.

Integration with an Android head unit such as a TS10 requires implementing the USB protocol and decoding vehicle messages. That functionality is not included.

| Connection | Hardware | Scope |
| --- | --- | --- |
| HS-CAN, H/L | MCP2515 + TCAN3404-Q1 | Differential Classical CAN |
| MS-CAN, H/L | Second MCP2515 + TCAN3404-Q1 | Independent differential Classical CAN channel |
| SW-CAN, C/G | NCV7356 connected to the ESP32-C3 | Single-wire GMLAN and ground; requires CAN control on the ESP32 |
| USB-C | ESP32-C3 SuperMini connector | Host protocol determined by firmware |

The MCP2515 oscillators are **8 MHz**; firmware must use that frequency. Although the TCAN3404 transceivers support CAN FD, the MCP2515 controllers handle Classical CAN: **these channels do not support CAN FD frames**. The MS-CAN label does not guarantee compatibility with every medium-speed network; its physical layer must also match. No LIN, K-Line or automotive Ethernet interfaces are provided.

U3 and U4 have both `SHDN` and `STB` tied to GND, fixing normal mode without
depending on weak internal bias resistors. U5 is specifically the SOIC-8
`NCV7356D1R2G`: `VBAT` (pin 5) receives 6.57 V nominal from U6 and `MODE0`/`MODE1`
(pins 2 and 3) are driven from 3.3 V, fixing normal mode. Direct vehicle-battery
supply and high-voltage wake-up mode are not implemented. The resistance from
`LOAD` to `CANH` is nominally 6.49 kΩ (`R8 = 5.49 kΩ` plus `R9 = 1 kΩ`),
as specified by onsemi. Removing `JP3` leaves `TxD` externally undriven, but
the NCV7356's internal pull-up current source defaults it to the recessive state
in normal mode; no additional pull-up resistor is required.

The MCP2515 `INT` outputs are open-drain. R13 and R14 provide dedicated 10 kΩ
pull-ups to 3.3 V on `HS_INT` and `MS_INT`, so both lines have a defined level
from power-up without relying on ESP32 internal pull-ups.

Component references: [Microchip MCP2515](https://www.microchip.com/en-us/product/mcp2515), [TI TCAN3404-Q1](https://www.ti.com/product/TCAN3404-Q1), [onsemi NCV7356](https://www.onsemi.com/pdf/datasheet/ncv7356-d.pdf).

## Vehicle compatibility

**No vehicle models are confirmed with this board.** Compatibility depends on generation, year, equipment, wiring, physical layer, bit rate and firmware. External projects identify candidates for investigation, not guaranteed support:

| Model | External evidence | GMLAN USB status |
| --- | --- | --- |
| Opel/Vauxhall Vectra C | [arduino-gmlan](https://github.com/Afterglow/arduino-gmlan) reports SW-CAN tests using different hardware and mentions a 2003 Vectra C | Firmware adaptation and testing required |
| Vauxhall VXR8 | The same project reports GMLAN tests using different hardware | Firmware adaptation and testing required |
| Opel Astra H GTC | [MIKROE-4225](https://www.mikroe.com/single-wire-can-click), based on NCV7356 | The firmware receives all three buses with the [module-based build](DIY/README.md); **the PCB has not been tested yet** |
| Other Opel/Vauxhall or GM vehicles | The brand alone does not identify the network architecture | Unconfirmed; check documentation for the exact variant |

The linked examples are not firmware that can be installed directly on this board. Chevrolet, Cadillac, Buick, GMC, Holden, Pontiac and Saab are not automatically supported by brand association.

## Getting started

1. Identify the vehicle network, physical layer, bit rate and connection point in its technical documentation. There is no universal OBD pinout here; access at the radio connector or another harness location may be required.
2. Follow the [assembly instructions](Assembly/README.md).
3. Supply an ESP32-C3 SuperMini and plug it into P1/P2; it is excluded from the PCBA order.
4. Install the [firmware](firmware/esp32c3_can_ble/README.md). Check that its speeds match your car, and use Astra H Launcher or another compatible program.
5. Provide regulated **5 V**, a common ground and vehicle-specific wiring. **Never connect the 5V input directly to vehicle 12 V.** U6 boosts this input to a nominal 6.57 V `SW_VBAT` rail for U5. Before using SW-CAN, verify 5 V at the input and approximately 6.57 V at `SW_VBAT` under load, together with ripple and stability. I have successfully tested the NCV7356-based MIKROE-4225 more than 20 times in my Opel Astra H GTC; that validates the transceiver/use case, not yet this complete PCB.
6. Assembly delivers JP1/JP2/JP3 closed with the three caps fitted, so they cannot get lost and transmission is enabled on HS/MS/SW. To force receive-only mode on a bus, park its cap on a single pin.
7. Record model, year, engine/equipment, bus, bit rate, connection point, firmware version and verified functions.

No 120 Ω CAN termination resistors are fitted. Use the existing vehicle termination; provide suitable termination for a bench setup. Receiving frames does not by itself establish diagnostic, radio or steering-wheel-control compatibility.

## Published structure

```text
.
├── README.md / README.es.md
├── LICENSE / LICENSES.md / LICENSES/
├── ESP32C3_ORIENTATION.md
├── HARDWARE_VERIFICATION_ES.md
├── GMLAN_USB_Top.png
├── GMLAN_USB_Bottom.png
├── GMLAN_USB_3D.png / GMLAN_USB_3D_Top.png / GMLAN_USB_3D_Bottom.png
├── GMLAN_USB.kicad_sch / GMLAN_USB.kicad_pcb / GMLAN_USB.kicad_pro
├── generate_pcba_files.py / generate_manufacturing.py
├── compare_schematic_pcb.py / update_symbol_pin_types.py
├── Manufacturing/  # Gerbers, drill files and order specification
├── Assembly/       # BOM, CPL and assembly instructions
├── Enclosure/      # M3 enclosure, editable Blender source, generator and docs
├── DIY/            # Module-based build: guide, photos and diagrams
├── firmware/       # Listen-only ESP32-C3 firmware
├── ORDERING_COSTS.md / ORDERING_COSTS.es.md
├── .gitattributes
└── .gitignore
```

- [Assembly](Assembly/README.md): ordering, excluded parts, manual assembly and advance sourcing.
- [Enclosure](Enclosure/README.md): two-piece printable enclosure.
- [Ordering costs and issues](ORDERING_COSTS.md): pilot estimate, shipping to Spain and customs.
- [Low-cost build using modules](DIY/README.md): guide and diagrams for building it without the PCB.
- [Firmware](firmware/esp32c3_can_ble/README.md): installation, pins, communication and privacy.

The only canonical enclosure models are
`Enclosure/GMLAN_USB_base_M3.stl` and
`Enclosure/GMLAN_USB_lid_M3_insert.stl`. No legacy model aliases are retained.
The README files in `Assembly/` are the sole current PCBA instructions; no
parallel legacy ordering guide is kept.

Publication includes the editable KiCad and Blender sources, their generation
scripts, manufacturing deliverables, images and documentation. The `.zip`
packages are attached to each release under Releases or can be regenerated with
`generate_manufacturing.py`; `.gitignore` also excludes local state, caches and
recovery copies.

## Verification and outstanding work

- Four-layer PCB, **42.94 × 59.73 × 1.60 mm**.
- Local KiCad 10 reports dated 14 November 2026: no DRC violations or unconnected pads, and no ERC errors or warnings, with project-specific exclusions. These are design checks, not electrical or vehicle tests.
- Assembly BOM and CPL contain **58 components**, including three jumper caps
  installed manually over JP1–JP3; the ESP32-C3 is supplied separately.
- Testing the first PCB, testing the firmware on it, and vehicle compatibility records remain outstanding.
- **Licenses:** hardware CERN-OHL-S-2.0, firmware and scripts GPL-3.0-or-later and documentation
  CC-BY-SA-4.0. Details in [LICENSES.md](LICENSES.md).

## Related projects

- [Astra H Launcher](https://github.com/Koretion/Astra-H-Launcher): Android home-screen launcher for car head units, tested on a TS10 in
  an Opel Astra H. It uses this board as its recommended vehicle-data source, reading HS-CAN,
  MS-CAN and SW-CAN in listen-only mode. The projects complement each other without depending on
  each other: the board can be used with other software, and the launcher also works without it.

## Support the project

GMLAN USB is free and developed in my spare time. If it is useful to you and you would like
to help it keep growing, you can buy me a coffee on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/koretion)
