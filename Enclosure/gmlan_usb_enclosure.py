"""Parametric, printable enclosure for GMLAN_USB.kicad_pcb.

Run with Blender 4.2+ / 5.x:
  blender --background --factory-startup --python gmlan_usb_enclosure.py

Outputs are placed beside this file:
  GMLAN_USB_base_M3.stl
  GMLAN_USB_lid_M3_insert.stl
  GMLAN_USB_enclosure.blend
  GMLAN_USB_enclosure_preview.png

All dimensions are millimetres.  The PCB coordinate data below comes from
GMLAN_USB.kicad_pcb (2026-10-16 revision).
"""

import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector


# ---------------------------------------------------------------------------
# User-adjustable parameters
# ---------------------------------------------------------------------------

PCB_X = 42.94
PCB_Y = 59.73
PCB_T = 1.60
PCB_CLEARANCE = 0.45       # per side; use 0.60 for a poorly tuned printer

WALL = 2.00
FLOOR = 2.00
BASE_H = 7.30
PCB_Z = 4.20              # underside of PCB in the assembled enclosure
MIN_PCB_UNDERSIDE_CLEARANCE = 2.00  # no bottom components; allow for THT joints
TOP_Z = 25.00             # outside top; includes male-header spacer margin
ROOF = 2.00
CORNER_RADIUS = 0.00         # caja ortogonal, sin redondeos exteriores

LID_FIT = 0.80            # 0.40 mm per side; appropriate for SLS tolerance
LID_WALL = 1.80
LID_OVERLAP_Z = 0.00      # lid descends fully to the bottom of the base
LID_BEARING_DEPTH = 2.00  # inward shoulder resting on the base's upper rim
LID_BEARING_HEIGHT = 1.40
LID_BEARING_LENGTH = 12.00

LOCATING_PIN_D = 2.90     # passes freely through the PCB's 3.2 mm H1
PIN_SOCKET_D = 3.25       # clearance inside the lid's central sleeve
PIN_TOP_Z = 10.00

M3_CLEARANCE_D = 3.40
M3_INSERT_HOLE_D = 3.80
M3_INSERT_DEPTH = 7.00
M3_INSERT_FLANGE_D = 5.60
M3_INSERT_BOSS_D = 14.00  # wide upper boss, clear of PCB components
M3_NECK_D = 6.00          # clears nearest R2 pad by more than 0.3 mm
M3_PEDESTAL_D = 8.00      # matches the PCB's H1 mechanical keepout
M3_INSTALL_PAD = 14.00
M3_INSTALL_PAD_T = 0.80

SOCKET_BODY_H = 8.50       # fitted P1/P2 height above the carrier PCB
MALE_HEADER_SPACER_H = 2.50  # plastic spacer normally soldered under SuperMini
ESP_PCB_T = 1.60
USB_BODY_H = 3.20
USB_VERTICAL_CLEARANCE = 0.80
USB_OPENING_WIDTH = 18.00
USB_REQUIRED_TOP = (PCB_Z + PCB_T + SOCKET_BODY_H + MALE_HEADER_SPACER_H + ESP_PCB_T
                    + USB_BODY_H + USB_VERTICAL_CLEARANCE)
USB_OPENING_TOP = TOP_Z + 0.30  # open roof notch; accepts moulded cable heads

if USB_OPENING_TOP < USB_REQUIRED_TOP:
    raise RuntimeError(
        f"USB opening too low: {USB_OPENING_TOP:.2f} mm; "
        f"requires at least {USB_REQUIRED_TOP:.2f} mm"
    )
if PCB_Z - FLOOR < MIN_PCB_UNDERSIDE_CLEARANCE:
    raise RuntimeError("Insufficient clearance below the PCB for through-hole joints")
if M3_INSTALL_PAD < 14.00 or (M3_INSTALL_PAD - M3_INSERT_HOLE_D) / 2 < 3.00:
    raise RuntimeError("M3 insert installation area is below the documented minimum")
if not LID_FIT / 2 < LID_BEARING_DEPTH <= WALL + LID_FIT / 2:
    raise RuntimeError("Lid bearing must overlap the base rim without reaching the PCB")

SNAP_PROTRUSION = 0.65    # tune to 0.45 for stiff PLA / 0.75 for PETG
SNAP_WIDTH = 5.00
SNAP_HEIGHT = 1.20
SNAP_Z = 6.00
SNAP_POCKET_DEPTH = 1.20  # blind female recess; leaves an exterior skin

PCB_CLAMP_CLEARANCE = 0.05  # perimeter shoulders carry load before H1 sleeve

TEXT_ENGRAVE = 0.50         # recessed lettering; survives wear and face-down printing

# PCB features, relative to the top-left corner of the board.
H1 = (67.28 - 46.06, 65.135 - 36.27)
TERMINALS = [
    ("HS-CAN", 52.25 - 46.06, 91.0 - 36.27),
    ("MS-CAN", 67.25 - 46.06, 91.0 - 36.27),
    ("SW-CAN", 83.00 - 46.06, 91.0 - 36.27),
]
ESP_CENTER = (57.32 - 46.06, 47.38 - 36.27)
JUMPERS = [
    (81.50 - 46.06, 41.50 - 36.27),
    (81.73 - 46.06, 47.50 - 36.27),
    (81.73 - 46.06, 53.50 - 36.27),
]


# ---------------------------------------------------------------------------
# Derived dimensions and low-level modelling helpers
# ---------------------------------------------------------------------------

INNER_X = PCB_X + 2 * PCB_CLEARANCE
INNER_Y = PCB_Y + 2 * PCB_CLEARANCE
OUTER_X = INNER_X + 2 * WALL
OUTER_Y = INNER_Y + 2 * WALL
PCB_OX = WALL + PCB_CLEARANCE
PCB_OY = WALL + PCB_CLEARANCE
LID_OUTER_X = OUTER_X + LID_FIT + 2 * LID_WALL
LID_OUTER_Y = OUTER_Y + LID_FIT + 2 * LID_WALL
CASE_CX = OUTER_X / 2
CASE_CY = OUTER_Y / 2

ROOT = os.path.dirname(os.path.abspath(__file__))


def clean_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def box(name, size, center, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("printable_rounding", "BEVEL")
        mod.width = bevel
        mod.segments = 4
        mod.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def cyl(name, radius, depth, center, vertices=64):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=center
    )
    obj = bpy.context.object
    obj.name = name
    return obj


def cone(name, radius_bottom, radius_top, depth, center, vertices=64):
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=radius_bottom,
        radius2=radius_top,
        depth=depth,
        location=center,
    )
    obj = bpy.context.object
    obj.name = name
    return obj


def stepped_insert_boss(name, center, pcb_top, body_bottom, flange_bottom, roof_top,
                        segments=64):
    """Create a top-loaded insert boss with a narrow PCB contact neck."""
    loops = []

    def circle(radius, z):
        return [(center[0] + radius * math.cos(2 * math.pi * i / segments),
                 center[1] + radius * math.sin(2 * math.pi * i / segments), z)
                for i in range(segments)]

    # The 14 mm-wide structural reinforcement stays high above the PCB
    # components. Only the lid's Ø6.0 neck reaches H1; neither dimension is
    # part of the insert itself, which is installed from the exterior roof.
    loops.extend([
        circle(M3_NECK_D / 2, pcb_top),
        circle(M3_NECK_D / 2, body_bottom),
        circle(M3_INSERT_BOSS_D / 2, body_bottom),
        circle(M3_INSERT_BOSS_D / 2, roof_top),
        circle(M3_CLEARANCE_D / 2, pcb_top),
        circle(M3_CLEARANCE_D / 2, body_bottom),
        circle(M3_INSERT_HOLE_D / 2, body_bottom),
        circle(M3_INSERT_HOLE_D / 2, flange_bottom),
        circle(M3_INSERT_FLANGE_D / 2, flange_bottom),
        circle(M3_INSERT_FLANGE_D / 2, roof_top),
    ])
    verts = [point for loop in loops for point in loop]
    faces = []

    def connect(a, b, reverse=False):
        for i in range(segments):
            j = (i + 1) % segments
            face = (a * segments + i, a * segments + j,
                    b * segments + j, b * segments + i)
            faces.append(tuple(reversed(face)) if reverse else face)

    connect(0, 1)                 # narrow neck outside
    connect(1, 2)                 # shoulder above nearby components
    connect(2, 3)                 # wide upper boss
    connect(4, 5, reverse=True)   # M3 screw clearance through neck
    connect(5, 6, reverse=True)   # transition to Ø3.8 insert bore
    connect(6, 7, reverse=True)   # Ø3.8 insert body pocket
    connect(7, 8, reverse=True)   # Ø5.6 flange shoulder
    connect(8, 9, reverse=True)   # Ø5.6 x 0.8 counterbore
    connect(0, 4, reverse=True)   # PCB contact face
    connect(3, 9)                 # exterior roof face

    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def stepped_cylinder(name, center, body_radius, flange_radius, bottom,
                     transition, top, segments=64):
    """Create one closed stepped solid for a robust Boolean difference."""
    loops = []
    for radius, z in (
        (body_radius, bottom),
        (body_radius, transition),
        (flange_radius, transition),
        (flange_radius, top),
    ):
        loops.append([
            (center[0] + radius * math.cos(2 * math.pi * i / segments),
             center[1] + radius * math.sin(2 * math.pi * i / segments), z)
            for i in range(segments)
        ])
    verts = [point for loop in loops for point in loop]
    faces = []
    for a, b in ((0, 1), (1, 2), (2, 3)):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((a * segments + i, a * segments + j,
                          b * segments + j, b * segments + i))
    faces.append(tuple(reversed(range(segments))))
    faces.append(tuple(3 * segments + i for i in range(segments)))
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def text_cutter(name, body, size, center, depth=TEXT_ENGRAVE):
    """Create centred text cutter extending down into the XY/top plane."""
    bpy.ops.object.text_add(location=(center[0], center[1], center[2] + 0.10))
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.size = size
    obj.data.fill_mode = "BOTH"
    obj.data.extrude = 0.0
    obj.data.bevel_depth = 0.0
    obj.data.resolution_u = 4
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    solidify = obj.modifiers.new("closed_text_cutter", "SOLIDIFY")
    solidify.thickness = depth + 0.20
    solidify.offset = -1.0
    solidify.use_even_offset = True
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=solidify.name)
    return obj


def boolean(target, cutter, operation="DIFFERENCE", solver="EXACT"):
    mod = target.modifiers.new("csg", "BOOLEAN")
    mod.operation = operation
    mod.solver = solver
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def join(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = name
    return objects[0]


def pcb_xy(point):
    # KiCad/Gerber screen convention has Y increasing down the board image,
    # while Blender's top view has Y increasing upward. Mirror Y here so the
    # 3D model matches GMLAN_USB_Top.png exactly: ESP32 at the top, screw
    # terminals at the bottom and USB-C on the left.
    return PCB_OX + point[0], OUTER_Y - (PCB_OY + point[1])


def board_view_y(previous_y):
    """Mirror an enclosure-space Y authored in the former KiCad orientation."""
    return OUTER_Y - previous_y


def make_base():
    # Rounded tray shell.
    base = box(
        "BASE",
        (OUTER_X, OUTER_Y, BASE_H),
        (CASE_CX, CASE_CY, BASE_H / 2),
        CORNER_RADIUS,
    )
    cavity = box(
        "base_cavity",
        (INNER_X, INNER_Y, BASE_H - FLOOR + 1.0),
        (CASE_CX, CASE_CY, FLOOR + (BASE_H - FLOOR + 1.0) / 2),
        0.0,
    )
    boolean(base, cavity)

    # One continuous opening above a straight 3 mm front sill. The lid already
    # provides the three labelled connector divisions, so duplicated teeth in
    # the base only complicated assembly and created fragile projections.
    terminal_x = [pcb_xy((tx, 0))[0] for _label, tx, _ty in TERMINALS]
    opening_min = min(terminal_x) - 5.75
    opening_max = max(terminal_x) + 5.75
    opening = box(
        "continuous_front_cable_opening",
        (opening_max - opening_min, WALL + 2.0, BASE_H - 3.00),
        ((opening_min + opening_max) / 2, WALL / 2,
         3.00 + (BASE_H - 3.00) / 2),
        0.0,
    )
    boolean(base, opening)

    hx, hy = pcb_xy(H1)
    # M3 screw enters from the underside.  A 90-degree countersink keeps its
    # flat head flush, and the straight bore continues through the PCB boss.
    boolean(base, cyl("M3_base_clearance", M3_CLEARANCE_D / 2,
                      FLOOR + 1.0, (hx, hy, FLOOR / 2)))
    boolean(base, cone("M3_countersink", 3.10, M3_CLEARANCE_D / 2,
                       1.80, (hx, hy, 0.90)))

    additions = [base]

    # Continuous perimeter bed. It supports only the outermost 2 mm of the PCB
    # and leaves the populated/soldered underside clear in the central area.
    # Overlap the floor by 0.10 mm so the final Boolean union is a single
    # watertight shell rather than several bodies sharing a coplanar face.
    bed_h = PCB_Z - FLOOR + 0.10
    bed_z = FLOOR - 0.10 + bed_h / 2
    rail = 2.0
    # J1 has two through-hole pads close to the left edge. Split that rail to
    # leave 3.4 mm solder clearances centred on both pad rows.
    j1_pad_rows = sorted([
        pcb_xy((48.43 - 46.06, 39.76 - 36.27))[1],
        pcb_xy((48.43 - 46.06, 55.00 - 36.27))[1],
    ])
    cursor = PCB_OY
    for index, pad_y in enumerate(j1_pad_rows):
        cut_lo, cut_hi = pad_y - 1.70, pad_y + 1.70
        if cut_lo > cursor:
            additions.append(box(
                f"bed_left_{index + 1}", (rail, cut_lo - cursor, bed_h),
                (PCB_OX + rail / 2, (cursor + cut_lo) / 2, bed_z),
            ))
        cursor = cut_hi
    if cursor < PCB_OY + PCB_Y:
        additions.append(box(
            "bed_left_3", (rail, PCB_OY + PCB_Y - cursor, bed_h),
            (PCB_OX + rail / 2, (cursor + PCB_OY + PCB_Y) / 2, bed_z),
        ))

    additions.extend([
        box("bed_right", (rail, PCB_Y, bed_h),
            (PCB_OX + PCB_X - rail / 2, PCB_OY + PCB_Y / 2, bed_z)),
        box("bed_top", (PCB_X - 2 * rail, rail, bed_h),
            (PCB_OX + PCB_X / 2, PCB_OY + PCB_Y - rail / 2, bed_z)),
        box("bed_bottom", (PCB_X - 2 * rail, rail, bed_h),
            (PCB_OX + PCB_X / 2, PCB_OY + rail / 2, bed_z)),
    ])

    # Annular pedestal supports the PCB around the actual 3.2 mm NPTH H1.
    post_h = PCB_Z - FLOOR + 0.10
    post = cyl("central_pedestal", M3_PEDESTAL_D / 2, post_h,
               (hx, hy, FLOOR - 0.10 + post_h / 2))
    boolean(post, cyl("pedestal_M3_clearance", M3_CLEARANCE_D / 2,
                      post_h + 1.0,
                      (hx, hy, FLOOR - 0.10 + post_h / 2)))
    additions.append(post)
    for addition in additions[1:]:
        boolean(base, addition, operation="UNION")
    base.name = "GMLAN_USB_base"
    return base


def make_lid():
    lid_cx = CASE_CX
    lid_cy = CASE_CY
    lid_h = TOP_Z - LID_OVERLAP_Z

    # Outer cap, then remove the complete interior from below.
    lid = box(
        "LID",
        (LID_OUTER_X, LID_OUTER_Y, lid_h),
        (lid_cx, lid_cy, LID_OVERLAP_Z + lid_h / 2),
        CORNER_RADIUS,
    )
    cavity_h = TOP_Z - ROOF - LID_OVERLAP_Z + 0.2
    cavity = box(
        "lid_cavity",
        (OUTER_X + LID_FIT, OUTER_Y + LID_FIT, cavity_h),
        (lid_cx, lid_cy, LID_OVERLAP_Z + cavity_h / 2 - 0.1),
        CORNER_RADIUS,
    )
    boolean(lid, cavity)

    # Segmented internal shoulders transfer screw preload and torsion directly
    # into the top rim of the base. The lid skirt still provides lateral
    # guidance, while the PCB and H1 sleeve cease to be the enclosure's only
    # structural bearing point. Pads are deliberately short rather than a
    # continuous ring so print warp cannot make the lid rock. Connector cuts
    # below are applied afterwards and therefore retain full clearance.
    cavity_x = OUTER_X + LID_FIT
    cavity_y = OUTER_Y + LID_FIT
    cavity_left = lid_cx - cavity_x / 2
    cavity_right = lid_cx + cavity_x / 2
    cavity_front = lid_cy - cavity_y / 2
    cavity_back = lid_cy + cavity_y / 2
    bearing_z = BASE_H + LID_BEARING_HEIGHT / 2
    join = 0.10
    side_x_left = cavity_left + (LID_BEARING_DEPTH - join) / 2
    side_x_right = cavity_right - (LID_BEARING_DEPTH - join) / 2
    front_y = cavity_front + 2.0 + LID_BEARING_LENGTH / 2
    back_y = cavity_back - 2.0 - LID_BEARING_LENGTH / 2
    _, usb_bearing_y = pcb_xy(ESP_CENTER)
    if front_y + LID_BEARING_LENGTH / 2 >= usb_bearing_y - USB_OPENING_WIDTH / 2:
        raise RuntimeError("Left lid bearing overlaps the locked USB-C opening")
    bearing_pads = [
        box("bearing_left_front",
            (LID_BEARING_DEPTH + join, LID_BEARING_LENGTH, LID_BEARING_HEIGHT),
            (side_x_left, front_y, bearing_z)),
        box("bearing_right_front",
            (LID_BEARING_DEPTH + join, LID_BEARING_LENGTH, LID_BEARING_HEIGHT),
            (side_x_right, front_y, bearing_z)),
        box("bearing_right_back",
            (LID_BEARING_DEPTH + join, LID_BEARING_LENGTH, LID_BEARING_HEIGHT),
            (side_x_right, back_y, bearing_z)),
    ]
    # Two rear pads complete a broad, torsion-resistant bearing pattern.
    rear_y = cavity_back - (LID_BEARING_DEPTH - join) / 2
    # Keep a 1 mm gap from the side pads. Both sets remain joined through the
    # lid wall, without generating four-face edges at their intersection.
    rear_x_offset = cavity_x / 2 - 3.0 - LID_BEARING_LENGTH / 2
    bearing_pads.extend([
        box("bearing_rear_left",
            (LID_BEARING_LENGTH, LID_BEARING_DEPTH + join, LID_BEARING_HEIGHT),
            (lid_cx - rear_x_offset, rear_y, bearing_z)),
        box("bearing_rear_right",
            (LID_BEARING_LENGTH, LID_BEARING_DEPTH + join, LID_BEARING_HEIGHT),
            (lid_cx + rear_x_offset, rear_y, bearing_z)),
    ])
    for pad in bearing_pads:
        boolean(lid, pad, operation="UNION")

    # Central compression sleeve. Its lower face bears on the annulus around
    # H1 only after the perimeter shoulders have seated; it remains a locating
    # and secondary anti-flex feature rather than the sole load path.
    hx, hy = pcb_xy(H1)
    sleeve_bottom = PCB_Z + PCB_T + PCB_CLAMP_CLEARANCE
    sleeve_top = TOP_Z - ROOF

    # Front cable mouths continue the base openings up through the lid skirt.
    for label, tx, _ty in TERMINALS:
        x, _ = pcb_xy((tx, 0))
        cable_top = 15.20
        cable_bottom = LID_OVERLAP_Z - 0.30
        opening = box(
            f"{label}_upper_cable_opening",
            (11.5, LID_WALL + 2.0, cable_top - cable_bottom),
            (x, -(LID_FIT + LID_WALL) / 2,
             (cable_top + cable_bottom) / 2),
            0.0,
        )
        boolean(lid, opening)

        # Top slot exposes both terminal screws (3.5 mm pitch) while keeping
        # fingers and loose wire strands away from the rest of the PCB.
        _, y = pcb_xy((0, TERMINALS[0][2]))
        driver = box(
            f"{label}_screwdriver_slot",
            (11.5, 8.5, ROOF + 1.0),
            (x, y, TOP_Z - ROOF / 2),
            0.0,
        )
        boolean(lid, driver)

    # USB-C on the literal LEFT of the PCB top view (CAN terminals at the
    # bottom), i.e. the minimum-X case wall. The cut starts below the skirt
    # edge, making it an open-bottom notch so the lid can descend over a
    # protruding connector instead of colliding with it.
    _, usb_y = pcb_xy(ESP_CENTER)
    # Account for both the 8.5 mm female sockets and the 2.5 mm plastic spacer
    # on the module's male headers. Continue the 18 mm-wide notch through the
    # roof, removing the former ~6 mm limit on moulded cable-head thickness.
    usb_top = USB_OPENING_TOP
    usb_bottom = LID_OVERLAP_Z - 0.30
    usb = box(
        "USB_C_opening",
        (LID_WALL + 2.0, USB_OPENING_WIDTH, usb_top - usb_bottom),
        ((LID_WALL - LID_FIT) / -2,
         usb_y,
         (usb_top + usb_bottom) / 2),
        0.0,
    )
    boolean(lid, usb)

    # Six narrow roof slots directly over the ESP32 area.  They are narrow
    # enough to discourage accidental finger/tool contact.
    esp_x, esp_y = pcb_xy(ESP_CENTER)
    for i in range(6):
        vent = box(
            f"ESP32_vent_{i+1}",
            (14.0, 1.8, ROOF + 1.0),
            (esp_x, esp_y - 8.0 + i * 3.15, TOP_Z - ROOF / 2),
            0.0,
        )
        boolean(lid, vent)

    # One roof window shows all three TX-enable jumpers with the enclosure
    # screwed shut. Installed shunts enable writing/transmission; removing them
    # leaves the interface read-only. Add generous visual clearance but retain
    # more than 3 mm of roof material to the right-hand lid wall.
    jumper_xy = [pcb_xy(p) for p in JUMPERS]
    jumper_x = sum(p[0] for p in jumper_xy) / len(jumper_xy)
    jumper_y_min = min(p[1] for p in jumper_xy)
    jumper_y_max = max(p[1] for p in jumper_xy)
    jumper_window = box(
        "jumper_status_window",
        (8.0, jumper_y_max - jumper_y_min + 8.0, ROOF + 1.0),
        (jumper_x, (jumper_y_min + jumper_y_max) / 2, TOP_Z - ROOF / 2),
        0.0,
    )
    boolean(lid, jumper_window)

    # Compression sleeve is drilled independently, then combined only after
    # all Boolean cuts on the shell are complete.
    # The insert opens on the exterior roof. Its wide body stays more than
    # 9 mm above the PCB, while the narrow neck contacts only H1's keepout.
    sleeve_join_top = TOP_Z
    sleeve = stepped_insert_boss(
        "central_compression_sleeve",
        (hx, hy),
        sleeve_bottom,
        TOP_Z - M3_INSERT_DEPTH,
        TOP_Z - M3_INSTALL_PAD_T,
        sleeve_join_top,
    )
    # JLC3DP requires a clear 14 x 14 mm installation plane. The exterior roof
    # provides that plane; this matching square reinforcement below the roof
    # also makes the required area explicit in the solid geometry.
    reinforcement_bottom = TOP_Z - M3_INSERT_DEPTH
    reinforcement_top = TOP_Z - ROOF + 0.10  # overlap the roof for robust union
    reinforcement = box(
        "M3_14x14_installation_reinforcement",
        (M3_INSTALL_PAD, M3_INSTALL_PAD,
         reinforcement_top - reinforcement_bottom),
        (hx, hy, (reinforcement_bottom + reinforcement_top) / 2),
    )
    boolean(
        reinforcement,
        cyl("M3_reinforcement_bore", M3_INSERT_HOLE_D / 2,
            reinforcement_top - reinforcement_bottom + 0.20,
            (hx, hy, (reinforcement_bottom + reinforcement_top) / 2)),
    )
    boolean(lid, reinforcement, operation="UNION")
    # Engraved top markings. Channel names sit immediately above their own
    # window. Each terminal name is a separate object aligned below its pin,
    # which preserves a visible gap (especially between CAN and GND).
    hs_x = pcb_xy((TERMINALS[0][1], 0))[0]
    ms_x = pcb_xy((TERMINALS[1][1], 0))[0]
    sw_x = pcb_xy((TERMINALS[2][1], 0))[0]
    channel_y = board_view_y(51.4)
    terminal_y = board_view_y(63.1)
    markings = [
        text_cutter("title_GMLAN_USB", "GMLAN USB", 3.8,
                    (CASE_CX, 22.0, TOP_Z)),
        text_cutter("label_HS_CAN", "HS-CAN", 2.35,
                    (hs_x, channel_y, TOP_Z)),
        text_cutter("pin_HS_H", "H", 2.45,
                    (hs_x - 2.55, terminal_y, TOP_Z)),
        text_cutter("pin_HS_L", "L", 2.45,
                    (hs_x + 2.55, terminal_y, TOP_Z)),
        text_cutter("label_MS_CAN", "MS-CAN", 2.35,
                    (ms_x, channel_y, TOP_Z)),
        text_cutter("pin_MS_H", "H", 2.45,
                    (ms_x - 2.55, terminal_y, TOP_Z)),
        text_cutter("pin_MS_L", "L", 2.45,
                    (ms_x + 2.55, terminal_y, TOP_Z)),
        text_cutter("label_SW_CAN", "SW-CAN", 2.35,
                    (sw_x, channel_y, TOP_Z)),
        text_cutter("pin_SW_CAN", "CAN", 2.00,
                    (sw_x - 3.15, terminal_y, TOP_Z)),
        text_cutter("pin_SW_GND", "GND", 2.00,
                    (sw_x + 3.15, terminal_y, TOP_Z)),
    ]
    for marking in markings:
        boolean(lid, marking, solver="MANIFOLD")
    # The cap's original roof spans across the boss centre.  Re-cut the two
    # insert diameters before union so the top-loaded pocket is genuinely open
    # to the exterior instead of being sealed by the 2 mm roof skin.
    insert_cut = stepped_cylinder(
        "M3_insert_opening",
        (hx, hy),
        M3_INSERT_HOLE_D / 2,
        M3_INSERT_FLANGE_D / 2,
        TOP_Z - M3_INSERT_DEPTH - 0.05,
        TOP_Z - M3_INSTALL_PAD_T,
        TOP_Z + 0.10,
    )
    boolean(lid, insert_cut)

    # Real unions avoid the overlapping shells and thin slivers reported by
    # online mesh analysers around the former central post.
    boolean(lid, sleeve, operation="UNION")
    lid.name = "GMLAN_USB_lid"
    return lid


def triangulated_ascii_stl(obj, filepath, solid_name, output_transform=None):
    """Write an evaluated Blender mesh without relying on an STL add-on."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    transform = obj.matrix_world
    if output_transform is not None:
        transform = output_transform @ transform
    mesh.transform(transform)
    # Blender's default loop triangulation fans large roof n-gons toward remote
    # vertices. Some online viewers render those coplanar skinny triangles as
    # radial lines. Commit a quality/Delaunay-style triangulation instead.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=1e-7)
    result = bmesh.ops.triangulate(
        bm,
        faces=list(bm.faces),
        quad_method="BEAUTY",
        ngon_method="BEAUTY",
    )
    bm.normal_update()
    candidate_edges = [
        edge for edge in bm.edges
        if len(edge.link_faces) == 2
        and edge.link_faces[0].normal.dot(edge.link_faces[1].normal) > 0.99999
    ]
    if candidate_edges:
        bmesh.ops.beautify_fill(
            bm,
            edges=candidate_edges,
            method="AREA",
        )
    bm.to_mesh(mesh)
    bm.free()
    mesh.calc_loop_triangles()
    with open(filepath, "w", encoding="ascii", newline="\n") as out:
        out.write(f"solid {solid_name}\n")
        for tri in mesh.loop_triangles:
            a, b, c = (mesh.vertices[i].co for i in tri.vertices)
            n = (b - a).cross(c - a)
            # Preserve small boundary facets, but omit mathematically null
            # Boolean debris. High-precision coordinates below keep those
            # boundary facets from collapsing during STL round-tripping.
            if n.length <= 1e-10:
                continue
            n.normalize()
            out.write(f"  facet normal {n.x:.12g} {n.y:.12g} {n.z:.12g}\n")
            out.write("    outer loop\n")
            for v in (a, b, c):
                out.write(f"      vertex {v.x:.12g} {v.y:.12g} {v.z:.12g}\n")
            out.write("    endloop\n  endfacet\n")
        out.write(f"endsolid {solid_name}\n")
    eval_obj.to_mesh_clear()


def normalize_stl_file(filepath):
    """Round-trip and repair one final STL for strict print-service checks."""
    bpy.ops.wm.stl_import(filepath=filepath)
    obj = bpy.context.object
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    # Restore the print-bed plane and remove Boolean/triangulation debris.
    for vert in bm.verts:
        if abs(vert.co.z) < 1e-4:
            vert.co.z = 0.0
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=1e-6)
    boundaries = [edge for edge in bm.edges if edge.is_boundary]
    if boundaries:
        bmesh.ops.holes_fill(bm, edges=boundaries, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    zero_area = [face for face in bm.faces if face.calc_area() <= 1e-10]
    if zero_area:
        bmesh.ops.delete(bm, geom=zero_area, context="FACES_ONLY")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.stl_export(
        filepath=filepath,
        export_selected_objects=True,
        ascii_format=False,
        apply_modifiers=True,
    )
    bpy.data.objects.remove(obj, do_unlink=True)


def material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.metallic = metallic
    mat.roughness = roughness
    return mat


def make_preview(base, lid):
    # Save printable geometry before adding explanatory preview-only objects.
    base_mat = material("PETG charcoal", (0.10, 0.13, 0.17), 0.05, 0.30)
    lid_mat = material("PETG blue", (0.035, 0.30, 0.66), 0.08, 0.28)
    pcb_mat = material("PCB green", (0.02, 0.34, 0.13), 0.0, 0.36)
    metal_mat = material("Terminal metal", (0.45, 0.48, 0.50), 0.65, 0.24)
    base.data.materials.append(base_mat)
    lid.data.materials.append(lid_mat)

    # Exploded view: move the lid aside so its inside and all PCB features are
    # readable in a single image.
    lid_shift = Vector((54.0, 46.0, 3.0))
    lid.location += lid_shift
    pcb = box("PCB_reference_not_for_printing", (PCB_X, PCB_Y, PCB_T),
              (PCB_OX + PCB_X / 2, PCB_OY + PCB_Y / 2, PCB_Z + PCB_T / 2), 0.45)
    pcb.data.materials.append(pcb_mat)

    # Simplified fitted hardware communicates clearances in the preview.
    for label, tx, ty in TERMINALS:
        x, y = pcb_xy((tx, ty))
        terminal = box(f"{label}_reference", (7.0, 7.0, 7.5),
                       (x, y, PCB_Z + PCB_T + 3.75), 0.45)
        terminal.data.materials.append(metal_mat)
    ex, ey = pcb_xy(ESP_CENTER)
    esp_z = PCB_Z + PCB_T + SOCKET_BODY_H + ESP_PCB_T / 2
    esp = box("ESP32_reference", (22.5, 18.0, ESP_PCB_T),
              (ex, ey, esp_z), 0.7)
    esp.data.materials.append(pcb_mat)
    # Explicit USB-C reference on the PCB's minimum-X/left edge. This is a
    # preview-only part and makes the intended notch side unambiguous.
    usb_z = PCB_Z + PCB_T + SOCKET_BODY_H + ESP_PCB_T + USB_BODY_H / 2
    usb_ref = box("USB_C_reference", (4.8, 9.0, USB_BODY_H),
                  (PCB_OX - 0.9, ey, usb_z), 0.35)
    usb_ref.data.materials.append(metal_mat)
    # Ground plane and studio lighting.
    ground = box("ground", (155, 135, 1.0),
                 (51, 48, -0.55), 2.0)
    ground.data.materials.append(material("ground matte", (0.12, 0.14, 0.18), 0, 0.75))

    world = bpy.context.scene.world
    world.color = (0.075, 0.085, 0.11)
    for loc, energy, size in [((-25, -30, 85), 2600, 7), ((125, 0, 80), 2200, 6), ((45, 125, 75), 1800, 5)]:
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.object
        light.data.energy = energy
        light.data.shape = "DISK"
        light.data.size = size
        light.rotation_euler = (math.radians(18), 0, math.radians(25))

    # View from the opposite end: this preserves the PCB drawing's literal
    # left/right axis, so the USB-C reference is visibly on image-left and all
    # raised text remains readable (not mirrored).
    bpy.ops.object.camera_add(location=(126, -132, 150))
    camera = bpy.context.object
    bpy.context.scene.camera = camera
    direction = Vector((51, 48, 9)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 56

    scene = bpy.context.scene
    # Workbench gives a crisp, deterministic engineering preview on machines
    # without a GPU/render setup and preserves the per-part material colours.
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.display.shading.background_type = "WORLD"
    scene.render.resolution_x = 1100
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    # Rutas relativas: las absolutas que guarda Blender pueden incluir el nombre
    # de usuario.
    scene.render.filepath = "//GMLAN_USB_enclosure_preview.png"
    scene.render.use_stamp_filename = False
    scene.render.use_stamp_hostname = False
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    # Blender no borra el resto del texto anterior: se
                    # sobrescribe entero antes de asignar la ruta corta.
                    space.params.directory = b"/" * 1024
                    space.params.directory = b"//"
    scene.render.film_transparent = False
    scene.view_settings.look = "AgX - Medium High Contrast"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "GMLAN_USB_enclosure.blend"))
    bpy.ops.render.render(write_still=True)
    check_no_local_paths("GMLAN_USB_enclosure.blend",
                         "GMLAN_USB_enclosure_preview.png")


def check_no_local_paths(*names):
    """Fail if an output contains this computer's home or project path."""
    private = set()
    for path in (os.path.expanduser("~"), ROOT):
        # Sin la unidad, para detectar también restos parciales de la ruta.
        path = os.path.splitdrive(os.path.normpath(path))[1].lstrip(os.sep)
        for variant in (path, path.replace(os.sep, "/")):
            private.add(variant.encode("utf-8").lower())
    for name in names:
        with open(os.path.join(ROOT, name), "rb") as source:
            data = source.read()
        if data.startswith(bytes.fromhex("28b52ffd")):  # .blend comprimido con Zstandard
            import zstandard
            data = zstandard.ZstdDecompressor().stream_reader(
                data, read_across_frames=True).read()
        data = data.lower()
        if any(path in data for path in private):
            raise RuntimeError(f"{name} contains a local path; do not publish it")


def main():
    clean_scene()
    base = make_base()
    lid = make_lid()

    base_path = os.path.join(ROOT, "GMLAN_USB_base_M3.stl")
    triangulated_ascii_stl(
        base,
        base_path,
        "GMLAN_USB_base_M3",
        Matrix.Identity(4),
    )

    # The lid STL is deliberately flipped onto its outer roof. This avoids a
    # large bridge and prints the walls/sleeve upward without supports. The
    # transform also moves its minimum XYZ to the slicer's origin.
    print_transform = (
        Matrix.Translation(((LID_OUTER_X - OUTER_X) / 2,
                            OUTER_Y + (LID_OUTER_Y - OUTER_Y) / 2,
                            TOP_Z))
        @ Matrix.Rotation(math.pi, 4, "X")
    )
    lid_path = os.path.join(ROOT, "GMLAN_USB_lid_M3_insert.stl")
    triangulated_ascii_stl(
        lid,
        lid_path,
        "GMLAN_USB_lid_M3_insert",
        print_transform,
    )

    normalize_stl_file(base_path)
    normalize_stl_file(lid_path)

    make_preview(base, lid)


if __name__ == "__main__":
    main()
