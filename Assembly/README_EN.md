# PCB ordering and assembly

This directory contains the final package required to manufacture and assemble
the GMLAN USB board. The BOM and CPL contain 58 components, including the
three jumper caps for manual installation over JP1-JP3.

> **J1 orientation confirmed:** later install the ESP32-C3 SuperMini with its
> component side visible, pins pointing down, USB-C on the left and TX jumpers
> on the right. Viewed left to right, the upper row starts with `5V, GND, 3V3`,
> matching J1's wiring.

See the complete mounting and pinout contract in
[ESP32-C3 SuperMini orientation](../ESP32C3_ORIENTATION.md).

## Files

| File | Purpose |
| --- | --- |
| `GMLAN_USB_GERBERS.zip` | PCB Gerber and drill upload |
| `GMLAN_USB_JLCPCB_BOM.csv` | PCBA bill of materials |
| `GMLAN_USB_JLCPCB_CPL.csv` | Component positions, side and rotation |
| `GMLAN_USB_MANUAL_ASSEMBLY.csv` | Manual insertion of the three jumper caps |
| `GMLAN_USB_GLOBAL_SOURCING.csv` | Parts requiring advance sourcing |
| `GMLAN_USB_DNP.csv` | Items the assembler must not fit |

The `.zip` files are not stored in the repository: download them from the
matching release under Releases or build them with `generate_manufacturing.py`.

## Recommended PCB configuration

- Material: FR-4 TG155.
- Layers: 4, ordered `F.Cu / In1.Cu primarily GND / In2.Cu primarily 3V3 / B.Cu`; both inner layers contain local corridors for other nets.
- Nominal dimensions: 42.94 × 59.73 mm.
- Thickness: 1.60 mm.
- Outer copper: 1 oz; inner copper: 0.5 oz.
- Green solder mask and white silkscreen.
- Recommended finish: ENIG; lead-free HASL is an acceptable alternative.
- Tented vias, no controlled impedance and no inner-layer reversal.
- Request full electrical testing and production-file confirmation for the
  first order.

## Files to upload

1. Upload `GMLAN_USB_GERBERS.zip` for PCB fabrication.
2. Select single-sided PCBA: every component is fitted on the top side.
3. Upload `GMLAN_USB_JLCPCB_BOM.csv` as the BOM.
4. Upload `GMLAN_USB_JLCPCB_CPL.csv` as the CPL/placement file.
5. Review the manual assembly, DNP and Global Sourcing lists before payment.

## Assembly scope

- Assemble exactly the 58 components present in both BOM and CPL.
- Every component, including U6, L2, D4, C17, C18, C19, R11, R12, R13 and R14, is fitted on
  the top side.
- `J1`, the ESP32-C3 SuperMini, is client supplied and **must not be fitted**.
- `P1` and `P2` must be fitted. They are two 1×8, 2.54 mm-pitch, 8.5 mm-high
  female sockets into which the owner plugs `J1` after assembly.
- `J3`, `J4`, `J5`, `JP1`, `JP2` and `JP3` require THT soldering. Their selected
  part codes are listed for wave assembly; select that process in the order.
- The verified `J3–J5` footprint uses 3.50 mm pitch, a Ø1.20 mm drill and a
  Ø2.00 mm pad for the `JL124D-35002G01`'s 0.80 x 0.50 mm leads; fabrication
  and courtyard outlines represent its 7.0 x 7.5 mm body.
- After soldering the three `JP` headers, fit three black `X2541-A1NIB`
  (`C2938578`) jumper caps on JP1, JP2 and JP3. Deliver all three jumpers
  closed, with HS-CAN, MS-CAN and SW-CAN transmission enabled.
- `H1` is an isolated 3.20 mm NPTH mechanical hole, not a component.

## Text for the order remarks

> J1 is a client-supplied plug-in ESP32-C3 SuperMini and must not be supplied
> or fitted. Wave/manual-solder P1 and P2
> (KH-2.54FH-1X8P-H8.5, C2905417) into the two 8-hole rows intended for J1, so
> the owner can plug the module in later. Also wave/manual-solder J3, J4 and J5
> (3.50 mm screw terminals) and JP1, JP2 and JP3 (2.54 mm pin headers). After
> soldering, fit three X2541-A1NIB (LCSC C2938578) black 2.54 mm jumper caps
> on JP1, JP2 and JP3. Deliver all three jumpers CLOSED (TX enabled).
> H1 is an isolated 3.20 mm NPTH
> hole. Do not substitute any IC, TVS diode, crystal or inductor without
> approval. Do not swap the two inner copper layers.

## Review before payment

- Confirm that BOM/CPL contain exactly 58 components. `JPC1–JPC3` share the
  JP1–JP3 centroids because they are fitted over the headers after soldering.
- Confirm that `J1` is absent from component matching and placement.
- Confirm that `P1` and `P2` are centred on the two eight-hole rows.
- CPL coordinates, side and rotation are exported directly from the PCB and
  its 58 designators match the BOM. Pinouts and physical pad 1 for `U1–U6` and
  `D1–D4` are checked in KiCad. Still inspect them in JLCPCB's viewer because
  its library may apply an angular offset relative to KiCad.
- The generator applies the offsets audited in JLCPCB's viewer: U1/U3/U5 are
  270°, U2/U4/U6 are 90°, D1/D2 are 0°, D3 is 180°, D4 is 180°, and JP1–JP3
  are 0°. Use pin-1 dots and D4's cathode stripe to verify them.
- Confirm that C11 is shown as 0805 and D4 as SOD-323; do not accept an
  automatic package substitution even when its electrical value matches.
- Confirm that all 58 CPL components are top-side and none is bottom-side.
- Pre-order the items in `GMLAN_USB_GLOBAL_SOURCING.csv` and do not accept
  automatic parametric substitutions.

For the first build, order five assembled boards, electrically validate one,
then proceed with larger quantities.
