# Low-cost build using modules

[Español](README.es.md)

This guide explains how to build an HS-CAN, MS-CAN and SW-CAN receiver from
modules bought online, without having the GMLAN USB PCB made. It is based on the
prototype used to listen to all three buses on an Opel Astra H.

**Status as of 1 December 2026:** I have been using the prototype in
my Astra H for more than two months, powered at 5 V from a USB port on the
TS10 head unit and in listen-only mode, without any problems. After moving
MS-CAN `CS` to GPIO1 and installing the common firmware, I checked in the car
that all three buses work.

> **Experimental, listen-only build.** You will need to desolder SMD components.
> Incorrect wiring can damage the modules, the USB host or the car. Do not use it
> to transmit, and do not connect it to another car before checking its buses.

![Prototype in its case, with the USB cable and connectors for the three buses](images/prototype.jpg)

*The prototype in its case. The wire colours do not follow a code.*

![Inside the prototype on 1 December 2026](images/prototype_open.jpg)

> **Follow the diagrams, not the photo, to make the connections.** The photo
> shows the prototype with MS-CAN `CS` on GPIO1 and the MIKROE `TX`/`RX` wiring
> corrected, but not every wire can be traced in it. The added resistors cannot
> be seen because they are covered with heat-shrink tubing.

## Parts

| Quantity | Part | Check before buying |
| ---: | --- | --- |
| 1 | ESP32-C3 SuperMini | 16 pins, USB-C, and GPIO0, 1, 3, 5, 6, 7, 10 and 20 available |
| 2 | MCP2515 + TJA1050 module | **8 MHz** crystal and the layout shown in diagram 1 |
| 2 | SN65HVD230 (VP230) module | `3.3V`, `GND`, `RX` and `TX` pins |
| 1 | MIKROE-4225 Single Wire CAN Click | NCV7356D1R2G chip |
| 3 | 10 kΩ resistor | One for `TX` on each SN65HVD230 and one for `RX` on the MIKROE |

You also need thin wire, flexible CAT6 cable, heat-shrink tubing, a USB-C data cable, a connector for
the buses and a non-conductive enclosure. For soldering, you need a fine-tipped
iron, flux, desoldering braid, Kapton tape and a multimeter. Hot air makes it
much easier to remove `U1`.

The MIKROE-4225 is usually available from electronics distributors. Compare the
total price, including shipping and taxes. For generic modules, rely on the
actual chips and your measurements, not only on the listing photo: **you may
receive a different version**.

### Guide price

Listing prices checked on 30 November 2026, for building one unit:

| Part | Quantity | Unit price | Total |
| --- | ---: | ---: | ---: |
| MCP2515 + TJA1050 (AliExpress) | 2 | €2.50 | €5.00 |
| SN65HVD230 (AliExpress) | 2 | €2.42 | €4.84 |
| ESP32-C3 SuperMini with soldered pins (AliExpress, on offer) | 1 | €3.40 | €3.40 |
| **AliExpress total** | | | **€13.24** |
| MIKROE-4225 (MIKROE shop, on offer) | 1 | USD 8.80 | **USD 8.80** |

AliExpress prices include VAT, but customs duties are calculated at checkout.
**Shipping and any customs duties are not included.** The MIKROE price is in US
dollars, and the listing does not show whether it includes taxes. The 10 kΩ
resistors, cables, OBD connector, enclosure and tools are not included either.

Without the offers, the ESP32-C3 cost €4.58 (its lowest price in the previous 30
days) and the MIKROE-4225 cost USD 11.00. The total would be **€14.42 + USD
11.00**, with the same costs excluded. For comparison, see the
[PCB costs](../ORDERING_COSTS.md).

## 1. Prepare both MCP2515 modules

![TJA1050 removal and MCP2515 solder points](images/1_mcp2515_en.svg)

The MCP2515 works at 3.3 V, but the TJA1050 needs 5 V. The TJA1050 is therefore
removed and the SN65HVD230 is used instead. **Repeat these steps on both
modules:**

1. Check that the crystal is marked `8.000`.
2. Protect nearby parts with Kapton tape and apply flux to `U1`.
3. Heat all the pins of `U1` together and remove it without using force. Without
   hot air, you can carefully cut the pins and desolder them one by one.
4. Clean the pads and check that there are no shorts between them.
5. Check for continuity between these points:
   - `U1` pad 1 and MCP2515 pin 1 (`TXCAN`);
   - `U1` pad 4 and MCP2515 pin 2 (`RXCAN`).
6. Solder a thin wire **to pad 4 only**, and secure it so that it cannot pull the
   pad off. Leave **pad 1 (`TXCAN`) unconnected**, so that the MCP2515 cannot
   transmit to the car.
7. Leave `J1` without a jumper. Do not use this module's terminals or `J3`.

The notch drawn next to `U1` marks the end with pins 1 and 8. **If continuity
does not match, stop:** your module has a different layout.

## 2. Prepare both SN65HVD230 modules

![Resistor to remove from the SN65HVD230](images/2_sn65hvd230_en.svg)

Repeat these steps on both modules:

1. With no power or car connected, measure the resistance between `CANH` and
   `CANL`. If the termination resistor is fitted, it will read about 120 Ω.
2. Remove the `121` (or `120R`) resistor connected across `CANH` and `CANL`.
3. Keep the `103` resistor. Check that it connects chip pin 8 (`Rs`) to `GND`.
   According to TI, 10 kΩ at this point selects slope-control mode.
4. Measure again: it must no longer read 120 Ω, but a much higher value.
5. Do not fit a jumper between `CANH` and `CANL`.

Make these connections for each pair of modules. **Only receive is used:**

| SN65HVD230 | Chip pin | Connection |
| --- | --- | --- |
| `RX` | 4 (`R`) | `U1` pad 4 (`RXCAN`) on its MCP2515 |
| `TX` | 1 (`D`) | 3V3 through a **10 kΩ** resistor |

The resistor holds `TX` high (the recessive state), so that it is not left
floating. Do not connect `TX` to `U1` pad 1. Use one resistor per module.

Before soldering, check `TX` and `RX` for continuity to chip pins 1 and 4. If you
mount the SN65HVD230 on top of the MCP2515 module, insulate its underside.

## 3. Prepare the MIKROE-4225

![MIKROE-4225 VCC SEL selector and connections](images/3_mikroe_4225_en.svg)

> **This change is essential.** From the factory, `VCC SEL` is set to 5 V. That
> voltage can reach the `TX` pin through the pull-up resistor and damage GPIO0.

![Stock MIKROE-4225: 0 Ω resistor on the 5V side of VCC SEL](images/vcc_sel_stock.jpg)

*Stock board: the resistor marked "0" connects the centre pad to the 5V pad.*

![VCC SEL change: remove the resistor on the 5V side and bridge the 3V3 side with solder](images/vcc_sel_change.jpg)

*Red: the resistor to remove. Green: where the solder bridge goes, between the 3V3 pad and the centre pad.*

1. Remove the 0 Ω resistor that connects the centre `VCC SEL` pad to the 5V pad.
   Then **bridge the centre and 3V3 pads with solder**, as on the prototype. You
   can also solder the 0 Ω resistor there instead. If your board is already set
   to 3V3, do not change anything.

   ![VCC SEL with solder on the 3V3 side and the 5V side open](images/vcc_sel.jpg)

   *Prototype: the solder bridge is on the 3V3 side (photo rotated and sharpened in software).*

2. Check that the centre pad has continuity to the `3V3` pin, but not to `5V`.
   **Never bridge all three pads:** this would connect 5 V to 3.3 V and could
   damage the ESP32-C3 and the other modules.
3. Check for continuity from `TX` to NCV7356 pin 4, and from `RX` to pin 1. The
   names can be confusing: **`TX` is the module's output to the ESP32-C3**.
4. Make these connections:

| MIKROE-4225 | Connection |
| --- | --- |
| `TX` | GPIO0, after checking the voltage (section 5) |
| `RX` | 3V3 through a **10 kΩ** resistor; **do not connect it to GPIO4** |
| `MD0` and `MD1` | 3V3 |
| `3V3` | 3V3 |
| `GND` | GND |
| `VIN` | ESP32-C3 `5V` pin |
| `CANH` terminal | SW-CAN |
| Side `5V` pin | Not connected; it shares the same net as `VIN` |

> **A mistake already made: mixing up `TX` and `RX`.** In the first build, `TX`
> was held at 3.3 V and `RX` went to GPIO4. **No SW-CAN data was received.** On
> 19 September, this was corrected in the firmware and instructions: `TX` goes to
> **GPIO0** and `RX` to **3.3 V** through 10 kΩ. The labels describe what the module does: `TX`
> sends data to the ESP32-C3 and `RX` receives data from it. The chip pins have
> the opposite names:
>
> | MIKROE pin | NCV7356 pin | Function | Connection |
> | --- | --- | --- | --- |
> | `TX` | 4 (`RxD`) | Data received from the car | **GPIO0** |
> | `RX` | 1 (`TxD`) | Data that would be sent to the car | **3V3 through 10 kΩ** |

On my prototype, I measured
**9.95 kΩ between `RX` and 3V3**, as expected for a 10 kΩ resistor. Do not leave
any other wire connected to `RX`.

**Powering `VIN` at 5 V has worked without problems in the prototype**, which has
been installed in the Astra H for more than two months. According to onsemi, the
NCV7356 is fully specified above 6 V. Between 5 and 6 V, it lists a lower
transmit level, but this build does not transmit. Even so, this is a test of one
unit in one car. The undervoltage cut-off can be as high as 4.8 V: if you measure
less than 5 V, check the USB supply and wiring.

## 4. Connect all the modules

![Complete wiring diagram](images/4_wiring_en.svg)

| ESP32-C3 | HS-CAN MCP2515 | MS-CAN MCP2515 | Other modules |
| --- | --- | --- | --- |
| GPIO6 | `SCK` | `SCK` | — |
| GPIO7 | `SI` | `SI` | — |
| GPIO5 | `SO` | `SO` | — |
| GPIO10 | `CS` | — | — |
| GPIO3 | `INT` | — | — |
| GPIO1 | — | `CS` | — |
| GPIO20 | — | `INT` | — |
| GPIO0 | — | — | MIKROE `TX` |
| GPIO4 | — | — | **Not connected** |
| 3V3 | `VCC` | `VCC` | `3.3V` on both SN65HVD230 modules and their `TX` pins, each through its own 10 kΩ resistor; `3V3`, `MD0` and `MD1` on the MIKROE, and its `RX` pin through another 10 kΩ resistor |
| 5V | — | — | MIKROE `VIN` only |
| GND | `GND` | `GND` | `GND` on every module |

The firmware sets GPIO4 as the SW-CAN transmit pin, but it is left unconnected.
Keep the SPI wires short, insulate every joint and secure the modules so that
they cannot touch each other.

![ESP32-C3 pin row with GPIO5, 6, 7, 8, 9, 10, 20 and 21](images/esp32_pins.jpg)

*The GPIO5 to GPIO21 row, with USB on the left: 5, 6, 7, 8, 9, 10, 20 and 21.
GPIO8, GPIO9 and GPIO21 are free.*

### PCB compatibility

**Both builds use the same receive and SPI GPIOs, so they can use the same
firmware.** The PCB also connects GPIO4 to SW-CAN transmit through `JP3`; in this
build, GPIO4 is left unconnected.

## 5. Check the build without the car

With everything disconnected:

1. Check that there are no shorts between `3V3`, `5V` and `GND`.
2. Check every connection in the table above, one by one.
3. Check that neither SN65HVD230 still has 120 Ω between `CANH` and `CANL`.

Then leave **the MIKROE `TX` wire disconnected from GPIO0** and power the build
through USB-C only:

4. Measure `3V3` on every module: it must be between 3.0 and 3.6 V. `TX` on each
   SN65HVD230 must be at almost the same voltage.
5. Measure the MIKROE `VIN`, which should be about 5 V. Then measure its `TX` to
   `GND`, which **must not be higher than `3V3`**. If it is, do not connect it and
   check `VCC SEL`.
6. Disconnect USB, connect `TX` to GPIO0 and reconnect USB.
7. If anything gets hot or USB disconnects, remove power immediately.

## 6. Firmware

Firmware 1.0.1 already uses these settings. To install it, follow the
[firmware guide](../firmware/esp32c3_can_ble/README.md):

| Bus | Controller | Speed | Mode |
| --- | --- | ---: | --- |
| HS-CAN | MCP2515, 8 MHz crystal | 500 kbit/s | Listen-only |
| MS-CAN | MCP2515, 8 MHz crystal | 95.238 kbit/s | Listen-only |
| SW-CAN | ESP32-C3 TWAI | 33.333 kbit/s | Listen-only |

These speeds are for the Astra H used in testing. MS-CAN does not run at
100 kbit/s: it needs specific timing settings. Load the firmware with the buses
disconnected and `USB CDC On Boot` enabled.

As well as the firmware's listen-only mode, **this wiring prevents transmission
on all three buses**. On HS-CAN and MS-CAN, `TXCAN` is left unconnected and `TX`
on each SN65HVD230 is held at 3.3 V through 10 kΩ. On SW-CAN, the MIKROE `RX` pin
is held at 3.3 V through 10 kΩ and GPIO4 is left unconnected. Do not change these
connections.

## 7. Connect to the Opel Astra H

These pins are **only for the Astra H used in testing**. For another car, check
its documentation and buses before connecting anything.

| Bus | OBD pin | Connection |
| --- | ---: | --- |
| HS-CAN H | 6 | `CANH` on the HS-CAN SN65HVD230 |
| HS-CAN L | 14 | `CANL` on the HS-CAN SN65HVD230 |
| MS-CAN H | 3 | `CANH` on the MS-CAN SN65HVD230 |
| MS-CAN L | 11 | `CANL` on the MS-CAN SN65HVD230 |
| SW-CAN | 1 | `CANH` on the MIKROE-4225 |
| Ground | 4 and 5 | Common `GND` |
| 12 V battery | 16 | **Do not connect** |

### Cable to the OBD connector

I used a **CAT6** cable between the OBD connector, located under the
handbrake, and the glove box. It runs past the gear lever and up through the
centre console. The prototype is in the glove box, connected to a USB port on the
TS10.

| CAT6 wire | OBD pin | Connection |
| --- | ---: | --- |
| White/Orange | 6 | HS-CAN H |
| Orange | 14 | HS-CAN L |
| White/Green | 3 | MS-CAN H |
| Green | 11 | MS-CAN L |
| White/Blue | 1 | SW-CAN |
| Blue | 5 | GND |
| Brown | 4 | GND |
| White/Brown | 16 | **Not connected** |

- Keep `H` and `L` for each bus in the same twisted pair. Check every wire with a
  multimeter, because the colours may differ.
- Use **flexible (stranded)** cable: solid-core cable can break from vibration.
  Keep it as short as possible. It acts as a stub on the bus, and a long one can
  cause errors, especially on HS-CAN. I did not write down the length I installed.
- Leave the white/brown wire **disconnected at the OBD connector** and insulate
  both ends. If connected to pin 16, it will carry permanent 12 V without a fuse.
- Secure the cable away from the handbrake and gear lever mechanisms, sharp
  edges, and the airbags and their wiring.
- At the OBD end I used [this connector](https://es.aliexpress.com/item/1005010414496070.html)
  to carry the cable.

### Sharing the OBD port and the USB port

- If you use an OBD splitter (I use [this one](https://es.aliexpress.com/item/1005007095119325.html)) to connect this build and an ELM327 at the same
  time, note that the splitter does not carry MS-CAN (pins 3 and 11). You would
  have to take it from the CAN-Bus wires going to the radio. If everything goes
  in the glove box space, that is no problem: that is how mine is set up.
- I use a 5-port USB hub to connect everything to a single TS10 USB port. The hub
  accepts an external 5 V supply. When the car is switched off, the TS10 shuts
  down and stops powering its USB ports. I am considering powering the hub from
  a power bank so the dashcam keeps running longer, but **I have not tried it**:
  I want to look at the risks first.

### Power and first connection

The build is powered through USB-C only; I use a USB port on the TS10. Do not
connect the OBD 12 V supply to `VIN`, `5V` or `3V3`. Do not power the `5V` pin
from another supply while USB is connected.

1. With the car parked, switched off and its buses asleep, measure between `CANH`
   and `CANL` on HS-CAN and MS-CAN. Each pair should read about 60 Ω.
2. Connect the unpowered build and measure again. The value should not change
   noticeably. **If it drops to about 40 Ω, the build still has a 120 Ω
   termination resistor:** disconnect it and check.
3. Do not take this measurement on SW-CAN or add a 120 Ω resistor to it.
4. Test one bus at a time with the engine off: HS-CAN first, then MS-CAN and
   finally SW-CAN. Switch off the car and disconnect USB before each change.
5. If a dashboard warning appears or anything stops working, disconnect the
   build.

Use short stubs, twist each `CANH`/`CANL` pair and do not cut the car's wiring.
This build **does not have the PCB's protection** against electrostatic discharge
and voltage spikes on the buses. The prototype has been installed for more than
two months without problems, but that does not replace this protection. If you
leave it installed, insulate and secure the modules and check them regularly.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Neither MCP2515 starts | `3V3`, `GND`, `SCK`, `SI` and `SO` |
| Only the HS-CAN MCP2515 fails | `CS` on GPIO10 and `INT` on GPIO3 |
| Only the MS-CAN MCP2515 fails | `CS` on GPIO1, `INT` on GPIO20, and that the firmware uses GPIO1 for `CS` |
| HS-CAN or MS-CAN starts but receives nothing | 8 MHz crystal, speed, `RX` to `U1` pad 4, `TX` to 3.3 V through 10 kΩ, `CANH`/`CANL` and common ground |
| SW-CAN receives nothing | MIKROE `TX` and `RX` swapped (section 3), `VIN`, `MD0` and `MD1` at 3.3 V, `TX` on GPIO0, common ground and speed |
| Errors increase on a bus | Speed, ground, connections and wire length |
| HS-CAN or MS-CAN resistance drops to about 40 Ω | `121`/`120R` resistor not removed |

## Diagrams and sources

Generate the SVG diagrams with `python DIY/generate_diagrams.py`.

- The wiring, speeds and OBD pins come from the prototype and the version 1.0.1
  firmware used for testing.
- The prototype is installed and working in my car. To build it:
  - I removed `U1` from both MCP2515 modules and all the 120 Ω resistors;
  - on `VCC SEL`, I removed the 5V resistor and bridged the 3V3 pads with
    solder;
  - I connected `VIN` to the ESP32-C3 `5V` pin, powered by a USB port on the
    TS10;
  - I used CAT6 cable between the OBD connector and the glove box.
- **HS-CAN and MS-CAN transmit:** on 1 December, I checked both SN65HVD230
  modules and everything was correct: no continuity from `TX` to MCP2515 pin 1,
  about 10 kΩ between `TX` and `3.3V`, and no 120 Ω resistor between `CANH` and
  `CANL`. I did not write down the exact values.
- **SW-CAN:** on my prototype, MIKROE `TX` goes to GPIO0. `RX` goes to 3V3
  through a resistor (**I measured 9.95 kΩ**), has no continuity to GND and is
  not connected to any GPIO. There is a wire at that joint that I do not use; I
  insulated its connector with heat-shrink tubing. **Do not copy it:** if it
  touched ground, the MIKROE could transmit on SW-CAN even with the firmware in
  listen-only mode.
- Captures from 19 and 26 September, with the `TX` and `RX` wiring already
  corrected, confirmed that SW-CAN was being received.
- I worked out the module layouts from photos of the prototype and the products. **They
  may differ between versions**, so carry out every continuity check. I
  could not check the official MIKROE-4225 schematic while preparing this guide.
- [SN65HVD230 (TI)](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf)
- [MCP2515 (Microchip)](https://www.microchip.com/en-us/product/mcp2515)
- [NCV7356 (onsemi)](https://www.onsemi.com/pdf/datasheet/ncv7356-d.pdf)
- [MIKROE-4225](https://www.mikroe.com/single-wire-can-click) and its
  [schematic](https://download.mikroe.com/documents/add-on-boards/click/single_wire_can_click/single-wire-can-click-schematic-v100.pdf)
- [Replacing the TJA1050 with an SN65HVD230](https://linuxjedi.co.uk/making-a-can-bus-module-work-with-a-raspberry-pi/),
  an alternative method that solders the chip directly onto `U1`
