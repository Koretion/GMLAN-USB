# Printable enclosure

Final two-piece enclosure for the 42.94 × 59.73 × 1.60 mm GMLAN USB board. In
the reference orientation, the ESP32-C3 is at the rear, the CAN terminals are
at the front and USB-C is on the left side.

![Enclosure preview](GMLAN_USB_enclosure_preview.png)

## Files

| File | Purpose |
| --- | --- |
| `GMLAN_USB_base_M3.stl` | M3 base without snap tabs |
| `GMLAN_USB_lid_M3_insert.stl` | Lid for one JLC3DP M3 threaded insert |
| `GMLAN_USB_M3_insert_drawing.png` | Required 2D insert-location drawing |
| `GMLAN_USB_enclosure_preview.png` | Exploded reference view |

The STL files are the final deliverables and can be opened directly in a
slicer. The lid appears upside down because that is its intended print
orientation.

Upload the base and lid as two independent parts and attach the PNG insert
drawing to the lid. The verified separate-part quote is effectively identical
to panelization and avoids cut marks and additional review.

## Features

- Approximate outside dimensions: 52.24 × 69.03 × 25.00 mm.
- 0.45 mm clearance around the PCB.
- 0.40 mm lid/base clearance per side so SLS tolerance cannot turn the screw
  closure into an unintended press fit.
- 2 mm perimeter ledge with two left-side reliefs for `J1` through-hole solder
  joints; it does not overlap pads or through-hole solder joints.
- Central M3 screw fastening; no snap tabs or female snap recesses remain.
- The Ø8.00 mm lower pedestal matches the `H1` mechanical keepout and remains
  clear of components and vias.
- Three separate openings for HS-CAN, MS-CAN and SW-CAN/GMLAN.
- Top access for connectors and a screwdriver.
- 18.00 mm USB-C notch extending from the lid's lower edge through the lid
  roof. The cable overmould is therefore no longer limited by the vertical
  roof clearance; its position includes the 8.50 mm female sockets and the
  2.50 mm plastic spacer on the SuperMini male headers.
- Six ventilation slots above the ESP32-C3.
- 0.50 mm engraved top labels: 2.35 mm channel names placed next to each
  window; separate 2.45 mm `H` and `L` labels; and separate, visually spaced
  2.00 mm `CAN` and `GND` labels.
- The lid skirt surrounds the base's full 7.30 mm height with 0.40 mm clearance
  per side; retention comes from the screw rather than an interference fit.
- Five segmented internal bearing pads along the sides and rear rest on the
  base's upper rim. They distribute screw preload and keep the centre sleeve
  and PCB from being the enclosure's only structural load path.
- The complete side span occupied by USB-C remains free of bearing pads.
- The centre sleeve retains a nominal 0.05 mm PCB relief: it locates and limits
  flex after the perimeter bearings have seated.
- M3 variant: 3.40 mm through hole with a 90-degree countersink for an M3 x 25
  mm flat-head screw.
- Lid insert pocket: Ø3.80 x 7.00 mm overall, with a Ø5.60 x 0.80 mm entry
  counterbore for `ELH1-M3*5.8*0.56-HD5.56`. These are JLC3DP's published
  dimensions for its Ø4.22 mm body, 6.40 mm length and Ø5.60 mm flange. The
  insert enters from the outer roof; the lid's structural Ø6.00 mm neck is not
  part of the insert and reaches the clear area around `H1`.
- Clear 14 x 14 mm exterior installation plane and a matching 14 x 14 mm square
  internal reinforcement around the insert, satisfying JLC3DP's minimum area.
- One roof window shows `JP1`, `JP2`, and `JP3` without removing the lid:
  shunt fitted means write/transmit enabled; shunt removed means read-only.
- The bottom side has no components. The base retains 2.20 mm below the PCB
  for through-hole solder joints and assembly tolerance.

## Recommended print settings

- Material: PETG or ASA for in-vehicle use.
- Use PLA only for prototypes; cabin temperatures may deform it.
- 0.4 mm nozzle and 0.20 mm layer height.
- Four perimeters, five top and bottom layers and 20–30% infill.
- No supports; both STL files are already print-oriented.
- 0.15–0.25 mm elephant-foot compensation when available.

Before a full print, print the first 6–8 layers of the base and check the fit
of the PCB and all three terminal blocks.

## Assembly and opening

1. Place the PCB in the base and align its `H1` hole with the M3 bore.
2. Check that USB-C and all three terminals are centred in their openings.
3. Lower the lid and install the M3 x 25 mm flat-head screw from underneath.

## Screw to purchase

- Quantity: **1 per enclosure**.
- Size: **M3 x 25 mm**, standard 0.50 mm pitch.
- Head: **90-degree countersunk flat head**.
- Standard: **DIN 7991 / ISO 10642**.
- Recommended drive: **2 mm hex socket**.
- Recommended material: **A2 stainless steel**.
- Confirm an equivalent M3 x 25 mm part number with the supplier before ordering.
- JLCMC configuration: **SUS304, A2-50, fully threaded, no finish**.

Suggested purchasing description: `M3x25 countersunk hex socket screw, 0.5 mm
pitch, DIN 7991 / ISO 10642, A2 stainless steel`. Do not substitute an M6 part.
