# GMLAN USB — printable enclosure

[Instrucciones en español](README_ES.md) | [English instructions](README_EN.md)

![Enclosure preview](GMLAN_USB_enclosure_preview.png)

The enclosure is ordered as two independent M3 parts:
`GMLAN_USB_base_M3.stl` and `GMLAN_USB_lid_M3_insert.stl`. It uses one M3
threaded insert in the lid's central boss and one M3 x 25 mm 90-degree flat-head
screw inserted from the underside.

Insert pocket: 3.80 mm diameter x 7.00 mm overall, with a 5.60 mm diameter x
0.80 mm entry counterbore for JLC3DP insert `ELH1-M3*5.8*0.56-HD5.56`, matching
JLC3DP's published 4.22 mm body diameter, 6.40 mm length and 5.60 mm flange.
The lid provides a flat 14.00 x 14.00 mm exterior installation plane, matching
internal reinforcement and a separate 6.00 mm PCB-contact neck. The insert is
installed from the exterior roof. Base clearance hole: 3.40 mm.

The 18.00 mm-wide USB-C opening continues through the roof and is dimensioned
for the documented 8.50 mm female headers plus a 2.50 mm male-header spacer.
The open-top notch avoids imposing a fixed thickness limit on the cable
overmould above the ESP32-C3 SuperMini connector.
Verify cable insertion on the first assembled set before a larger enclosure run.

Five short internal lid bearings rest on the upper rim of the base. They spread
the screw preload across the side and rear walls; the centre sleeve retains a
nominal 0.05 mm PCB relief and acts as a secondary locating/anti-flex support.

Upload `GMLAN_USB_M3_insert_drawing.png` as the required 2D insert drawing for
the lid.

Purchase one **M3 x 25 mm, 0.50 mm pitch, 90-degree countersunk hex-socket
screw** per enclosure, compliant with **DIN 7991 / ISO 10642**. A2 stainless
steel with a 2 mm hex drive is recommended. This screw is supplied separately;
JLC3DP installs only the threaded insert. Confirm the exact M3 x 25 mm part
number with the supplier before ordering.

Regenerate the derived files with Blender 5.x:

```text
blender --background --factory-startup --python Enclosure/gmlan_usb_enclosure.py
```
