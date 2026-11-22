"""Prepare the GMLAN USB board for JLCPCB assembly.

The ESP32-C3 SuperMini (J1) is deliberately not assembled.  P1/P2 are the two
female socket strips that are assembled in its hole rows.  Every other
electrical footprint is represented in the assembly BOM and CPL. Components
without a public JLCPCB/LCSC code are identified by exact manufacturer part
number for Global Sourcing / manual matching.
"""

from __future__ import annotations

import csv
import math
import os
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parent
BOARD_PATH = ROOT / "GMLAN_USB.kicad_pcb"
OUT = Path(os.environ.get("GMLAN_USB_ASSEMBLY_OUT", ROOT / "Assembly"))


# P1/P2 are assembly-helper footprints with no electrical pads.  The 16
# electrically named holes remain in J1, while the two real socket strips need
# their own BOM designators and placement centroids for the assembler.
# refs, comment, footprint, manufacturer, MPN, JLC/LCSC code, process, source
GROUPS = [
    ("C1,C2,C3,C4", "27pF C0G 50V 5%", "0603", "Samsung Electro-Mechanics", "CL10C270JB8NNNC", "C1656", "SMT", "JLCPCB/LCSC library; approved replacement for unavailable C126557"),
    ("C5,C6,C7,C8,C9,C12,C13,C14", "100nF X7R 50V 10% AEC-Q200", "0603", "FH", "AM03B104K500NT", "C20616238", "SMT", "JLCPCB/LCSC library; checked stock 2026-10-03"),
    ("C10", "1uF X7R 25V 10% AEC-Q200", "0603", "TDK", "CGA3E1X7R1E105KT0Y0E", "C76708", "SMT", "JLCPCB/LCSC library; checked stock 2026-10-03"),
    ("C11", "10uF X7R 10V 10% AEC-Q200", "0805", "Taiyo Yuden", "LMK212BB7106KGHT", "C3040931", "SMT", "JLCPCB/LCSC library; checked stock 2026-10-03"),
    ("C15,C16", "100pF C0G 100V 5% AEC-Q200", "0603", "Murata", "GCM1885C2A101JA16D", "C126576", "SMT", "JLCPCB/LCSC library"),
    ("C17,C18", "10uF X7R 10V 10% AEC-Q200", "0805", "Murata", "GCM21BR71A106KE22L", "C126586", "SMT top", "JLCPCB/LCSC library"),
    ("C19", "10pF C0G 100V 5% AEC-Q200 feed-forward", "0603", "Walsin", "MT18N100J101CT", "C3855235", "SMT top", "JLCPCB/LCSC library; verify stock before ordering"),
    ("D1,D2", "Dual automotive CAN TVS 24V VRWM", "SOT-23", "Nexperia", "PESD2CANFD24L-TR", "C3711787", "SMT", "JLCPCB/LCSC library; AEC-Q101; checked stock 2026-10-03"),
    ("D3", "Automotive single-line CAN TVS", "SOT-23", "onsemi", "SZNUP1105LT1G", "C139969", "SMT", "JLCPCB/LCSC library"),
    ("D4", "40V 1A Schottky", "SOD-323", "Nexperia", "PMEG4010BEA,115", "C36975", "SMT top", "JLCPCB/LCSC library; approved replacement for unavailable C552898"),
    ("J3,J4,J5", "2-position 3.50mm screw terminal green", "THT P=3.50mm", "JILN", "JL124D-35002G01", "C415432", "THT / wave", "JLCPCB library"),
    ("JP1,JP2,JP3", "2-position 2.54mm vertical pin header", "THT P=2.54mm", "Harwin", "M20-9990246", "C3332353", "THT / wave", "JLCPCB library"),
    ("P1,P2", "1x8 2.54mm vertical female socket 8.5mm high", "THT 1x8 P=2.54mm", "Shenzhen Kinghelm Elec", "KH-2.54FH-1X8P-H8.5", "C2905417", "THT / wave", "JLCPCB library"),
    ("L1", "47uH 5% 210mA AEC-Q200", "B82432C 4.5x3.2mm", "TDK/EPCOS", "B82432C1473J000", "C3222473", "SMT", "My Parts / Global Sourcing"),
    ("L2", "10uH 20% 810mA saturation", "1212 3.0x3.0mm", "Murata", "LQH3NPN100MMEL", "C703779", "SMT top", "JLCPCB/LCSC library"),
    ("R1,R2,R3,R4,R5,R6,R13,R14", "10k 1% 100mW AEC-Q200", "0603", "Vishay", "CRCW060310K0FKEA", "C844918", "SMT", "Pre-order; public stock may vary"),
    ("R7", "2.7k 1% 100mW", "0603", "KOA Speer", "RK73H1JTTD2701F", "C130234", "SMT", "JLCPCB/LCSC library; checked stock 2026-10-03"),
    ("R8", "5.49k 1% 100mW AEC-Q200", "0603", "FOJAN", "FRQ0603F5491TS", "C54102278", "SMT", "JLCPCB/LCSC library; AEC-Q200"),
    ("R9,R10", "1k 1% 100mW AEC-Q200", "0603", "Vishay", "CRCW06031K00FKEA", "C844920", "SMT", "JLCPCB library"),
    ("R11", "866k 1% 100mW AEC-Q200", "0603", "Vishay", "CRCW0603866KFKEA", "C3980595", "SMT top", "JLCPCB/LCSC library"),
    ("R12", "200k 1% 100mW AEC-Q200", "0603", "Vishay", "CRCW0603200KFKEA", "C844753", "SMT top", "JLCPCB/LCSC library"),
    ("U1,U2", "Standalone CAN controller -40 to +125C", "TSSOP-20", "Microchip", "MCP2515-E/ST", "C638680", "SMT", "JLCPCB library"),
    ("U3,U4", "3.3V automotive CAN FD transceiver, +/-58V bus fault", "SOIC-8", "Texas Instruments", "TCAN3404DRQ1", "C34021147", "SMT", "JLCPCB code; pre-order or Global Sourcing if local stock is zero"),
    ("U5", "Single-wire CAN transceiver", "SOIC-8", "onsemi", "NCV7356D1R2G", "C235992", "SMT", "JLCPCB/LCSC library"),
    ("U6", "Automotive boost converter adjusted to 6.5V", "SOT-23-5", "Texas Instruments", "TPS61040QDBVRQ1", "C2653403", "SMT top", "JLCPCB extended library"),
    ("Y1,Y2", "8MHz 18pF +/-30ppm AEC-Q200", "2-SMD 5.0x3.2mm", "ECS Inc.", "ECS-80-18-30Q-VY-TR", "C6844210", "SMT", "My Parts / Global Sourcing"),
]

# Assembly-only parts fitted after the corresponding THT headers. They share
# the JP centroids deliberately: each cap is installed over its two-pin header
# as a manual secondary operation.
ASSEMBLY_ONLY_GROUPS = [
    ("JPC1,JPC2,JPC3", "2.54mm black jumper cap, fitted CLOSED", "2.54mm jumper cap",
     "XKB Connection", "X2541-A1NIB", "C2938578", "Manual assembly after THT",
     "Fit on JP1, JP2 and JP3; all three delivered closed"),
]

DFM_MIN_VIA_DIAMETER_MM = 0.62
DFM_VIA_DRILL_MM = 0.30
DFM_MIN_SILK_WIDTH_MM = 0.18
DFM_RAIL_LABEL_HEIGHT_MM = 1.00
DFM_RAIL_LABEL_WIDTH_MM = 0.18288
DFM_SOLDER_MASK_EXPANSION_MM = 0.05
DFM_TSSOP_MASK_EXPANSION_MM = 0.02
DFM_BOTTOM_EDGE_Y_MM = 96.00
DFM_CONNECTOR_Y_MM = 91.00
COURTYARD_CLEARANCE_MM = 0.25
COURTYARD_GRID_MM = 0.05
COURTYARD_LINE_WIDTH_MM = 0.05

# Locked physical mapping: component side visible, pins down into P1/P2 and
# USB-C pointing to the left side of the carrier PCB.
J1_ORIENTATION_PADS = (
    ("1", 48.43, 39.76, "5V"),
    ("2", 50.97, 39.76, "GND"),
    ("3", 53.51, 39.76, "3V3"),
    ("4", 56.05, 39.76, "SW_TX_ENABLE"),
    ("5", 58.59, 39.76, "HS_INT"),
    ("6", 61.13, 39.76, ""),
    ("7", 63.67, 39.76, "MS_CS"),
    ("8", 66.21, 39.76, "SW_RX"),
    ("9", 48.43, 55.00, "MISO"),
    ("10", 50.97, 55.00, "SCK"),
    ("11", 53.51, 55.00, "MOSI"),
    ("12", 56.05, 55.00, ""),
    ("13", 58.59, 55.00, ""),
    ("14", 61.13, 55.00, "HS_CS"),
    ("15", 63.67, 55.00, "MS_INT"),
    ("16", 66.21, 55.00, ""),
)

BOOST_REFS = {"U6", "L2", "D4", "C17", "C18", "C19", "R11", "R12"}

# JLCPCB library zero angles were verified in its placement viewer on
# 2026-10-26. Values are relative to the KiCad footprint orientation.
CPL_ROTATION_OFFSETS = {
    "U1": 270.0, "U2": 270.0, "U3": 270.0, "U4": 270.0, "U5": 270.0,
    "U6": 90.0,
    "D3": 180.0, "D4": 180.0,
    "JP1": 90.0, "JP2": 90.0, "JP3": 90.0,
}



def point_mm(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def validate_j1_orientation(footprint: pcbnew.FOOTPRINT) -> None:
    """Fail generation if the confirmed SuperMini orientation is disturbed."""
    if footprint.IsFlipped():
        raise RuntimeError("Locked J1 orientation requires the ESP32-C3 on TOP")
    for number, x, y, net in J1_ORIENTATION_PADS:
        pad = footprint.FindPadByNumber(number)
        if pad is None:
            raise RuntimeError(f"Locked J1 pad {number} is missing")
        pos = pad.GetPosition()
        actual = (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y), pad.GetNetname())
        if (abs(actual[0] - x) > 0.001 or abs(actual[1] - y) > 0.001
                or actual[2] != net):
            raise RuntimeError(
                f"Locked J1 orientation changed at pad {number}: "
                f"expected ({x:.2f}, {y:.2f}, {net or 'NC'}), got "
                f"({actual[0]:.2f}, {actual[1]:.2f}, {actual[2] or 'NC'})"
            )


def _snap_down(value_mm: float) -> float:
    return math.floor(value_mm / COURTYARD_GRID_MM) * COURTYARD_GRID_MM


def _snap_up(value_mm: float) -> float:
    return math.ceil(value_mm / COURTYARD_GRID_MM) * COURTYARD_GRID_MM


def add_courtyards(board: pcbnew.BOARD,
                   footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Generate IPC-style rectangular courtyards from pads and F.Fab bodies."""
    old_courtyards = [
        (footprint, item)
        for footprint in board.GetFootprints()
        for item in footprint.GraphicalItems()
        if item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd)
    ]
    for footprint, item in old_courtyards:
        footprint.Remove(item)

    # H1 is a mechanical hole, while J1 is the client-fitted module that
    # intentionally sits above the P1/P2 sockets.  Giving J1 a normal 2-D
    # courtyard would therefore report the intended socket overlap.
    for ref in ("H1", "J1"):
        footprints[ref].SetAllowMissingCourtyard(True)

    helper_size = {
        # 8 x 2.54 mm strip: 20.32 x 2.54 mm body plus 0.25 mm excess.
        "P1": (20.90, 3.10),
        "P2": (20.90, 3.10),
    }

    for ref, footprint in footprints.items():
        if ref in ("H1", "J1"):
            continue
        footprint.SetAllowMissingCourtyard(False)
        if ref in helper_size:
            width, height = helper_size[ref]
            centre = footprint.GetPosition()
            left = pcbnew.ToMM(centre.x) - width / 2
            right = pcbnew.ToMM(centre.x) + width / 2
            top = pcbnew.ToMM(centre.y) - height / 2
            bottom = pcbnew.ToMM(centre.y) + height / 2
        else:
            fab_items = [
                item for item in footprint.GraphicalItems()
                if item.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab)
            ]
            if not fab_items:
                raise RuntimeError(f"No pad/F.Fab geometry for courtyard {ref}")
            # The legacy custom footprints contain correctly sized but
            # absolute-looking F.Fab coordinates.  Use each body's dimensions
            # around the footprint anchor, plus the real transformed pad
            # bounds, instead of trusting the F.Fab item's stored position.
            centre = footprint.GetPosition()
            centre_x = pcbnew.ToMM(centre.x)
            centre_y = pcbnew.ToMM(centre.y)
            body_width = max(
                pcbnew.ToMM(item.GetBoundingBox().GetWidth()) for item in fab_items
            )
            body_height = max(
                pcbnew.ToMM(item.GetBoundingBox().GetHeight()) for item in fab_items
            )
            boxes = [pad.GetBoundingBox() for pad in footprint.Pads()]
            left = min(
                [centre_x - body_width / 2]
                + [pcbnew.ToMM(box.GetLeft()) for box in boxes]
            )
            right = max(
                [centre_x + body_width / 2]
                + [pcbnew.ToMM(box.GetRight()) for box in boxes]
            )
            top = min(
                [centre_y - body_height / 2]
                + [pcbnew.ToMM(box.GetTop()) for box in boxes]
            )
            bottom = max(
                [centre_y + body_height / 2]
                + [pcbnew.ToMM(box.GetBottom()) for box in boxes]
            )
            left -= COURTYARD_CLEARANCE_MM
            right += COURTYARD_CLEARANCE_MM
            top -= COURTYARD_CLEARANCE_MM
            bottom += COURTYARD_CLEARANCE_MM

        left = _snap_down(left)
        right = _snap_up(right)
        top = _snap_down(top)
        bottom = _snap_up(bottom)
        layer = pcbnew.B_CrtYd if footprint.IsFlipped() else pcbnew.F_CrtYd
        corners = (
            (left, top), (right, top), (right, bottom), (left, bottom),
        )
        # Use four segments instead of SHAPE_T_RECT.  KiCad 10 serializes one
        # rectangle endpoint as footprint-relative in this API, producing a
        # spurious board-sized courtyard after reload.
        for start, end in zip(corners, corners[1:] + corners[:1]):
            segment = pcbnew.PCB_SHAPE(footprint, pcbnew.SHAPE_T_SEGMENT)
            segment.SetLayer(layer)
            segment.SetWidth(pcbnew.FromMM(COURTYARD_LINE_WIDTH_MM))
            angle = math.radians(footprint.GetOrientation().AsDegrees())
            cosine = math.cos(angle)
            sine = math.sin(angle)
            centre = footprint.GetPosition()
            centre_x = pcbnew.ToMM(centre.x)
            centre_y = pcbnew.ToMM(centre.y)

            def local(point: tuple[float, float]) -> pcbnew.VECTOR2I:
                dx = point[0] - centre_x
                dy = point[1] - centre_y
                return point_mm(
                    cosine * dx + sine * dy,
                    -sine * dx + cosine * dy,
                )

            segment.SetStartEnd(local(start), local(end))
            footprint.Add(segment)
            segment.Rotate(pcbnew.VECTOR2I(0, 0), footprint.GetOrientation())
            segment.Move(footprint.GetPosition())


def move_track_endpoints(board: pcbnew.BOARD, old: pcbnew.VECTOR2I,
                         new: pcbnew.VECTOR2I) -> None:
    """Move every routed endpoint anchored at *old* to *new*."""
    if old == new:
        return
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        if item.GetStart() == old:
            item.SetStart(new)
        if item.GetEnd() == old:
            item.SetEnd(new)


def move_via(board: pcbnew.BOARD, old_xy: tuple[float, float],
             new_xy: tuple[float, float]) -> None:
    """Relocate one known dogbone via and its connected track endpoints."""
    old = point_mm(*old_xy)
    new = point_mm(*new_xy)
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA) and item.GetPosition() == old:
            item.SetPosition(new)
            move_track_endpoints(board, old, new)
            return
    # Idempotent when the production preparation has already been applied.
    if any(isinstance(item, pcbnew.PCB_VIA) and item.GetPosition() == new
           for item in board.GetTracks()):
        return
    raise RuntimeError(f"Expected via not found at {old_xy}")


def move_via_from_any(board: pcbnew.BOARD,
                      old_positions: tuple[tuple[float, float], ...],
                      new_xy: tuple[float, float]) -> None:
    """Relocate a via while accepting both pristine and earlier prepared positions."""
    new = point_mm(*new_xy)
    target_via = next((item for item in board.GetTracks()
                       if isinstance(item, pcbnew.PCB_VIA)
                       and item.GetPosition() == new), None)
    found = False
    for old_xy in old_positions:
        old = point_mm(*old_xy)
        for item in list(board.GetTracks()):
            if isinstance(item, pcbnew.PCB_VIA) and item.GetPosition() == old:
                if target_via is not None:
                    if item.GetNetCode() != target_via.GetNetCode():
                        raise RuntimeError(f"Cannot merge unlike-net vias at {old_xy}")
                    move_track_endpoints(board, old, new)
                    board.RemoveNative(item)
                else:
                    item.SetPosition(new)
                    move_track_endpoints(board, old, new)
                    target_via = item
                found = True
    if target_via is not None:
        return
    raise RuntimeError(f"Expected via not found at any of {old_positions}")


def merge_via_into_existing(board: pcbnew.BOARD,
                            old_positions: tuple[tuple[float, float], ...],
                            target_xy: tuple[float, float]) -> None:
    """Remove a redundant same-net via and reconnect its track to another via."""
    target = point_mm(*target_xy)
    for old_xy in old_positions:
        old = point_mm(*old_xy)
        for item in list(board.GetTracks()):
            if isinstance(item, pcbnew.PCB_VIA) and item.GetPosition() == old:
                move_track_endpoints(board, old, target)
                board.RemoveNative(item)
                return
    if any(isinstance(item, pcbnew.PCB_VIA) and item.GetPosition() == target
           for item in board.GetTracks()):
        return
    raise RuntimeError(f"Expected source or target via not found for {old_positions}")


def move_footprint_keep_tracks(board: pcbnew.BOARD, footprint: pcbnew.FOOTPRINT,
                               target_xy: tuple[float, float]) -> None:
    """Move a footprint and keep every routed endpoint attached to its pads."""
    target = point_mm(*target_xy)
    old_centre = footprint.GetPosition()
    if old_centre == target:
        return
    old_pads = [(pad.GetPosition(), pad.GetPosition() - old_centre)
                for pad in footprint.Pads()]
    footprint.SetPosition(target)
    for old, offset in old_pads:
        move_track_endpoints(board, old, target + offset)


def place_footprint_keep_tracks(board: pcbnew.BOARD,
                                footprint: pcbnew.FOOTPRINT,
                                target_xy: tuple[float, float],
                                angle_degrees: float) -> None:
    """Move/rotate a footprint and reconnect tracks by pad number."""
    old_positions = {pad.GetNumber(): pad.GetPosition() for pad in footprint.Pads()}
    footprint.SetPosition(point_mm(*target_xy))
    footprint.SetOrientationDegrees(angle_degrees)
    new_positions = {pad.GetNumber(): pad.GetPosition() for pad in footprint.Pads()}
    for number, old in old_positions.items():
        move_track_endpoints(board, old, new_positions[number])


def set_board_text_position(board: pcbnew.BOARD, text: str,
                            old_xy: tuple[float, float],
                            new_xy: tuple[float, float], layer: int) -> None:
    """Move one known board label without touching the user's other artwork."""
    old = point_mm(*old_xy)
    new = point_mm(*new_xy)
    matches = [
        item for item in board.GetDrawings()
        if isinstance(item, pcbnew.PCB_TEXT)
        and item.GetLayer() == layer
        and item.GetText() == text
        and item.GetPosition() in (old, new)
    ]
    if len(matches) != 1:
        raise RuntimeError(f"Expected one board label {text!r} at {old_xy}/{new_xy}")
    matches[0].SetPosition(new)


def extend_board_and_move_can_connectors(
        board: pcbnew.BOARD,
        footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Create >3 mm THT-to-SMD assembly clearance at all CAN terminals."""
    for ref in ("J3", "J4", "J5"):
        fp = footprints[ref]
        move_footprint_keep_tracks(
            board, fp,
            (pcbnew.ToMM(fp.GetPosition().x), DFM_CONNECTOR_Y_MM),
        )

    front_labels = (
        ("H", (47.50, 90.00), (47.50, 91.00)),
        ("L", (57.00, 90.00), (57.00, 91.00)),
        ("H", (62.50, 90.00), (62.50, 91.00)),
        ("L", (72.00, 90.00), (72.00, 91.00)),
        ("C", (78.50, 90.00), (78.50, 91.00)),
        ("G", (87.50, 90.00), (87.50, 91.00)),
        ("HS-CAN", (52.25, 92.00), (52.25, 94.00)),
        ("MS-CAN", (67.25, 92.00), (67.25, 94.00)),
        ("SW-CAN", (83.00, 94.00), (83.00, 94.00)),
    )
    for text, old_xy, new_xy in front_labels:
        set_board_text_position(board, text, old_xy, new_xy, pcbnew.F_SilkS)
    set_board_text_position(
        board, "github.com/Koretion\n",
        (67.50, 91.50), (67.50, 93.50), pcbnew.B_SilkS,
    )
    set_board_text_position(
        board, "GMLAN USB", (72.00, 45.00), (72.00, 57.00), pcbnew.B_SilkS,
    )
    set_board_text_position(
        board, "REV 1.0", (72.00, 48.00), (72.00, 59.00), pcbnew.B_SilkS,
    )

    edge_items = [item for item in board.GetDrawings()
                  if item.GetLayer() == pcbnew.Edge_Cuts]
    if len(edge_items) != 1:
        raise RuntimeError(f"Expected one rectangular Edge.Cuts item; found {len(edge_items)}")
    outline = edge_items[0]
    end = outline.GetEnd()
    if abs(pcbnew.ToMM(end.y) - DFM_BOTTOM_EDGE_Y_MM) > 1e-6:
        if abs(pcbnew.ToMM(end.y) - 94.00) > 1e-6:
            raise RuntimeError(f"Unexpected board bottom at {pcbnew.ToMM(end.y):.3f} mm")
        outline.SetEnd(point_mm(pcbnew.ToMM(end.x), DFM_BOTTOM_EDGE_Y_MM))


def reroute_inner_miso(board: pcbnew.BOARD) -> None:
    """Add a short orthogonal leg so MISO clears the nearby crystal GND via."""
    original_end = point_mm(46.95, 79.00)
    corner = point_mm(49.00, 70.00)
    move_track_endpoints(board, original_end, corner)


def configure_can_tvs(board: pcbnew.BOARD, footprint: pcbnew.FOOTPRINT) -> None:
    """Convert D1/D2 from the DFM-sensitive DFN to stocked SOT-23 TVS parts."""
    centre = footprint.GetPosition()
    offsets = {
        "1": (-1.0, 0.95),
        "2": (1.0, 0.95),
        "3": (0.0, -0.95),
    }
    pad_size = point_mm(0.80, 0.90)
    for number, offset in offsets.items():
        pad = footprint.FindPadByNumber(number)
        if pad is None:
            raise RuntimeError(f"{footprint.GetReference()} pad {number} missing")
        target = pcbnew.VECTOR2I(
            centre.x + pcbnew.FromMM(offset[0]),
            centre.y + pcbnew.FromMM(offset[1]),
        )
        move_track_endpoints(board, pad.GetPosition(), target)
        pad.SetPosition(target)
        pad.SetSize(pad_size)
        pad.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
        pad.SetRoundRectRadiusRatio(0.20)


def configure_two_row_package(board: pcbnew.BOARD,
                              footprint: pcbnew.FOOTPRINT,
                              row_x_mm: float,
                              pad_size_mm: tuple[float, float]) -> None:
    """Correct a two-row package while keeping every route attached."""
    for pad in footprint.Pads():
        relative = pad.GetFPRelativePosition()
        old = pad.GetPosition()
        target_x = -row_x_mm if pcbnew.ToMM(relative.x) < 0 else row_x_mm
        pad.SetFPRelativePosition(point_mm(target_x, pcbnew.ToMM(relative.y)))
        pad.SetSize(point_mm(*pad_size_mm))
        pad.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
        pad.SetRoundRectRadiusRatio(0.20)
        move_track_endpoints(board, old, pad.GetPosition())


def configure_two_terminal_package(board: pcbnew.BOARD,
                                   footprint: pcbnew.FOOTPRINT,
                                   centre_x_mm: float,
                                   pad_size_mm: tuple[float, float]) -> None:
    """Apply a manufacturer's recommended two-terminal land pattern."""
    for pad in footprint.Pads():
        relative = pad.GetFPRelativePosition()
        old = pad.GetPosition()
        target_x = -centre_x_mm if pcbnew.ToMM(relative.x) < 0 else centre_x_mm
        pad.SetFPRelativePosition(point_mm(target_x, pcbnew.ToMM(relative.y)))
        pad.SetSize(point_mm(*pad_size_mm))
        pad.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
        pad.SetRoundRectRadiusRatio(0.20)
        move_track_endpoints(board, old, pad.GetPosition())


def _top_layers() -> pcbnew.LSET:
    layers = pcbnew.LSET()
    for layer in (pcbnew.F_Cu, pcbnew.F_Paste, pcbnew.F_Mask):
        layers.AddLayer(layer)
    return layers


def _add_body_rectangle(footprint: pcbnew.FOOTPRINT,
                        width_mm: float, height_mm: float) -> None:
    body = pcbnew.PCB_SHAPE(footprint, pcbnew.SHAPE_T_RECT)
    body.SetLayer(pcbnew.F_Fab)
    body.SetWidth(pcbnew.FromMM(0.10))
    body.SetStart(point_mm(-width_mm / 2, -height_mm / 2))
    body.SetEnd(point_mm(width_mm / 2, height_mm / 2))
    footprint.Add(body)
    body.Move(footprint.GetPosition())


def _add_smd_pad(footprint: pcbnew.FOOTPRINT, number: str,
                 offset_mm: tuple[float, float],
                 size_mm: tuple[float, float], net: pcbnew.NETINFO_ITEM) -> None:
    pad = pcbnew.PAD(footprint)
    pad.SetNumber(number)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    pad.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
    pad.SetRoundRectRadiusRatio(0.20)
    pad.SetSize(point_mm(*size_mm))
    pad.SetLayerSet(_top_layers())
    pad.SetPosition(footprint.GetPosition() + point_mm(*offset_mm))
    pad.SetNet(net)
    footprint.Add(pad)


def _new_top_footprint(board: pcbnew.BOARD, reference: str, value: str,
                       position_mm: tuple[float, float],
                       body_mm: tuple[float, float]) -> pcbnew.FOOTPRINT:
    footprint = pcbnew.FOOTPRINT(board)
    footprint.SetReference(reference)
    footprint.SetValue(value)
    footprint.SetLayer(pcbnew.F_Cu)
    footprint.SetPosition(point_mm(*position_mm))
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    board.Add(footprint)
    _add_body_rectangle(footprint, *body_mm)
    return footprint


def _add_track(board: pcbnew.BOARD, start_mm: tuple[float, float],
               end_mm: tuple[float, float], net: pcbnew.NETINFO_ITEM,
               width_mm: float = 0.30, layer: int = pcbnew.F_Cu) -> None:
    start = point_mm(*start_mm)
    end = point_mm(*end_mm)
    for existing in board.GetTracks():
        if (not isinstance(existing, pcbnew.PCB_VIA)
                and existing.GetNetname() == net.GetNetname()
                and existing.GetLayer() == layer
                and ((existing.GetStart() == start and existing.GetEnd() == end)
                     or (existing.GetStart() == end and existing.GetEnd() == start))):
            return
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(start)
    track.SetEnd(end)
    track.SetWidth(pcbnew.FromMM(width_mm))
    track.SetLayer(layer)
    track.SetNet(net)
    board.Add(track)


def _add_via(board: pcbnew.BOARD, position_mm: tuple[float, float],
             net: pcbnew.NETINFO_ITEM) -> None:
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(point_mm(*position_mm))
    via.SetWidth(pcbnew.FromMM(DFM_MIN_VIA_DIAMETER_MM))
    via.SetDrill(pcbnew.FromMM(DFM_VIA_DRILL_MM))
    via.SetNet(net)
    board.Add(via)


def ensure_boost_supply(board: pcbnew.BOARD,
                        footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Add the 6.5 V SW-CAN rail and keep its switching loop compact."""
    # The ESP32-C3 SuperMini is fitted with its PCB antenna at the right-hand
    # end.  Keep the complete converter left of the existing antenna keepout
    # (x=63.15..69.05, y=40.55..54.35).  `b()` translates the reviewed compact
    # converter layout without changing the relative switching-loop geometry.
    def b(x: float, y: float) -> tuple[float, float]:
        return (x - 7.0, y)

    nets = board.GetNetsByName()
    for name in ("SW_NODE", "SW_VBAT", "BOOST_FB"):
        if name not in nets:
            board.Add(pcbnew.NETINFO_ITEM(board, name))
    five_v = board.FindNet("5V")
    ground = board.FindNet("GND")
    switch = board.FindNet("SW_NODE")
    output = board.FindNet("SW_VBAT")
    feedback = board.FindNet("BOOST_FB")

    # Rebuild this generated block on every run so layout changes remain
    # reproducible. Preserve only the original downstream SW_VBAT fanout.
    old_ground_vias = tuple(point_mm(*xy) for xy in (
        (79.50, 58.70), (76.50, 65.20), (83.00, 65.50), (87.80, 66.80),
        (55.50, 44.00), (52.50, 50.50), (58.80, 51.20), (65.00, 51.00),
        (63.00, 52.50),
        (60.50, 48.00), (65.50, 49.20), (60.30, 52.50), (66.30, 53.20),
        (53.50, 48.00), (58.50, 49.20), (53.30, 52.50), (59.30, 53.20),
        (67.20, 53.20), (60.20, 53.20),
    ))
    generated_five_v_edges = tuple(
        (point_mm(*start), point_mm(*end)) for start, end in (
            ((48.43, 39.76), (58.00, 48.00)),
            ((58.00, 48.00), (63.00, 46.00)),
            ((59.55, 49.10), (61.45, 49.10)),
            ((63.00, 46.00), (63.50, 48.00)),
        )
    )
    for item in list(board.GetTracks()):
        if (item.GetNetname() == "5V"
                and item.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)
                and not isinstance(item, pcbnew.PCB_VIA)
                and pcbnew.ToMM(item.GetStart().x) < 60.0
                and pcbnew.ToMM(item.GetEnd().x) < 60.0):
            board.RemoveNative(item)
        elif (item.GetNetname() == "5V" and isinstance(item, pcbnew.PCB_VIA)
              and item.GetPosition() == point_mm(49.50, 46.00)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "5V" and isinstance(item, pcbnew.PCB_VIA)
              and item.GetPosition() == point_mm(79.71, 49.32)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "5V" and isinstance(item, pcbnew.PCB_VIA)
              and item.GetPosition() in (point_mm(58.00, 48.00),
                                         point_mm(63.00, 46.00),
                                         point_mm(51.00, 48.00),
                                         point_mm(56.00, 46.00))):
            board.RemoveNative(item)
        elif (item.GetNetname() == "5V"
              and not isinstance(item, pcbnew.PCB_VIA)
              and any((item.GetStart() == start and item.GetEnd() == end)
                      or (item.GetStart() == end and item.GetEnd() == start)
                      for start, end in generated_five_v_edges)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "5V" and not isinstance(item, pcbnew.PCB_VIA)
              and (item.GetStart() == point_mm(49.50, 46.00)
                   or item.GetEnd() == point_mm(49.50, 46.00))):
            board.RemoveNative(item)
        elif item.GetNetname() in ("SW_NODE", "BOOST_FB"):
            board.RemoveNative(item)
        elif item.GetNetname() == "SW_VBAT" and item.GetLayer() == pcbnew.In1_Cu:
            board.RemoveNative(item)
        elif (item.GetNetname() == "GND" and item.GetLayer() == pcbnew.B_Cu
              and not isinstance(item, pcbnew.PCB_VIA)
              and 53.0 <= pcbnew.ToMM(item.GetStart().x) <= 66.5
              and 53.0 <= pcbnew.ToMM(item.GetEnd().x) <= 66.5
              and 52.0 <= pcbnew.ToMM(item.GetStart().y) <= 54.1
              and 52.0 <= pcbnew.ToMM(item.GetEnd().y) <= 54.1):
            board.RemoveNative(item)
        elif (item.GetNetname() == "SW_VBAT"
              and not isinstance(item, pcbnew.PCB_VIA)
              and (item.GetStart() == point_mm(81.11, 67.72)
                   or item.GetEnd() == point_mm(81.11, 67.72))):
            board.RemoveNative(item)
        elif (item.GetNetname() == "SW_VBAT"
              and (pcbnew.ToMM(item.GetStart().y) < 67.0
                   or pcbnew.ToMM(item.GetEnd().y) < 67.0)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "GND" and isinstance(item, pcbnew.PCB_VIA)
              and any(item.GetPosition() == point for point in old_ground_vias)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "GND" and not isinstance(item, pcbnew.PCB_VIA)
              and any(item.GetStart() == point or item.GetEnd() == point
                      for point in old_ground_vias)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "GND" and item.GetLayer() == pcbnew.In2_Cu
              and not isinstance(item, pcbnew.PCB_VIA)
              and ((item.GetStart() == point_mm(66.30, 53.70)
                    and item.GetEnd() == point_mm(60.30, 53.70))
                   or (item.GetStart() == point_mm(60.30, 53.70)
                       and item.GetEnd() == point_mm(66.30, 53.70)))):
            board.RemoveNative(item)
        elif (item.GetNetname() == "5V" and not isinstance(item, pcbnew.PCB_VIA)
              and (pcbnew.ToMM(item.GetStart().x) >= 68.0
                   or pcbnew.ToMM(item.GetEnd().x) >= 68.0)):
            board.RemoveNative(item)
        elif (item.GetNetname() == "GND" and not isinstance(item, pcbnew.PCB_VIA)
              and 52.0 <= pcbnew.ToMM(item.GetStart().x) <= 70.0
              and 52.0 <= pcbnew.ToMM(item.GetEnd().x) <= 70.0
              and 45.0 <= pcbnew.ToMM(item.GetStart().y) <= 54.0
              and 45.0 <= pcbnew.ToMM(item.GetEnd().y) <= 54.0):
            board.RemoveNative(item)

    # The owner's simplified HS_INT route is preserved except for the long
    # diagonal that would pass through the relocated converter.  Detour it
    # around the left edge, still entirely on F.Cu and without adding a via.
    hs_int = board.FindNet("HS_INT")
    hs_a, hs_b = point_mm(58.61, 40.89), point_mm(47.01, 52.49)
    hs_generated_points = tuple(point_mm(*xy) for xy in (
        (58.61, 40.89), (49.00, 40.89), (49.00, 41.20),
        (58.30, 41.20), (49.00, 47.00), (47.01, 52.49),
    ))
    rebuild_hs = False
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "HS_INT"
                and (((item.GetStart() == hs_a and item.GetEnd() == hs_b)
                      or (item.GetStart() == hs_b and item.GetEnd() == hs_a))
                     or (item.GetStart() in hs_generated_points
                         and item.GetEnd() in hs_generated_points
                         and (item.GetStart() != point_mm(47.01, 52.49)
                              or item.GetEnd() != point_mm(47.01, 53.82))))):
            board.RemoveNative(item)
            rebuild_hs = True
    if rebuild_hs:
        for start, end in (
            ((58.61, 40.89), (58.30, 41.20)),
            ((58.30, 41.20), (49.00, 41.20)),
            ((49.00, 41.20), (49.00, 47.00)),
            ((49.00, 47.00), (47.01, 52.49)),
        ):
            _add_track(board, start, end, hs_int, 0.25)
    for ref in BOOST_REFS & set(footprints):
        board.Remove(footprints[ref])

    # Fit the complete converter on TOP beneath the socketed module and wholly
    # to the left of the antenna keepout.
    l2 = _new_top_footprint(
        board, "L2", "LQH3NPN100MMEL", b(60.50, 44.00), (3.2, 3.2))
    _add_smd_pad(l2, "1", (-1.35, 0), (1.30, 2.80), five_v)
    _add_smd_pad(l2, "2", (1.35, 0), (1.30, 2.80), switch)

    u6 = _new_top_footprint(
        board, "U6", "TPS61040QDBVRQ1", b(60.50, 48.00), (2.9, 1.6))
    # SOT-23-5 top view, rotated 90 degrees clockwise: the three-lead side is
    # 3-2-1 from left to right and the opposite side is 4-5.  This ordering is
    # intentionally checked by generate_manufacturing.py; a mirrored footprint
    # cannot be repaired with a CPL rotation.
    for number, offset, net in (
        ("1", (0.95, -1.10), switch), ("2", (0.00, -1.10), ground),
        ("3", (-0.95, -1.10), feedback), ("4", (-0.95, 1.10), five_v),
        ("5", (0.95, 1.10), five_v),
    ):
        _add_smd_pad(u6, number, offset, (0.70, 1.00), net)

    d4 = _new_top_footprint(
        board, "D4", "PMEG4010BEA,115", b(65.00, 44.00), (2.5, 1.25))
    # PMEG4010BEA pinning is 1=K and 2=A.  Keep the compact routing with the
    # anode beside L2/SW_NODE and the cathode beside the output capacitor.
    # Nexperia's SOD-323 reflow pattern is 3.05 mm end-to-end: 0.60 mm
    # lands on 2.45 mm centres.  The former 4.00 mm pattern was SOD-123-sized.
    _add_smd_pad(d4, "2", (-1.225, 0), (0.60, 0.95), switch)
    _add_smd_pad(d4, "1", (1.225, 0), (0.60, 0.95), output)
    cathode_mark = pcbnew.PCB_SHAPE(d4, pcbnew.SHAPE_T_SEGMENT)
    cathode_mark.SetLayer(pcbnew.F_SilkS)
    cathode_mark.SetWidth(pcbnew.FromMM(0.20))
    cathode_mark.SetStart(point_mm(*b(67.40, 43.50)))
    cathode_mark.SetEnd(point_mm(*b(67.40, 44.50)))
    d4.Add(cathode_mark)

    c17 = _new_top_footprint(
        board, "C17", "GCM21BR71A106KE22L", b(64.50, 48.00), (2.0, 1.25))
    _add_smd_pad(c17, "1", (-1.00, 0), (1.10, 1.30), five_v)
    _add_smd_pad(c17, "2", (1.00, 0), (1.10, 1.30), ground)
    c18 = _new_top_footprint(
        board, "C18", "GCM21BR71A106KE22L", b(64.50, 52.50), (2.0, 1.25))
    _add_smd_pad(c18, "1", (-1.00, 0), (1.10, 1.30), output)
    _add_smd_pad(c18, "2", (1.00, 0), (1.10, 1.30), ground)

    r11 = _new_top_footprint(
        board, "R11", "CRCW0603866KFKEA", b(64.00, 50.80), (1.6, 0.8))
    _add_smd_pad(r11, "1", (-0.80, 0), (0.90, 0.95), feedback)
    _add_smd_pad(r11, "2", (0.80, 0), (0.90, 0.95), output)
    c19 = _new_top_footprint(
        board, "C19", "MT18N100J101CT", b(68.10, 49.50), (1.6, 0.8))
    _add_smd_pad(c19, "1", (-0.80, 0), (0.90, 0.95), feedback)
    _add_smd_pad(c19, "2", (0.80, 0), (0.90, 0.95), output)
    r12 = _new_top_footprint(
        board, "R12", "CRCW0603200KFKEA", b(59.50, 51.50), (1.6, 0.8))
    _add_smd_pad(r12, "1", (-0.80, 0), (0.90, 0.95), feedback)
    _add_smd_pad(r12, "2", (0.80, 0), (0.90, 0.95), ground)

    # Disconnect the former direct 5 V feed into the NCV7356 branch.
    old_start, old_end = point_mm(79.01, 65.62), point_mm(81.11, 67.72)
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and ((item.GetStart() == old_start and item.GetEnd() == old_end)
                     or (item.GetStart() == old_end and item.GetEnd() == old_start))):
            board.RemoveNative(item)

    # Bring 5 V beneath the existing TOP signals, then distribute it locally.
    _add_track(board, (48.43, 39.76), b(58.00, 48.00), five_v, 0.50,
               pcbnew.In1_Cu)
    _add_via(board, b(58.00, 48.00), five_v)
    _add_track(board, b(58.00, 48.00), b(63.00, 46.00), five_v, 0.40,
               pcbnew.In1_Cu)
    _add_via(board, b(63.00, 46.00), five_v)
    for start, end in (
        ((58.00, 48.00), (59.55, 49.10)),
        ((59.55, 49.10), (61.45, 49.10)),
        ((58.00, 48.00), (58.00, 45.50)),
        ((58.00, 45.50), (59.15, 44.00)),
        ((63.00, 46.00), (63.50, 48.00)),
    ):
        _add_track(board, b(*start), b(*end), five_v, 0.50)

    # Compact switch node between L2, U6 and D4.
    for start, end in (
        ((61.85, 44.00), (63.775, 44.00)),
    ):
        _add_track(board, b(*start), b(*end), switch, 0.50)
    for start, end in (
        ((61.85, 44.00), (62.30, 45.80)),
        ((62.30, 45.80), (61.45, 46.90)),
    ):
        _add_track(board, b(*start), b(*end), switch, 0.20)

    # Output components and a quiet internal-layer feed to U5.
    for start, end in (
        ((66.225, 44.00), (68.90, 44.40)),
        ((68.90, 44.40), (68.90, 51.00)),
        ((68.90, 51.00), (64.80, 51.00)),
        ((64.80, 51.00), (64.80, 50.80)),
        ((64.80, 50.80), (63.50, 52.50)),
        ((63.50, 52.50), (63.00, 52.50)),
    ):
        _add_track(board, b(*start), b(*end), output, 0.50)
    _add_via(board, b(63.00, 52.50), output)
    for start, end in (
        ((55.35, 52.50), (57.32, 53.50)),
        ((57.32, 53.50), (57.32, 56.50)),
        ((57.32, 56.50), (61.50, 57.20)),
        ((61.50, 57.20), (68.00, 58.00)),
        ((68.00, 58.00), (72.00, 61.00)),
        ((72.00, 61.00), (72.00, 70.00)),
        ((72.00, 70.00), (73.00, 71.00)),
        ((73.00, 71.00), (76.00, 71.00)),
        ((76.00, 71.00), (78.50, 72.00)),
        ((78.50, 72.00), (81.11, 73.12)),
    ):
        _add_track(board, start, end, output, 0.40, pcbnew.In1_Cu)

    # Feedback divider kept away from the switch node.
    for start, end in (
        ((59.55, 46.90), (59.55, 46.00)),
        ((59.55, 50.50), (62.20, 50.80)),
        ((62.20, 50.80), (63.20, 50.80)),
        ((63.20, 50.80), (63.20, 49.80)),
        ((63.20, 49.80), (67.30, 49.80)),
        ((67.30, 49.80), (67.30, 49.50)),
        ((62.20, 50.80), (58.70, 50.50)),
        ((58.70, 50.50), (58.70, 51.50)),
    ):
        _add_track(board, b(*start), b(*end), feedback, 0.20)
    _add_via(board, b(59.55, 46.00), feedback)
    _add_track(board, b(59.55, 46.00), b(59.55, 50.50), feedback, 0.20,
               pcbnew.In2_Cu)
    _add_via(board, b(59.55, 50.50), feedback)

    for pad_xy, via_xy in (
        ((60.50, 46.90), (60.50, 48.00)),
        ((65.50, 48.00), (65.50, 49.20)),
        ((60.30, 51.50), (60.30, 52.50)),
        ((65.50, 52.50), (66.30, 53.20)),
    ):
        _add_track(board, b(*pad_xy), b(*via_xy), ground, 0.35)
        _add_via(board, b(*via_xy), ground)
    # Keep the former explicit GND reinforcement off In2.Cu, which is the 3V3
    # plane.  Two independent B.Cu links anchor the vias that fall outside the
    # filled GND-zone contour without crossing the SW_VBAT route or making a loop.
    for start, end in (
        ((60.50, 48.00), (65.50, 49.20)),
        ((60.30, 52.50), (60.30, 53.70)),
        ((60.30, 53.70), (66.30, 53.70)),
        ((66.30, 53.70), (66.30, 53.20)),
    ):
        _add_track(board, b(*start), b(*end), ground, 0.35, pcbnew.B_Cu)

    # Preserve the owner's visible module labels. Remove only the obsolete
    # assembly-only copies left by older generator revisions.
    for item in list(board.GetDrawings()):
        if (isinstance(item, pcbnew.PCB_TEXT)
                and item.GetLayer() == pcbnew.F_Fab
                and item.GetText().strip().upper() in {"ESP32C3", "SUPERMINI"}):
            if pcbnew.ToMM(item.GetPosition().x) < 54.0:
                item.SetLayer(pcbnew.F_SilkS)
            else:
                board.Remove(item)

    footprints.clear()
    footprints.update({fp.GetReference(): fp for fp in board.GetFootprints()})

    # Move U5 and its local supply/EMC parts from marginal 5 V to 6.5 V.
    for ref, pad_number in (("U5", "5"), ("C9", "1"), ("C10", "1"),
                            ("C15", "2")):
        footprints[ref].FindPadByNumber(pad_number).SetNet(output)
    downstream_points = (
        point_mm(81.11, 67.72), point_mm(81.11, 73.12), point_mm(81.20, 72.00),
        point_mm(82.40, 74.00), point_mm(86.91, 79.02), point_mm(85.50, 78.805),
        point_mm(85.60, 81.10), point_mm(83.40, 80.80),
    )
    for item in board.GetTracks():
        if (item.GetNetname() == "5V"
                and (pcbnew.ToMM(item.GetStart().x) >= 80.0
                     or pcbnew.ToMM(item.GetEnd().x) >= 80.0)
                and (pcbnew.ToMM(item.GetStart().y) >= 67.0
                     or pcbnew.ToMM(item.GetEnd().y) >= 67.0)):
            item.SetNet(output)


def ensure_interrupt_pullups(board: pcbnew.BOARD,
                             footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Fit deterministic 10 kOhm pull-ups on both MCP2515 INT lines."""
    # Give the MS_INT pull-up a short branch without running the onward trace
    # beneath its 3V3 pad.
    ms_int = board.FindNet("MS_INT")
    ms_old_a, ms_old_b = point_mm(63.67, 57.50), point_mm(72.00, 58.50)
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "MS_INT"
                and ((item.GetStart() == ms_old_a and item.GetEnd() == ms_old_b)
                     or (item.GetStart() == ms_old_b and item.GetEnd() == ms_old_a))):
            board.RemoveNative(item)
            for start, end in (
                ((63.67, 57.50), (68.20, 58.044)),
                ((68.20, 58.044), (72.00, 57.30)),
                ((72.00, 57.30), (72.00, 58.50)),
            ):
                _add_track(board, start, end, ms_int, 0.25)
    placements = {
        "R13": ((52.00, 66.00), "HS_INT", (51.20, 66.308), (54.00, 64.00)),
        "R14": ((69.00, 59.00), "MS_INT", (68.20, 58.044), (66.50, 60.80)),
    }
    three_v_three = board.FindNet("3V3")
    for ref, (position, signal_name, signal_tap, supply_via) in placements.items():
        if ref in footprints:
            if ref == "R14" and footprints[ref].GetPosition() in (
                    point_mm(69.00, 61.00), point_mm(69.00, 59.00),
                    point_mm(70.50, 59.00), point_mm(69.00, 57.00),
                    point_mm(66.00, 59.00), point_mm(70.50, 60.50),
                    point_mm(74.00, 60.50), point_mm(73.00, 64.00),
                    point_mm(64.00, 60.50)):
                move_footprint_keep_tracks(board, footprints[ref], position)
                old_supply_vias = (
                    (70.80, 61.00), (70.80, 59.00), (72.30, 59.00),
                    (70.80, 57.00), (65.80, 60.00), (69.80, 60.00),
                    (67.00, 60.00), (70.50, 60.50),
                    (73.50, 60.50),
                    (76.00, 60.50),
                    (75.00, 64.00),
                    (62.50, 60.50),
                )
                if any(isinstance(item, pcbnew.PCB_VIA)
                       and item.GetPosition() == point_mm(*supply_via)
                       for item in board.GetTracks()):
                    pass
                elif any(isinstance(item, pcbnew.PCB_VIA)
                         and item.GetPosition() in tuple(point_mm(*xy) for xy in old_supply_vias)
                         for item in board.GetTracks()):
                    move_via_from_any(board, old_supply_vias, supply_via)
                else:
                    _add_via(board, supply_via, three_v_three)
            elif ref == "R14" and footprints[ref].GetPosition() == point_mm(*position):
                move_via_from_any(board, (
                    (70.80, 59.00), (69.80, 60.00), (67.00, 60.00),
                    (70.50, 60.50),
                ), supply_via)
            if ref == "R13" and (footprints[ref].GetPosition() == point_mm(50.00, 61.00)
                                 or footprints[ref].GetPosition() == point_mm(49.50, 65.00)):
                old_via = ((51.80, 61.00) if footprints[ref].GetPosition() == point_mm(50.00, 61.00)
                           else (51.30, 65.00))
                move_footprint_keep_tracks(board, footprints[ref], position)
                move_via(board, old_via, (55.80, 66.00))
            if ref == "R13" and footprints[ref].GetPosition() == point_mm(54.00, 66.00):
                old_pad = point_mm(54.80, 66.00)
                for item in list(board.GetTracks()):
                    if (not isinstance(item, pcbnew.PCB_VIA)
                            and item.GetNetname() == "3V3"
                            and (item.GetStart() == old_pad or item.GetEnd() == old_pad)):
                        board.RemoveNative(item)
                move_footprint_keep_tracks(board, footprints[ref], position)
                _add_track(board, (52.80, 66.00), supply_via, three_v_three, 0.25)
                _add_via(board, supply_via, three_v_three)
            elif ref == "R13" and footprints[ref].GetPosition() == point_mm(*position):
                move_via_from_any(board, ((52.80, 67.20),), supply_via)
            continue
        signal = board.FindNet(signal_name)
        resistor = _new_top_footprint(
            board, ref, "CRCW060310K0FKEA", position, (1.6, 0.8)
        )
        _add_smd_pad(resistor, "1", (-0.80, 0), (0.90, 0.95), signal)
        _add_smd_pad(resistor, "2", (0.80, 0), (0.90, 0.95), three_v_three)
        signal_pad = (position[0] - 0.80, position[1])
        supply_pad = (position[0] + 0.80, position[1])
        _add_track(board, signal_pad, signal_tap, signal, 0.25)
        _add_track(board, supply_pad, supply_via, three_v_three, 0.25)
        _add_via(board, supply_via, three_v_three)
        footprints[ref] = resistor

    # R14's 3V3 via must sit left of the internal SW_VBAT route.  Dogleg the
    # F.Cu connection below both resistor pads so it cannot cross pad 1.
    r14_supply_pad = point_mm(69.80, 59.00)
    r14_supply_via = point_mm(66.50, 60.80)
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "3V3"
                and (item.GetStart() in (r14_supply_pad, r14_supply_via)
                     or item.GetEnd() in (r14_supply_pad, r14_supply_via))):
            board.RemoveNative(item)
    _add_track(board, (69.80, 59.00), (69.80, 60.80), three_v_three, 0.25)
    _add_track(board, (69.80, 60.80), (66.50, 60.80), three_v_three, 0.25)


def keep_user_silkscreen_clear(board: pcbnew.BOARD) -> None:
    """Lock the owner's approved silkscreen arrangement across regeneration."""
    for item in board.GetDrawings():
        if not isinstance(item, pcbnew.PCB_TEXT) or item.GetLayer() != pcbnew.F_SilkS:
            continue
        text = item.GetText().strip().upper()
        if text == "ESP32C3":
            item.SetPosition(point_mm(64.00, 47.45))
            item.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
        elif text == "SUPERMINI":
            item.SetPosition(point_mm(66.00, 47.45))
            item.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
        elif text == "GMLAN USB":
            item.SetPosition(point_mm(56.00, 58.50))
            item.SetTextSize(point_mm(1.778, 1.778))
        elif text == "REV 1.0":
            item.SetPosition(point_mm(53.50, 62.00))
        elif text in {"C", "A", "N"} and pcbnew.ToMM(item.GetPosition().x) < 83.0:
            target_y = {"C": 88.50, "A": 90.50, "N": 92.50}[text]
            item.SetPosition(point_mm(78.00, target_y))
        elif text in {"G", "N", "D"} and pcbnew.ToMM(item.GetPosition().x) > 83.0:
            target_y = {"G": 88.50, "N": 90.50, "D": 92.50}[text]
            item.SetPosition(point_mm(88.00, target_y))


def correct_j1_fab_geometry(board: pcbnew.BOARD,
                            footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Repair J1 fabrication geometry without changing user silkscreen."""
    j1 = footprints["J1"]
    fab_rectangles = [
        item for item in j1.GraphicalItems()
        if item.GetLayer() == pcbnew.F_Fab
        and isinstance(item, pcbnew.PCB_SHAPE)
        and item.GetShape() == pcbnew.SHAPE_T_RECT
    ]
    if len(fab_rectangles) != 1:
        raise RuntimeError(f"Expected one J1 F.Fab rectangle; found {len(fab_rectangles)}")
    fab_rectangles[0].SetStart(point_mm(-11.26, -9.00) + j1.GetPosition())
    fab_rectangles[0].SetEnd(point_mm(11.26, 9.00) + j1.GetPosition())

    rail_positions = {"5V": (48.00, 37.50), "GND": (51.00, 37.50),
                      "3V3": (54.00, 37.50)}
    for item in board.GetDrawings():
        if (isinstance(item, pcbnew.PCB_TEXT)
                and item.GetLayer() == pcbnew.F_SilkS
                and item.GetText() in {"5V", "GND", "3V3"}):
            item.SetPosition(point_mm(*rail_positions[item.GetText()]))
            item.SetTextThickness(pcbnew.FromMM(DFM_RAIL_LABEL_WIDTH_MM))
            item.SetTextSize(point_mm(0.90, DFM_RAIL_LABEL_HEIGHT_MM))
            item.SetBold(True)



def correct_audited_footprints(board: pcbnew.BOARD,
                               footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Apply assembly-critical package and orientation documentation fixes."""
    c11 = footprints["C11"]
    configure_two_terminal_package(board, c11, 1.00, (1.10, 1.30))
    for item in list(c11.GraphicalItems()):
        if item.GetLayer() == pcbnew.F_Fab:
            c11.Remove(item)
    _add_body_rectangle(c11, 2.00, 1.25)

    # D3's former rectangle used board-absolute coordinates inside a footprint
    # and consequently appeared near the global origin after reload.
    d3 = footprints["D3"]
    for item in list(d3.GraphicalItems()):
        if item.GetLayer() == pcbnew.F_Fab:
            d3.Remove(item)
    _add_body_rectangle(d3, 2.90, 2.50)

    # NUP1105L is bidirectional between its two anodes (pins 1 and 2). Pin 3
    # is the common cathode and must remain unused for this configuration.
    d3.FindPadByNumber("1").SetNet(board.FindNet("GND"))
    d3.FindPadByNumber("2").SetNet(board.FindNet("SW_CAN"))
    d3.FindPadByNumber("3").SetNetCode(0)
    pin2 = d3.FindPadByNumber("2").GetPosition()
    pin3 = d3.FindPadByNumber("3").GetPosition()
    for track in list(board.GetTracks()):
        if isinstance(track, pcbnew.PCB_VIA):
            continue
        if (track.GetStart() in (pin2, pin3)
                or track.GetEnd() in (pin2, pin3)):
            board.RemoveNative(track)
    _add_track(
        board,
        (pcbnew.ToMM(pin2.x), pcbnew.ToMM(pin2.y)),
        (80.40, 85.40),
        board.FindNet("SW_CAN"),
        0.30,
        pcbnew.F_Cu,
    )
    # This via only served D3 pin 2 when that pin was incorrectly grounded.
    for item in list(board.GetTracks()):
        if (isinstance(item, pcbnew.PCB_VIA)
                and item.GetPosition() == point_mm(76.85, 85.45)
                and item.GetNetname() == "GND"):
            board.RemoveNative(item)

    # Visible pin-1 dots make manual inspection agree with the CPL preview.
    for ref in ("U1", "U2", "U3", "U4", "U5", "U6", "D1", "D2", "D3"):
        footprint = footprints[ref]
        for item in list(footprint.GraphicalItems()):
            if item.GetLayer() == pcbnew.F_SilkS:
                footprint.Remove(item)
        pad = footprint.FindPadByNumber("1")
        centre = footprint.GetPosition()
        vector = pad.GetPosition() - centre
        length = math.hypot(vector.x, vector.y)
        marker_centre = pad.GetPosition() + pcbnew.VECTOR2I(
            round(vector.x / length * pcbnew.FromMM(1.25)),
            round(vector.y / length * pcbnew.FromMM(1.25)),
        )
        # D1 is close to the left board edge. Keep its dot beside pad 1 while
        # pulling it inward enough to satisfy the silkscreen-to-edge rule.
        if ref == "D1":
            marker_centre = footprint.GetPosition() + point_mm(-1.35, 2.00)
        marker = pcbnew.PCB_SHAPE(footprint, pcbnew.SHAPE_T_CIRCLE)
        marker.SetLayer(pcbnew.F_SilkS)
        marker.SetWidth(pcbnew.FromMM(0.18))
        marker.SetStart(marker_centre)
        marker.SetEnd(marker_centre + point_mm(0.25, 0.00))
        footprint.Add(marker)


def correct_vias_in_smd_pads(board: pcbnew.BOARD,
                              footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Move every audited open via out of solderable SMD pad geometry."""
    relocations = {
        "U5.2": (((80.25, 76.46), (79.70, 76.46)), (79.50, 76.46)),
        "U5.3": (((80.25, 77.73), (79.70, 77.73)), (79.50, 77.73)),
        "U5.5": ((86.91, 79.02), (87.50, 79.02)),
        "U5.6": ((86.91, 77.22), (87.50, 77.22)),
        "U5.8": (((86.75, 75.19), (87.35, 75.19), (86.00, 73.70), (83.50, 74.995), (83.50, 76.90)), (88.00, 74.995)),
        "C13.1": ((62.00, 61.20), (62.55, 60.90)),
        "C5.2": ((62.10, 68.80), (62.65, 68.80)),
        "U4.2": (((73.75, 82.135), (74.30, 82.135), (75.00, 82.135), (74.30, 82.60), (73.90, 82.50), (71.70, 82.135)), (70.50, 82.135)),
        "U4.3": (((73.75, 80.865), (74.30, 80.865), (75.00, 80.865), (74.30, 80.40), (73.90, 80.50), (71.70, 80.865)), (70.50, 80.865)),
        "U4.5": ((67.00, 79.595), (66.45, 79.595)),
        "U4.8": (((67.25, 83.405), (66.65, 83.405), (65.50, 83.405), (66.00, 84.40), (69.30, 83.405), (70.50, 83.405)), (66.20, 83.55)),
        "R1.2": ((62.175, 66.50), (62.70, 66.50)),
        "U2.17": ((66.00, 73.475), (65.45, 73.475)),
        "U2.20": (((66.00, 75.80), (65.45, 75.80),
                    (65.20, 76.10)), (65.75, 75.50)),
        "C11.1": (((80.325, 68.50), (79.75, 68.50)), (81.00, 67.20)),
        "C11.2": (((83.825, 68.50), (84.40, 68.50), (83.825, 67.55)), (83.825, 67.00)),
        "C2.2": (((47.10, 69.30), (46.55, 69.30)), (47.00, 68.00)),
        "L1.2": (((86.30, 83.50), (87.45, 83.50)), (87.90, 83.50)),
        "C18.1": ((56.00, 52.50), (55.35, 52.50)),
        "C18.2": (((59.30, 53.20), (59.85, 53.35)), (60.20, 53.20)),
        "U3.2": (((51.25, 80.865), (50.70, 80.865),
                   (50.50, 80.865)), (50.50, 79.50)),
        "U3.3": (((51.25, 82.135), (50.70, 82.135), (50.50, 82.135),
                  (50.50, 82.50)), (50.50, 81.77)),
        "U3.5": (((58.00, 83.405), (54.50, 81.50), (58.50, 82.50), (58.50, 81.00)), (58.55, 83.405)),
        "U3.8": (((57.75, 79.595), (58.35, 79.595), (58.50, 79.595)), (58.50, 80.00)),
    }
    for key, (old_xy, new_xy) in relocations.items():
        ref, pad_number = key.split(".")
        pad = footprints[ref].FindPadByNumber(pad_number)
        old_positions = old_xy if isinstance(old_xy[0], tuple) else (old_xy,)
        known_points = (*old_positions, new_xy)
        if (key in {"U3.5", "U5.8"}
                and not any(isinstance(item, pcbnew.PCB_VIA)
                            and item.GetPosition() in tuple(point_mm(*p) for p in known_points)
                            for item in board.GetTracks())):
            _add_via(board, new_xy, pad.GetNet())
        else:
            move_via_from_any(board, old_positions, new_xy)
        pad_pos = pad.GetPosition()
        _add_track(
            board,
            (pcbnew.ToMM(pad_pos.x), pcbnew.ToMM(pad_pos.y)),
            new_xy,
            pad.GetNet(),
            0.25,
            pcbnew.F_Cu,
        )

    # Route HS_CANL around the new U3.5 ground dogbone. The former vertical
    # segment occupied the only safe outward via corridor for that SOIC pad.
    hs_canl = board.FindNet("HS_CANL")
    old_a, old_b = point_mm(58.61, 82.72), point_mm(58.61, 84.12)
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "HS_CANL"
                and ((item.GetStart() == old_a and item.GetEnd() == old_b)
                     or (item.GetStart() == old_b and item.GetEnd() == old_a))):
            board.RemoveNative(item)
    for start, end in (
        ((58.61, 82.72), (59.50, 82.72)),
        ((59.50, 82.72), (59.50, 84.12)),
        ((59.50, 84.12), (58.61, 84.12)),
    ):
        _add_track(board, start, end, hs_canl, 0.25, pcbnew.F_Cu)

    # U5 pin 8 needs an outward GND dogbone. Move the SW_CAN_PRE loop to the
    # component's left/under-body corridor so it cannot cross that dogbone.
    sw_pre = board.FindNet("SW_CAN_PRE")
    obsolete_sw_edges = tuple(
        (point_mm(*start), point_mm(*end)) for start, end in (
            ((86.41, 76.42), (87.01, 76.42)),
            ((87.01, 76.42), (87.61, 75.82)),
            ((87.61, 75.82), (87.61, 74.52)),
            ((87.61, 74.52), (86.11, 73.02)),
            ((86.11, 73.02), (85.51, 73.02)),
        )
    )
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "SW_CAN_PRE"
                and any((item.GetStart() == a and item.GetEnd() == b)
                        or (item.GetStart() == b and item.GetEnd() == a)
                        for a, b in obsolete_sw_edges)):
            board.RemoveNative(item)
    for start, end in (
        ((84.91, 76.42), (83.50, 75.50)),
        ((83.50, 75.50), (83.50, 73.00)),
        ((83.50, 73.00), (85.51, 73.02)),
    ):
        _add_track(board, start, end, sw_pre, 0.25, pcbnew.F_Cu)


def correct_2026_10_22_via_clearances(board: pcbnew.BOARD) -> None:
    """Give the seven audited dogbone vias at least 0.20 mm pad clearance."""
    relocations = (
        (((59.20, 64.000),), (58.85, 64.000)),  # R3.1 HS_RESET
        (((52.55, 46.000), (52.55, 45.750), (51.60, 46.000),
          (53.50, 46.000)), (52.55, 48.000)),  # U6.3 BOOST_FB
    )
    for old_positions, new_xy in relocations:
        move_via_from_any(board, old_positions, new_xy)

    # Moving U5.3 away from its pad needs a short local detour in the SW_RX
    # trunk.  The rest of that long route stays in its established corridor.
    sw_rx = board.FindNet("SW_RX")
    obsolete = (
        (point_mm(79.00, 64.72), point_mm(79.00, 78.00)),
        (point_mm(78.60, 64.72), point_mm(78.60, 78.00)),
        (point_mm(79.00, 64.72), point_mm(79.00, 76.80)),
        (point_mm(79.00, 76.80), point_mm(78.50, 77.30)),
        (point_mm(78.50, 77.30), point_mm(78.50, 78.50)),
        (point_mm(78.50, 78.50), point_mm(79.00, 78.50)),
    )
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "SW_RX"
                and any((item.GetStart() == a and item.GetEnd() == b)
                        or (item.GetStart() == b and item.GetEnd() == a)
                        for a, b in obsolete)):
            board.RemoveNative(item)
    move_track_endpoints(board, point_mm(78.60, 64.72), point_mm(79.00, 64.72))
    move_track_endpoints(board, point_mm(78.60, 78.00), point_mm(79.00, 78.50))
    move_track_endpoints(board, point_mm(79.00, 78.00), point_mm(79.00, 78.50))
    for start, end in (
        ((79.00, 64.72), (79.00, 76.00)),
        ((79.00, 76.00), (78.50, 76.50)),
        ((78.50, 76.50), (78.50, 78.50)),
        ((78.50, 78.50), (79.00, 78.50)),
    ):
        _add_track(board, start, end, sw_rx, 0.25, pcbnew.F_Cu)

    # The new BOOST_FB via sits between U6 pins 3 and 4.  Dogleg the unrelated
    # 5 V feed on In1.Cu above it while preserving both established endpoints.
    five_v = board.FindNet("5V")
    obsolete_five_v = (
        (point_mm(51.00, 48.00), point_mm(56.00, 46.00)),
        (point_mm(51.00, 48.00), point_mm(51.50, 47.20)),
        (point_mm(51.50, 47.20), point_mm(56.00, 46.00)),
    )
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "5V"
                and item.GetLayer() == pcbnew.In1_Cu
                and any((item.GetStart() == a and item.GetEnd() == b)
                        or (item.GetStart() == b and item.GetEnd() == a)
                        for a, b in obsolete_five_v)):
            board.RemoveNative(item)
    for start, end in (
        ((51.00, 48.00), (51.50, 47.20)),
        ((51.50, 47.20), (56.00, 46.00)),
    ):
        _add_track(board, start, end, five_v, 0.50, pcbnew.In1_Cu)


def correct_2026_10_24_via_clearances(board: pcbnew.BOARD) -> None:
    """Clear every via-to-SMD proximity found by the global DFM audit."""
    relocations = (
        (((50.50, 80.865),), (50.50, 79.50)),   # C7.2 / U3.2 GND
        (((88.00, 81.50),), (88.10, 82.10)),    # C10.2 GND
        (((65.45, 75.80), (65.20, 76.10)), (65.75, 75.50)),  # R4.2 / U2.20
        (((65.80, 74.775), (65.40, 74.775), (65.20, 74.00),
          (64.00, 74.00), (63.80, 74.30)), (63.20, 74.00)),  # U2.19
        (((74.325, 81.50), (74.50, 81.50)), (75.20, 80.40)),  # C8.1 / U4.2
    )
    for old_positions, new_xy in relocations:
        move_via_from_any(board, old_positions, new_xy)

    def replace_route(net_name: str, layer: int,
                      obsolete: tuple[tuple[tuple[float, float],
                                            tuple[float, float]], ...],
                      replacement: tuple[tuple[tuple[float, float],
                                               tuple[float, float]], ...]) -> None:
        net = board.FindNet(net_name)
        obsolete_points = tuple(
            (point_mm(*start), point_mm(*end)) for start, end in obsolete
        )
        for item in list(board.GetTracks()):
            if (isinstance(item, pcbnew.PCB_VIA)
                    or item.GetNetname() != net_name
                    or item.GetLayer() != layer):
                continue
            if any((item.GetStart() == start and item.GetEnd() == end)
                   or (item.GetStart() == end and item.GetEnd() == start)
                   for start, end in obsolete_points):
                board.RemoveNative(item)
        for start, end in replacement:
            _add_track(board, start, end, net, 0.25, layer)

    # Make room for the relocated C7/U3 ground via without crossing HS_RX or
    # running the U3.2 fanout beside the exposed U3.1 mask opening.
    replace_route("HS_RX", pcbnew.F_Cu, (
        ((50.51, 78.40), (50.51, 79.52)),
        ((50.51, 79.52), (49.01, 79.52)),
        ((49.01, 79.52), (49.01, 81.42)),
        ((50.51, 78.40), (50.51, 78.80)),
        ((50.51, 78.80), (49.01, 78.80)),
        ((49.01, 78.80), (49.01, 81.42)),
        ((50.51, 78.40), (49.80, 78.90)),
        ((49.80, 78.90), (49.80, 79.52)),
        ((49.80, 79.52), (49.01, 79.52)),
    ), (
        ((50.51, 78.40), (49.80, 78.90)),
        ((49.80, 78.90), (49.80, 79.52)),
        ((49.80, 79.52), (49.01, 79.52)),
        ((49.01, 79.52), (49.01, 81.42)),
    ))
    replace_route("GND", pcbnew.F_Cu, (
        ((52.025, 80.865), (50.50, 79.50)),
        ((49.80, 80.50), (50.50, 79.50)),
        ((52.025, 80.865), (51.20, 80.865)),
        ((51.20, 80.865), (50.50, 80.20)),
        ((50.50, 80.20), (50.50, 79.50)),
        ((49.80, 80.50), (49.80, 79.50)),
        ((49.80, 79.50), (50.50, 79.50)),
        ((49.80, 80.50), (50.30, 80.50)),
        ((50.30, 80.50), (50.50, 80.20)),
    ), (
        ((52.025, 80.865), (51.20, 80.865)),
        ((51.20, 80.865), (50.50, 80.20)),
        ((50.50, 80.20), (50.50, 79.50)),
        ((49.80, 80.50), (50.30, 80.50)),
        ((50.30, 80.50), (50.50, 80.20)),
    ))

    # Route MS_RESET above R4.2 and the SCK corridor before dropping to B.Cu.
    replace_route("MS_RESET", pcbnew.F_Cu, (
        ((67.00, 74.775), (63.80, 74.30)),
        ((67.00, 74.775), (63.20, 74.00)),
        ((67.00, 74.775), (66.00, 74.775)),
        ((66.00, 74.775), (65.50, 74.20)),
        ((65.50, 74.20), (63.80, 74.30)),
        ((65.50, 74.20), (63.20, 74.00)),
    ), (
        ((67.00, 74.775), (66.00, 74.775)),
        ((66.00, 74.775), (65.50, 74.20)),
        ((65.50, 74.20), (63.20, 74.00)),
    ))

    # Drop the long SCK run slightly above the relocated MS_RESET via.
    replace_route("SCK", pcbnew.F_Cu, (
        ((58.91, 73.52), (64.31, 73.52)),
        ((64.31, 73.52), (66.31, 71.52)),
        ((58.91, 73.52), (59.20, 73.20)),
        ((59.20, 73.20), (64.31, 73.20)),
        ((64.31, 73.20), (66.31, 71.52)),
    ), (
        ((58.91, 73.52), (59.20, 73.20)),
        ((59.20, 73.20), (64.31, 73.20)),
        ((64.31, 73.20), (66.31, 71.52)),
    ))



def remove_ms_tx_enable_loop(board: pcbnew.BOARD) -> None:
    """Remove the obsolete parallel branch around U2, retaining one route."""
    loop_edges = (
        ((73.50, 75.42), (69.81, 75.42)),
        ((69.81, 75.42), (68.41, 76.82)),
        ((68.41, 76.82), (68.41, 77.32)),
        ((68.41, 77.32), (68.21, 77.52)),
        ((68.21, 77.52), (68.31, 77.42)),
        ((68.31, 77.42), (68.31, 73.72)),
        ((68.31, 73.72), (68.11, 73.52)),
        ((68.11, 73.52), (68.11, 71.92)),
        ((68.11, 71.92), (65.00, 72.00)),
        ((65.00, 72.00), (64.00, 76.00)),
        ((64.00, 76.00), (64.00, 80.50)),
        ((64.00, 80.50), (70.00, 82.00)),
        ((70.00, 82.00), (73.50, 78.50)),
    )
    points = tuple((point_mm(*a), point_mm(*b)) for a, b in loop_edges)
    for item in list(board.GetTracks()):
        if item.GetNetname() != "MS_TX_ENABLE":
            continue
        if isinstance(item, pcbnew.PCB_VIA):
            if item.GetPosition() in (point_mm(68.21, 77.52), point_mm(65.00, 72.00)):
                board.RemoveNative(item)
        elif any((item.GetStart() == a and item.GetEnd() == b)
                 or (item.GetStart() == b and item.GetEnd() == a)
                 for a, b in points):
            board.RemoveNative(item)


def remove_duplicate_tracks(board: pcbnew.BOARD) -> None:
    """Discard exact same-net track duplicates left by earlier generators."""
    seen = set()
    for item in list(board.GetTracks()):
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        ends = tuple(sorted((
            (item.GetStart().x, item.GetStart().y),
            (item.GetEnd().x, item.GetEnd().y),
        )))
        key = (item.GetNetCode(), item.GetLayer(), item.GetWidth(), ends)
        if key in seen:
            board.RemoveNative(item)
        else:
            seen.add(key)


def apply_dfm_fixes(board: pcbnew.BOARD, footprints: dict[str, pcbnew.FOOTPRINT]) -> None:
    """Keep JLCDFM fixes persistent across every manufacturing regeneration."""
    configure_can_tvs(board, footprints["D1"])
    configure_can_tvs(board, footprints["D2"])
    for ref in ("U3", "U4", "U5"):
        configure_two_row_package(board, footprints[ref], 2.475, (1.95, 0.60))
    for ref in ("Y1", "Y2"):
        configure_two_terminal_package(board, footprints[ref], 2.05, (1.90, 2.40))
    configure_two_terminal_package(board, footprints["L1"], 2.25, (1.30, 3.60))

    # The terminal lead diagonal is 0.943 mm; 1.20 mm finished holes give
    # useful insertion tolerance while retaining a 0.40 mm annular ring.
    for ref in ("J3", "J4", "J5"):
        for pad in footprints[ref].Pads():
            pad.SetDrillSize(point_mm(1.20, 1.20))
            pad.SetSize(point_mm(2.00, 2.00))

    # JLCDFM report 3: give the THT terminal blocks more assembly clearance
    # while keeping both CAN TVS devices immediately behind their connectors.
    move_footprint_keep_tracks(board, footprints["D1"], (48.00, 84.10))
    move_footprint_keep_tracks(board, footprints["D2"], (64.50, 84.10))
    extend_board_and_move_can_connectors(board, footprints)

    # Keep TCAN3404 SHDN explicitly low; the datasheet says its weak internal
    # bias is a failsafe and should not be the design bias in noisy systems.
    # Pin 8 STB remains tied low to select normal high-speed operation.
    for ref in ("U3", "U4"):
        footprints[ref].FindPadByNumber("5").SetNet(board.FindNet("GND"))

    # These three original dogbones were the only via-to-SMD proximity warnings.
    move_via_from_any(board, ((59.25, 69.575), (60.00, 69.575),
                              (60.50, 69.575), (59.70, 69.30),
                              (59.20, 67.80)), (58.00, 67.80))
    move_via(board, (59.20, 71.525), (59.50, 71.525))
    move_via(board, (66.30, 73.475), (66.00, 73.475))

    # Keep the shared SPI dogbones clear after increasing via diameter.
    move_via_from_any(board, ((60.00, 72.175),), (60.50, 72.175))

    # JLCDFM report 2: remove the three via-in-pad cases and the remaining
    # four marginal via-to-SMD placements.
    move_via_from_any(board, ((48.00, 83.510), (48.00, 82.50),
                              (48.00, 81.60)), (48.00, 82.20))
    move_via_from_any(board, ((64.50, 83.510), (64.50, 82.50),
                              (64.50, 81.60)), (66.20, 83.55))
    move_via_from_any(board, ((47.50, 74.075), (48.40, 74.075)),
                      (47.10, 69.30))
    move_via_from_any(board, ((47.50, 75.825), (48.40, 75.825)),
                      (47.10, 79.50))
    move_via_from_any(
        board, ((74.80, 67.50), (76.50, 67.20), (75.61, 67.720),
                (74.20, 66.80), (74.00, 69.50), (75.00, 74.50),
                (74.50, 77.50), (72.00, 75.425)),
        (73.50, 78.50),
    )

    # Separate load-capacitor and pull-up pads that JLCDFM measured at 0.08 mm.
    move_footprint_keep_tracks(board, footprints["C3"], (77.50, 65.80))
    move_footprint_keep_tracks(board, footprints["C4"], (77.50, 75.20))
    move_via_from_any(
        board, ((79.175, 68.300), (79.80, 68.30), (79.175, 67.50),
                (80.00, 67.50)), (78.30, 67.50),
    )
    move_via_from_any(
        board, ((79.175, 72.800), (79.80, 72.80), (79.175, 73.60),
                (80.00, 73.60)), (78.30, 73.60),
    )
    move_footprint_keep_tracks(board, footprints["R6"], (74.50, 86.00))
    move_footprint_keep_tracks(board, footprints["C5"], (60.60, 68.80))
    move_via_from_any(board, ((61.675, 68.800),), (62.10, 68.80))

    # Keep the HS_RESET dogbone clear of C13.1.  The former (61.70, 61.20)
    # position overlapped the 0603 pad edge and could wick solder into the via.
    move_via_from_any(board, ((61.70, 61.20),), (62.00, 61.20))
    move_via_from_any(board, ((82.11, 74.22),), (82.40, 74.00))

    # Restore the established routed locations when regenerating a board that
    # may have been inspected with experimental courtyard-placement changes.
    for ref, target in {
        "C1": (47.50, 77.50),
        "C2": (48.50, 69.00),
        "C9": (82.60, 80.80),
        "C10": (86.40, 81.10),
        # Clear the verified 7.5 mm-deep J5 body/courtyard.
        "D3": (78.80, 84.10),
        "L1": (84.50, 84.00),
        "Y1": (48.90, 74.45),
        "Y2": (76.10, 70.55),
    }.items():
        move_footprint_keep_tracks(board, footprints[ref], target)
    correct_vias_in_smd_pads(board, footprints)
    place_footprint_keep_tracks(board, footprints["C1"], (47.85, 78.50), 180.0)
    place_footprint_keep_tracks(board, footprints["C2"], (48.50, 69.00), 180.0)
    move_footprint_keep_tracks(board, footprints["U2"], (70.00, 72.50))
    move_footprint_keep_tracks(board, footprints["U5"], (83.50, 76.90))

    # The U3 pin-2 and C7 ground vias were only 0.061 mm apart.  This was the
    # remaining pair reported twice (F.Cu/B.Cu) as a 0.06 mm pad spacing.
    merge_via_into_existing(board, ((50.675, 80.500), (50.675, 79.600)),
                            (51.250, 80.865))

    # Local route shaping around the wider vias and the new SOT-23 TVS pads.
    move_track_endpoints(board, point_mm(84.21, 61.52), point_mm(84.70, 60.50))
    move_track_endpoints(board, point_mm(77.51, 64.72), point_mm(79.00, 64.72))
    move_track_endpoints(board, point_mm(77.51, 76.52), point_mm(79.00, 76.52))
    move_track_endpoints(board, point_mm(78.10, 64.72), point_mm(79.00, 64.72))
    move_track_endpoints(board, point_mm(78.10, 76.52), point_mm(79.00, 76.52))
    for old in ((53.31, 76.72), (53.55, 76.55), (53.75, 76.40),
                (54.00, 76.20), (54.30, 76.00), (55.00, 75.50)):
        move_track_endpoints(board, point_mm(*old), point_mm(54.50, 76.00))
    move_via_from_any(board, ((79.175, 67.50), (80.00, 67.50)), (78.30, 67.50))
    move_via_from_any(board, ((79.175, 73.60), (80.00, 73.60)), (78.30, 73.60))
    move_via_from_any(board, ((87.20, 82.20),), (88.00, 81.50))

    # Move the long MS_TX_ENABLE link to an internal layer.  Both endpoints
    # are through-vias, so this avoids the crystal and HS-TX traces without
    # adding transitions or stubs.
    enable_edges = (
        ((75.61, 65.62), (79.71, 61.52)),
        ((74.50, 77.50), (75.61, 65.62)),
        ((71.41, 71.92), (74.50, 77.50)),
        ((79.71, 61.52), (79.50, 76.50)),
        ((79.50, 76.50), (74.50, 77.50)),
        ((74.50, 77.50), (68.21, 77.52)),
        ((79.50, 76.50), (72.00, 75.425)),
        ((72.00, 75.425), (68.21, 77.52)),
        ((79.71, 61.52), (79.50, 71.50)),
        ((79.50, 71.50), (75.00, 72.50)),
        ((75.00, 72.50), (72.00, 75.425)),
        ((72.00, 75.425), (73.00, 75.425)),
        ((68.11, 71.92), (70.00, 73.00)),
        ((70.00, 73.00), (70.00, 75.425)),
        ((70.00, 75.425), (72.00, 75.425)),
        ((68.11, 71.92), (67.50, 74.00)),
        ((67.50, 74.00), (67.50, 79.50)),
        ((67.50, 79.50), (70.50, 80.00)),
        ((70.50, 80.00), (72.00, 78.50)),
        ((72.00, 78.50), (72.00, 75.425)),
        ((73.50, 78.50), (73.00, 75.425)),
        ((73.50, 78.50), (71.50, 78.50)),
        ((71.50, 78.50), (71.50, 76.50)),
        ((71.50, 76.50), (73.00, 75.425)),
        ((68.11, 71.92), (65.00, 72.00)),
        ((65.00, 72.00), (64.00, 76.00)),
        ((64.00, 76.00), (64.00, 80.50)),
        ((64.00, 80.50), (70.00, 82.00)),
        ((70.00, 82.00), (73.50, 78.50)),
        ((68.11, 71.92), (71.41, 71.92)),
        ((79.50, 71.50), (77.00, 72.00)),
        ((77.00, 72.00), (77.00, 77.00)),
        ((77.00, 77.00), (73.50, 78.50)),
    )
    for item in list(board.GetTracks()):
        if isinstance(item, pcbnew.PCB_VIA) or item.GetNetname() != "MS_TX_ENABLE":
            continue
        if item.GetLayer() in (pcbnew.In1_Cu, pcbnew.In2_Cu) or any(
            (item.GetStart() == point_mm(*a) and item.GetEnd() == point_mm(*b))
            or (item.GetStart() == point_mm(*b) and item.GetEnd() == point_mm(*a))
            for a, b in enable_edges
        ):
            board.RemoveNative(item)
    for start, end in (
        ((79.71, 61.52), (79.50, 71.50)),
        ((79.50, 71.50), (77.00, 72.00)),
        ((77.00, 72.00), (77.00, 77.00)),
        ((77.00, 77.00), (73.50, 78.50)),
    ):
        _add_track(board, start, end, board.FindNet("MS_TX_ENABLE"),
                   0.25, pcbnew.In2_Cu)
    for item in list(board.GetTracks()):
        if (isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "MS_TX_ENABLE"
                and item.GetPosition() in (point_mm(68.11, 71.92),
                                           point_mm(65.00, 72.00))):
            board.RemoveNative(item)
    _add_via(board, (65.00, 72.00), board.FindNet("MS_TX_ENABLE"))
    for start, end in (
        ((73.50, 78.50), (71.50, 78.50)),
        ((71.50, 78.50), (71.50, 76.50)),
        ((71.50, 76.50), (73.00, 75.425)),
    ):
        _add_track(board, start, end, board.FindNet("MS_TX_ENABLE"),
                   0.25, pcbnew.F_Cu)
    _add_track(board, (68.11, 71.92), (65.00, 72.00),
               board.FindNet("MS_TX_ENABLE"), 0.25, pcbnew.B_Cu)
    for start, end in (
        ((65.00, 72.00), (64.00, 76.00)),
        ((64.00, 76.00), (64.00, 80.50)),
        ((64.00, 80.50), (70.00, 82.00)),
        ((70.00, 82.00), (73.50, 78.50)),
    ):
        _add_track(board, start, end, board.FindNet("MS_TX_ENABLE"),
                   0.25, pcbnew.In1_Cu)

    # Approach the U3 RX route vertically so it clears the adjacent TX pad.
    hs_rx_edges = (
        ((54.50, 76.00), (50.51, 79.52)),
        ((54.50, 76.00), (50.51, 78.40)),
        ((50.51, 78.40), (50.51, 79.52)),
    )
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "HS_RX"
                and any(
                    (item.GetStart() == point_mm(*a) and item.GetEnd() == point_mm(*b))
                    or (item.GetStart() == point_mm(*b) and item.GetEnd() == point_mm(*a))
                    for a, b in hs_rx_edges
                )):
            board.RemoveNative(item)
    for start, end in (
        ((54.50, 76.00), (50.51, 78.40)),
        ((50.51, 78.40), (50.51, 79.52)),
    ):
        _add_track(board, start, end, board.FindNet("HS_RX"), 0.25, pcbnew.F_Cu)

    # Dogleg MS_TXD around both crystal-load ground vias.
    ms_txd_edges = (
        ((77.81, 50.12), (77.81, 79.72)),
        ((77.81, 50.12), (77.81, 72.50)),
        ((77.81, 72.50), (79.20, 73.00)),
        ((79.20, 73.00), (79.20, 74.20)),
        ((79.20, 74.20), (77.81, 74.70)),
        ((77.81, 74.70), (77.81, 79.72)),
        ((77.81, 50.12), (77.81, 65.50)),
        ((77.81, 65.50), (79.20, 66.00)),
        ((79.20, 66.00), (79.20, 69.00)),
        ((79.20, 69.00), (77.81, 70.00)),
        ((77.81, 70.00), (77.81, 72.50)),
    )
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "MS_TXD"
                and any(
                    (item.GetStart() == point_mm(*a) and item.GetEnd() == point_mm(*b))
                    or (item.GetStart() == point_mm(*b) and item.GetEnd() == point_mm(*a))
                    for a, b in ms_txd_edges
                )):
            board.RemoveNative(item)
    for start, end in (
        ((77.81, 50.12), (77.81, 65.50)),
        ((77.81, 65.50), (79.20, 66.00)),
        ((79.20, 66.00), (79.20, 69.00)),
        ((79.20, 69.00), (77.81, 70.00)),
        ((77.81, 70.00), (77.81, 72.50)),
        ((77.81, 72.50), (79.20, 73.00)),
        ((79.20, 73.00), (79.20, 74.20)),
        ((79.20, 74.20), (77.81, 74.70)),
        ((77.81, 74.70), (77.81, 79.72)),
    ):
        _add_track(board, start, end, board.FindNet("MS_TXD"), 0.25)
    move_via_from_any(board, ((80.75, 84.50),), (80.40, 85.40))
    move_track_endpoints(board, point_mm(47.31, 84.62), point_mm(47.00, 86.00))
    move_track_endpoints(board, point_mm(47.31, 84.82), point_mm(47.00, 86.20))
    move_track_endpoints(board, point_mm(64.10, 84.66), point_mm(63.50, 85.45))
    move_track_endpoints(board, point_mm(48.41, 39.62), point_mm(48.43, 39.76))
    # Remove the obsolete short 5 V test stub above the module header.
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA) and item.GetNetname() == "5V"
                and ((item.GetStart() == point_mm(48.43, 39.76)
                      and item.GetEnd() == point_mm(49.71, 38.32))
                     or (item.GetEnd() == point_mm(48.43, 39.76)
                         and item.GetStart() == point_mm(49.71, 38.32)))):
            board.RemoveNative(item)
    reroute_inner_miso(board)

    minimum_via = pcbnew.FromMM(DFM_MIN_VIA_DIAMETER_MM)
    standard_drill = pcbnew.FromMM(DFM_VIA_DRILL_MM)
    for item in board.GetTracks():
        if not isinstance(item, pcbnew.PCB_VIA):
            continue
        if item.GetWidth(pcbnew.F_Cu) < minimum_via:
            item.SetWidth(minimum_via)
        if item.GetDrillValue() < standard_drill:
            item.SetDrill(standard_drill)

    minimum_silk = pcbnew.FromMM(DFM_MIN_SILK_WIDTH_MM)
    for item in board.GetDrawings():
        if item.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            continue
        if isinstance(item, pcbnew.PCB_TEXT):
            if item.GetTextThickness() < minimum_silk:
                item.SetTextThickness(minimum_silk)
            # Keep the user-adjusted MS label clear of the nearby LS marking.
            if item.GetText().strip() == "MS" and item.GetLayer() == pcbnew.F_SilkS:
                item.SetPosition(point_mm(82.0, 50.5))
            # Preserve the owner's module identification while using the now
            # empty antenna corridor for ink instead of printing through the
            # relocated boost components.  Silkscreen contains no metal.
            if item.GetText().strip().upper() == "ESP32C3":
                item.SetPosition(point_mm(65.00, 47.45))
                item.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
            elif item.GetText().strip().upper() == "SUPERMINI":
                item.SetPosition(point_mm(67.30, 47.45))
                item.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
            elif item.GetText().strip().upper() == "GMLAN USB":
                item.SetPosition(point_mm(53.50, 58.20))
        elif hasattr(item, "GetWidth") and item.GetWidth() < minimum_silk:
            item.SetWidth(minimum_silk)

    # Footprint silk is not currently visible, but keep the fabrication rule
    # complete in case a future footprint enables any graphical item.
    for footprint in board.GetFootprints():
        for item in footprint.GraphicalItems():
            if item.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                continue
            if hasattr(item, "GetWidth") and item.GetWidth() < minimum_silk:
                item.SetWidth(minimum_silk)

    # A positive mask swell avoids JLCDFM's three 0.04 mm negative-expansion
    # warnings and still leaves 0.10 mm webs between the 0.65 mm-pitch TSSOP
    # pads (the previous report measured 0.20 mm before this 0.05 mm swell).
    board.GetDesignSettings().m_SolderMaskExpansion = pcbnew.FromMM(
        DFM_SOLDER_MASK_EXPANSION_MM
    )

    # JLCDFM report 4: the global +0.05 mm swell left only 0.10 mm mask
    # between adjacent MCP2515 pins.  A local +0.02 mm swell restores a
    # 0.16 mm web on U1/U2 while the rest of the board keeps +0.05 mm.
    for ref in ("U1", "U2"):
        for pad in footprints[ref].Pads():
            pad.SetLocalSolderMaskMargin(pcbnew.FromMM(DFM_TSSOP_MASK_EXPANSION_MM))



def split_refs(text: str) -> list[str]:
    return [item.strip() for item in text.split(",")]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    existing = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for ref, x, y in (("P1", 57.32, 39.76), ("P2", 57.32, 55.00)):
        if ref not in existing:
            fp = pcbnew.FOOTPRINT(board)
            fp.SetReference(ref)
            fp.SetValue("KH-2.54FH-1X8P-H8.5")
            fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            board.Add(fp)
        else:
            fp = existing[ref]
        fp.SetLayer(pcbnew.F_Cu)
        # Assembly-only helpers must not alter the user's silkscreen.
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    ensure_boost_supply(board, footprints)
    ensure_interrupt_pullups(board, footprints)
    keep_user_silkscreen_clear(board)
    correct_j1_fab_geometry(board, footprints)
    correct_audited_footprints(board, footprints)
    remove_ms_tx_enable_loop(board)
    remove_duplicate_tracks(board)
    # Keep these four small HS-CAN support parts in one visual column.
    # Routed endpoints follow the pads, so their topology is unchanged.
    for ref, target in {
        "C13": (60.75, 61.60),
        "R3": (60.75, 64.00),
        "R1": (60.75, 66.50),
        "C5": (60.75, 68.80),
    }.items():
        move_footprint_keep_tracks(board, footprints[ref], target)
    # The verified DFM geometry is already persisted in the canonical PCB.
    # Reapplying the historical migration routine moves routed footprints a
    # second time, so manufacturing regeneration must preserve that geometry.
    correct_vias_in_smd_pads(board, footprints)
    correct_2026_10_22_via_clearances(board)
    correct_2026_10_24_via_clearances(board)
    remove_duplicate_tracks(board)
    add_courtyards(board, footprints)

    values: dict[str, str] = {}
    for refs, _comment, _package, _manufacturer, mpn, _code, _process, _source in GROUPS:
        for ref in split_refs(refs):
            if ref in values:
                raise RuntimeError(f"Duplicate BOM reference: {ref}")
            values[ref] = mpn

    expected = set(footprints) - {"H1", "J1"}
    if set(values) != expected:
        raise RuntimeError(
            f"BOM/PCB reference mismatch; missing={sorted(expected-set(values))}, "
            f"extra={sorted(set(values)-expected)}"
        )

    # J1 remains electrically present and mechanically defines the 16 socket
    # holes, but the owner plugs the module in after receiving the assembled
    # board.  P1/P2 are the two physical female socket strips installed there.
    j1 = footprints["J1"]
    j1.SetValue("ESP32-C3-SuperMini (CLIENT SUPPLIED / DNP)")
    j1.SetDNP(True)
    j1.SetExcludedFromBOM(True)
    j1.SetExcludedFromPosFiles(True)
    validate_j1_orientation(j1)

    bottom_refs = sorted(fp.GetReference() for fp in board.GetFootprints()
                         if fp.IsFlipped())
    if bottom_refs:
        raise RuntimeError(
            f"All components must be on TOP; BOTTOM footprints: {bottom_refs}"
        )


    for ref, value in values.items():
        footprints[ref].SetValue(value)

    # Via diameters and a few dogbones are adjusted above.  Refill all copper
    # zones before saving so the stored Gerbers/DRC do not retain clearances
    # calculated for the previous geometry.
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    temporary_board = BOARD_PATH.with_suffix(".tmp.kicad_pcb")
    if not pcbnew.SaveBoard(str(temporary_board), board):
        raise RuntimeError(f"KiCad failed to save temporary board {temporary_board}")
    try:
        temporary_board.replace(BOARD_PATH)
    except OSError as exc:
        raise RuntimeError(
            f"Could not atomically replace {BOARD_PATH.name}; close KiCad, "
            "file previewers or sync clients and retry"
        ) from exc

    bom_path = OUT / "GMLAN_USB_JLCPCB_BOM.csv"
    bom_header = [
        "Comment", "Designator", "Footprint", "LCSC Part #",
        "Manufacturer", "Manufacturer Part Number", "Assembly Process",
        "Sourcing Note",
    ]
    bom_rows = [
        [comment, refs, package, code, manufacturer, mpn, process, source]
        for refs, comment, package, manufacturer, mpn, code, process, source
        in (*GROUPS, *ASSEMBLY_ONLY_GROUPS)
    ]
    def write_or_validate_csv(path, rows):
        try:
            with path.open("w", newline="", encoding="utf-8-sig") as handle:
                csv.writer(handle).writerows(rows)
            return
        except PermissionError:
            pass
        # Excel, antivirus scanners and cloud sync clients can temporarily hold
        # a Windows deny-write handle. Continuing is safe only if the existing
        # file is already equivalent at the CSV field level.
        with path.open("r", newline="", encoding="utf-8-sig") as handle:
            existing = list(csv.reader(handle))
        if existing != rows:
            raise RuntimeError(
                f"{path.name} is locked and its contents are not current"
            )
        print(f"Validated locked but current {path.name}")

    write_or_validate_csv(bom_path, [bom_header, *bom_rows])

    cpl_path = OUT / "GMLAN_USB_JLCPCB_CPL.csv"
    cpl_rows = [["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]]
    for ref in sorted(expected):
        fp = footprints[ref]
        pos = fp.GetPosition()
        x = pos.x / 1_000_000
        # KiCad's standard .pos convention negates PCB Y; JLC accepts it.
        y = -pos.y / 1_000_000
        rotation = (fp.GetOrientation().AsDegrees()
                    + CPL_ROTATION_OFFSETS.get(ref, 0.0)) % 360
        side = "bottom" if fp.IsFlipped() else "top"
        cpl_rows.append([ref, f"{x:.4f}mm", f"{y:.4f}mm", side, f"{rotation:.2f}"])
    for cap_ref, header_ref in (("JPC1", "JP1"), ("JPC2", "JP2"), ("JPC3", "JP3")):
        pos = footprints[header_ref].GetPosition()
        cpl_rows.append([
            cap_ref, f"{pos.x / 1_000_000:.4f}mm", f"{-pos.y / 1_000_000:.4f}mm",
            "top", "0.00",
        ])
    write_or_validate_csv(cpl_path, cpl_rows)

    manual_path = OUT / "GMLAN_USB_MANUAL_ASSEMBLY.csv"
    write_or_validate_csv(manual_path, [[
            "Item", "Quantity per PCB", "Manufacturer", "MPN", "LCSC Part #",
            "Install location", "Required service", "Default state",
        ], [
            "2.54mm black open-top jumper cap", "3", "XKB Connection", "X2541-A1NIB",
            "C2938578", "JP1,JP2,JP3", "Fit after THT soldering",
            "All three fitted CLOSED (TX enabled)",
        ]])

    sourcing_path = OUT / "GMLAN_USB_GLOBAL_SOURCING.csv"
    sourcing_rows = [["Designator", "Manufacturer", "Manufacturer Part Number", "Footprint", "Action"]]
    for refs, _comment, package, manufacturer, mpn, code, _process, source in GROUPS:
        if not code or "Global Sourcing" in source:
            sourcing_rows.append([refs, manufacturer, mpn, package, "Order through Global Sourcing before PCBA order"])
    write_or_validate_csv(sourcing_path, sourcing_rows)

    dnp_path = OUT / "GMLAN_USB_DNP.csv"
    write_or_validate_csv(dnp_path, [
        ["Designator", "Part", "Reason", "Instruction"],
        [
            "J1", "ESP32-C3 SuperMini", "Client supplied plug-in module",
            "Do not fit the module; populate P1 and P2 female sockets in its two rows of holes",
        ],
    ])

    print(f"Updated {BOARD_PATH.name}; wrote {bom_path.name}, {cpl_path.name}, manual and sourcing lists")


if __name__ == "__main__":
    main()
