GMLAN USB - MANUFACTURING DATA

Board size: 42.94 x 59.73 mm
Copper layers: 4
Finished thickness: 1.60 mm
Outer copper weight: 35 um / 1 oz
Inner copper weight: 0.5 oz
Recommended surface finish: ENIG or lead-free HASL
Solder mask: both sides
Pad-to-mask expansion: +0.05 mm global; +0.02 mm on U1/U2
Silkscreen: both sides
Smallest via: 0.62 mm finished pad, 0.30 mm drill
Minimum via-to-via copper spacing: 0.15 mm
General THT-pad to SMD-pad spacing rule: 3.50 mm
Intentional J1-under-module exceptions: 0.75 mm minimum; 0.95 mm measured minimum
R14-to-J1 documented exception: 2.70 mm (under the 8.5 mm socketed module)
Nominal track width: 0.25 mm
Minimum configured electrical clearance: 0.15 mm

LAYER STACKUP
L1 F.Cu   - components and signals
L2 In1.Cu - primarily GND, with routed 5V and SW_VBAT corridors
L3 In2.Cu - primarily 3V3, with local signal and GND corridors
L4 B.Cu   - signals

DRILL FILES
- Plated through holes (PTH) and non-plated holes (NPTH) are supplied separately.
- H1 is an isolated 3.20 mm NPTH mounting hole intended for an M3 screw.

IMPORTANT NOTES
- Do not swap or reverse In1.Cu and In2.Cu.
- Do not connect the 5V input directly to the vehicle's 12V battery supply.
- The PCB does not include 120 ohm CAN termination resistors.
- Confirm availability of NCV7356D1R2G before ordering assembly.
- Gerber and drill files use millimetres unless stated otherwise.
- The production BOM/CPL are intentionally stored in the Assembly directory.
- J1 (ESP32-C3 SuperMini) is DNP/client supplied and absent from the BOM/CPL.
- P1/P2 are assembled 1x8 female sockets fitted in J1's two 8-hole rows.
- See JLCPCB_ORDER_SPEC.txt for the recommended order-form selections.
