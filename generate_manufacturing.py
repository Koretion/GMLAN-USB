"""Regenerate verified Gerber, drill and JLCPCB PCBA packages.

This is the single production entry point.  It deliberately starts from the
current user-edited PCB, preserves board text and rejects printable footprint
reference/value fields before creating any upload ZIP.
"""

from __future__ import annotations

import csv
import math
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parent
BOARD = ROOT / "GMLAN_USB.kicad_pcb"
SCHEMATIC = ROOT / "GMLAN_USB.kicad_sch"
MANUFACTURING = Path(os.environ.get(
    "GMLAN_USB_MANUFACTURING_OUT", ROOT / "Manufacturing"))
ASSEMBLY = Path(os.environ.get("GMLAN_USB_ASSEMBLY_OUT", ROOT / "Assembly"))
KICAD = Path(os.environ.get(
    "KICAD_CLI",
    shutil.which("kicad-cli") or r"D:\KiCad\10.0\bin\kicad-cli.exe",
))

GERBER_LAYERS = (
    "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,"
    "F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
)
PRODUCTION_EXTENSIONS = {
    ".gbl", ".gbs", ".gbp", ".gbo", ".gm1", ".gtl", ".gts",
    ".gtp", ".gto", ".g1", ".g2", ".gbrjob", ".drl", ".pdf",
}
UPLOAD_EXTENSIONS = PRODUCTION_EXTENSIONS - {".pdf"}
MIN_VIA_DIAMETER_MM = 0.62
MIN_VIA_ANNULAR_RING_MM = 0.16
MIN_VIA_TO_VIA_CLEARANCE_MM = 0.15
MIN_SAME_NET_VIA_TO_SMD_CLEARANCE_MM = 0.15
MIN_OTHER_NET_VIA_TO_SMD_CLEARANCE_MM = 0.20
MIN_THT_TO_SMD_CLEARANCE_MM = 3.50
MIN_SOCKET_TO_UNDER_MODULE_SMD_CLEARANCE_MM = 0.75
MIN_SOLDER_MASK_EXPANSION_MM = 0.05
TSSOP_SOLDER_MASK_EXPANSION_MM = 0.02
MIN_TSSOP_SOLDER_MASK_WEB_MM = 0.15
MIN_SILK_WIDTH_MM = 0.18
MIN_RAIL_LABEL_HEIGHT_MM = 1.00
MIN_RAIL_LABEL_WIDTH_MM = 0.18288

# Locked mechanical/electrical contract.  This is the SuperMini viewed from the
# component side, pins pointing down into P1/P2, with USB-C on the PCB's left.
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

# Keep each transmit-enable jumper label aligned with its physical header.  A
# previous layout placed MS between JP2 and JP3, making the selected bus
# ambiguous.  The production generator treats these positions as part of the
# board's user-interface contract.
JUMPER_SILKSCREEN_LABELS = (
    ("HS", "JP1", 77.00, 41.50, 90.0),
    ("MS", "JP2", 77.00, 47.50, 90.0),
    ("SW", "JP3", 77.00, 53.50, 90.0),
)


def run(*args: str, capture: bool = False) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [str(arg) for arg in args], cwd=ROOT, text=True,
        capture_output=capture,
    )
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(map(str, args))}\n"
            f"{result.stdout or ''}{result.stderr or ''}"
        )
    return result


def validate_silkscreen() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    j1 = board.FindFootprintByReference("J1")
    if j1 is None:
        raise RuntimeError("Locked ESP32-C3 orientation requires J1")
    if j1.IsFlipped():
        raise RuntimeError("Locked J1 orientation requires the ESP32-C3 on TOP")
    for number, x, y, net in J1_ORIENTATION_PADS:
        pad = j1.FindPadByNumber(number)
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
    printable_fields = []
    silk_layers = {pcbnew.F_SilkS, pcbnew.B_SilkS}
    for footprint in board.GetFootprints():
        for kind, field in (("reference", footprint.Reference()), ("value", footprint.Value())):
            if field.IsVisible() and field.GetLayer() in silk_layers:
                printable_fields.append(f"{footprint.GetReference()} {kind}")
    if printable_fields:
        raise RuntimeError(
            "Printable footprint fields found on silkscreen: " + ", ".join(printable_fields)
        )
    silk_text = {
        item.GetText(): item for item in board.GetDrawings()
        if isinstance(item, pcbnew.PCB_TEXT) and item.GetLayer() == pcbnew.F_SilkS
    }
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for text, reference, x, y, angle in JUMPER_SILKSCREEN_LABELS:
        label = silk_text.get(text)
        jumper = footprints.get(reference)
        if label is None or jumper is None:
            raise RuntimeError(
                f"Missing mandatory jumper marking: {text}/{reference}"
            )
        label_pos = label.GetPosition()
        jumper_pos = jumper.GetPosition()
        actual = (
            pcbnew.ToMM(label_pos.x),
            pcbnew.ToMM(label_pos.y),
            label.GetTextAngle().AsDegrees() % 360,
        )
        if (abs(actual[0] - x) > 0.001
                or abs(actual[1] - y) > 0.001
                or abs(actual[2] - angle) > 0.001
                or abs(pcbnew.ToMM(jumper_pos.y) - y) > 0.001):
            raise RuntimeError(
                f"Jumper label {text}/{reference} must stay aligned at "
                f"({x:.2f}, {y:.2f}, {angle:.0f} deg); found "
                f"({actual[0]:.2f}, {actual[1]:.2f}, {actual[2]:.0f} deg)"
            )
    rail_labels = []
    for required in ("5V", "GND", "3V3"):
        if required not in silk_text:
            raise RuntimeError(f"Missing mandatory J1 rail label: {required}")
        label = silk_text[required]
        height = pcbnew.ToMM(label.GetTextHeight())
        width = pcbnew.ToMM(label.GetTextThickness())
        if (height + 1e-6 < MIN_RAIL_LABEL_HEIGHT_MM
                or width + 1e-6 < MIN_RAIL_LABEL_WIDTH_MM):
            raise RuntimeError(
                f"J1 rail label {required} is below the readability rule: "
                f"height={height:.2f} mm, stroke={width:.2f} mm"
            )
        rail_labels.append(label)
    rail_positions = [
        (pcbnew.ToMM(label.GetPosition().x), pcbnew.ToMM(label.GetPosition().y))
        for label in rail_labels
    ]
    if (not rail_positions[0][0] < rail_positions[1][0] < rail_positions[2][0]
            or max(y for _x, y in rail_positions)
               - min(y for _x, y in rail_positions) > 0.25
            or math.hypot(rail_positions[0][0] - J1_ORIENTATION_PADS[0][1],
                          rail_positions[0][1] - J1_ORIENTATION_PADS[0][2]) > 3.0):
        raise RuntimeError(
            "J1 rail labels must remain aligned in 5V, GND, 3V3 order "
            f"beside pad 1; found {rail_positions}"
        )


def validate_dfm_geometry() -> None:
    """Reject regressions of the geometry corrected from the JLCDFM report."""
    board = pcbnew.LoadBoard(str(BOARD))
    bad_vias = []
    for item in board.GetTracks():
        if not isinstance(item, pcbnew.PCB_VIA):
            continue
        diameter = pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu))
        drill = pcbnew.ToMM(item.GetDrillValue())
        ring = (diameter - drill) / 2
        if diameter + 1e-6 < MIN_VIA_DIAMETER_MM or ring + 1e-6 < MIN_VIA_ANNULAR_RING_MM:
            pos = item.GetPosition()
            bad_vias.append(
                f"({pcbnew.ToMM(pos.x):.3f},{pcbnew.ToMM(pos.y):.3f}) "
                f"diameter={diameter:.3f} drill={drill:.3f} ring={ring:.3f}"
            )
    if bad_vias:
        raise RuntimeError("DFM-incompatible vias: " + "; ".join(bad_vias))

    smd_pads = [
        pad for pad in board.GetPads()
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
        and pad.IsOnLayer(pcbnew.F_Cu)
    ]
    vias_in_smd_pads = []
    for via in (item for item in board.GetTracks()
                if isinstance(item, pcbnew.PCB_VIA)):
        for pad in smd_pads:
            if pad.GetBoundingBox().Intersects(via.GetBoundingBox()):
                pos = via.GetPosition()
                vias_in_smd_pads.append(
                    f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
                    f"@({pcbnew.ToMM(pos.x):.3f},{pcbnew.ToMM(pos.y):.3f})"
                )
    if vias_in_smd_pads:
        raise RuntimeError(
            "Open vias intersect SMD pads: " + ", ".join(vias_in_smd_pads)
        )

    # Scan every F.Cu via/pad pair. KiCad permits close same-net copper, but a
    # tented via still needs enough separation from the exposed mask opening
    # to avoid solder wicking. Different-net pairs retain the wider margin.
    # All SMD pads in this design are rounded rectangles; use their real
    # rounded outline instead of the overly pessimistic bounding rectangle.
    def via_to_pad_clearance(via: pcbnew.PCB_VIA,
                             pad: pcbnew.PAD) -> float:
        if pad.GetShape() != pcbnew.PAD_SHAPE_ROUNDRECT:
            raise RuntimeError(
                "Global via-to-SMD scan needs support for pad shape "
                f"{pad.GetShape()} at "
                f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
            )
        via_pos = via.GetPosition()
        pad_pos = pad.GetPosition()
        dx = pcbnew.ToMM(via_pos.x - pad_pos.x)
        dy = pcbnew.ToMM(via_pos.y - pad_pos.y)
        angle = math.radians(pad.GetOrientation().AsDegrees())
        local_x = abs(dx * math.cos(angle) + dy * math.sin(angle))
        local_y = abs(-dx * math.sin(angle) + dy * math.cos(angle))
        size = pad.GetSize()
        half_x = pcbnew.ToMM(size.x) / 2
        half_y = pcbnew.ToMM(size.y) / 2
        radius = min(half_x, half_y) * pad.GetRoundRectRadiusRatio()
        qx = local_x - (half_x - radius)
        qy = local_y - (half_y - radius)
        center_to_pad = (
            math.hypot(max(qx, 0), max(qy, 0))
            + min(max(qx, qy), 0)
            - radius
        )
        via_radius = pcbnew.ToMM(via.GetWidth(pcbnew.F_Cu)) / 2
        return max(0.0, center_to_pad - via_radius)

    bad_global_clearances = []
    for via in (item for item in board.GetTracks()
                if isinstance(item, pcbnew.PCB_VIA)):
        via_pos = via.GetPosition()
        for pad in smd_pads:
            clearance = via_to_pad_clearance(via, pad)
            same_net = via.GetNetCode() == pad.GetNetCode()
            minimum = (MIN_SAME_NET_VIA_TO_SMD_CLEARANCE_MM if same_net
                       else MIN_OTHER_NET_VIA_TO_SMD_CLEARANCE_MM)
            if clearance + 1e-6 < minimum:
                bad_global_clearances.append(
                    f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
                    f"/{pad.GetNetname() or 'NC'} vs via/{via.GetNetname() or 'NC'}"
                    f"@({pcbnew.ToMM(via_pos.x):.3f},"
                    f"{pcbnew.ToMM(via_pos.y):.3f}) "
                    f"clearance={clearance:.3f} mm, required={minimum:.3f} mm"
                )
    if bad_global_clearances:
        raise RuntimeError(
            "Global via-to-SMD clearance regression: "
            + "; ".join(bad_global_clearances)
        )

    # Coincident duplicate tracks are invisible to DRC but indicate that a
    # generator is not idempotent. Reject them before creating deliverables.
    seen_tracks: set[tuple[object, ...]] = set()
    duplicate_tracks: list[str] = []
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        start = (item.GetStart().x, item.GetStart().y)
        end = (item.GetEnd().x, item.GetEnd().y)
        key = (item.GetNetname(), item.GetLayer(), item.GetWidth(),
               tuple(sorted((start, end))))
        if key in seen_tracks:
            duplicate_tracks.append(
                f"{item.GetNetname()} {item.GetLayerName()} "
                f"({pcbnew.ToMM(start[0]):.3f},{pcbnew.ToMM(start[1]):.3f})-"
                f"({pcbnew.ToMM(end[0]):.3f},{pcbnew.ToMM(end[1]):.3f})"
            )
        seen_tracks.add(key)
    if duplicate_tracks:
        raise RuntimeError(f"Coincident duplicate tracks: {duplicate_tracks}")

    # Also reject collinear partial overlaps. KiCad accepts these electrically,
    # but they create hidden doubled copper and were present in hand-routed
    # HS_INT/SW_CAN_PRE paths before the final cleanup.
    routed = [item for item in board.GetTracks()
              if not isinstance(item, pcbnew.PCB_VIA)]
    partial_overlaps: list[str] = []
    for index, track_a in enumerate(routed):
        a1, a2 = track_a.GetStart(), track_a.GetEnd()
        adx, ady = a2.x - a1.x, a2.y - a1.y
        for track_b in routed[index + 1:]:
            if (track_a.GetNetCode() != track_b.GetNetCode()
                    or track_a.GetLayer() != track_b.GetLayer()):
                continue
            b1, b2 = track_b.GetStart(), track_b.GetEnd()
            if ((adx * (b1.y - a1.y) - ady * (b1.x - a1.x)) != 0
                    or (adx * (b2.y - a1.y) - ady * (b2.x - a1.x)) != 0):
                continue
            axis_a = sorted((a1.x, a2.x)) if abs(adx) >= abs(ady) else sorted((a1.y, a2.y))
            axis_b = sorted((b1.x, b2.x)) if abs(adx) >= abs(ady) else sorted((b1.y, b2.y))
            overlap = min(axis_a[1], axis_b[1]) - max(axis_a[0], axis_b[0])
            if overlap > 0:
                partial_overlaps.append(
                    f"{track_a.GetNetname()} {track_a.GetLayerName()} "
                    f"overlap={pcbnew.ToMM(overlap):.3f}mm"
                )
    if partial_overlaps:
        raise RuntimeError(f"Partially overlapping tracks: {partial_overlaps}")

    vias = [item for item in board.GetTracks() if isinstance(item, pcbnew.PCB_VIA)]
    close_vias = []
    for index, via_a in enumerate(vias):
        for via_b in vias[index + 1:]:
            pa, pb = via_a.GetPosition(), via_b.GetPosition()
            centre_distance = math.hypot(
                pcbnew.ToMM(pa.x - pb.x), pcbnew.ToMM(pa.y - pb.y)
            )
            clearance = centre_distance - (
                pcbnew.ToMM(via_a.GetWidth(pcbnew.F_Cu))
                + pcbnew.ToMM(via_b.GetWidth(pcbnew.F_Cu))
            ) / 2
            if clearance + 1e-6 < MIN_VIA_TO_VIA_CLEARANCE_MM:
                close_vias.append(
                    f"({pcbnew.ToMM(pa.x):.3f},{pcbnew.ToMM(pa.y):.3f})/"
                    f"({pcbnew.ToMM(pb.x):.3f},{pcbnew.ToMM(pb.y):.3f}) "
                    f"clearance={clearance:.3f}"
                )
    if close_vias:
        raise RuntimeError("DFM via-to-via spacing regression: " + "; ".join(close_vias))

    def bbox_gap_mm(a: pcbnew.BOX2I, b: pcbnew.BOX2I) -> float:
        dx = max(b.GetLeft() - a.GetRight(), a.GetLeft() - b.GetRight(), 0)
        dy = max(b.GetTop() - a.GetBottom(), a.GetTop() - b.GetBottom(), 0)
        return math.hypot(pcbnew.ToMM(dx), pcbnew.ToMM(dy))

    pads = list(board.GetPads())
    tht_smd = []
    for tht in pads:
        if tht.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
            continue
        for smd in pads:
            if smd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not smd.IsOnLayer(pcbnew.F_Cu):
                continue
            clearance = bbox_gap_mm(tht.GetBoundingBox(), smd.GetBoundingBox())
            a, b = tht.GetParentFootprint(), smd.GetParentFootprint()
            intentional_under_module = (
                a.GetReference() == "J1"
                and b.GetReference() in {
                    "U6", "L2", "D4", "C17", "C18", "C19", "R11", "R12",
                    # Explicitly approved 2026-10-20: R14 is below the
                    # socketed module's 8.5 mm stand-off and independently
                    # checked against the H1 D8 mm screw-head keepout.
                    "R14",
                }
            )
            required = (MIN_SOCKET_TO_UNDER_MODULE_SMD_CLEARANCE_MM
                        if intentional_under_module
                        else MIN_THT_TO_SMD_CLEARANCE_MM)
            if clearance + 1e-6 < required:
                tht_smd.append(
                    f"{a.GetReference()}.{tht.GetNumber()}/"
                    f"{b.GetReference()}.{smd.GetNumber()} clearance={clearance:.3f} "
                    f"required={required:.3f}"
                )
    if tht_smd:
        raise RuntimeError("DFM THT-to-SMD spacing regression: " + "; ".join(tht_smd))

    mask_expansion = pcbnew.ToMM(board.GetDesignSettings().m_SolderMaskExpansion)
    if mask_expansion + 1e-6 < MIN_SOLDER_MASK_EXPANSION_MM:
        raise RuntimeError(
            f"Solder-mask expansion {mask_expansion:.3f} mm is below "
            f"{MIN_SOLDER_MASK_EXPANSION_MM:.3f} mm"
        )

    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}

    # Mechanical/RF contracts established after the 2026-10-20 layout review.
    # The rectangle is the no-copper antenna corridor of the socketed
    # ESP32-C3 SuperMini; no boost-converter body may enter it.
    antenna_left, antenna_top = 63.15, 40.55
    antenna_right, antenna_bottom = 69.05, 54.35
    boost_refs = {"U6", "L2", "D4", "C17", "C18", "C19", "R11", "R12"}
    antenna_intrusions = []
    for ref in boost_refs:
        bbox = footprints[ref].GetBoundingBox(False, False)
        left = pcbnew.ToMM(bbox.GetLeft())
        right = pcbnew.ToMM(bbox.GetRight())
        top = pcbnew.ToMM(bbox.GetTop())
        bottom = pcbnew.ToMM(bbox.GetBottom())
        if (left < antenna_right and right > antenna_left
                and top < antenna_bottom and bottom > antenna_top):
            antenna_intrusions.append(ref)
    if antenna_intrusions:
        raise RuntimeError(
            "Boost parts inside ESP32-C3 antenna keepout: "
            + ", ".join(sorted(antenna_intrusions))
        )

    r14_bbox = footprints["R14"].GetBoundingBox(False, False)
    closest_x = min(max(67.28, pcbnew.ToMM(r14_bbox.GetLeft())),
                    pcbnew.ToMM(r14_bbox.GetRight()))
    closest_y = min(max(65.135, pcbnew.ToMM(r14_bbox.GetTop())),
                    pcbnew.ToMM(r14_bbox.GetBottom()))
    if math.hypot(closest_x - 67.28, closest_y - 65.135) < 4.0:
        raise RuntimeError("R14 intrudes into the H1 M3 screw-head keepout (D8 mm)")

    for ref in ("U1", "U2"):
        fp = footprints[ref]
        pads = list(fp.Pads())
        for pad in pads:
            local = pad.GetLocalSolderMaskMargin()
            if local is None or abs(
                    pcbnew.ToMM(local) - TSSOP_SOLDER_MASK_EXPANSION_MM) > 1e-6:
                raise RuntimeError(
                    f"{ref}.{pad.GetNumber()} must use a local +"
                    f"{TSSOP_SOLDER_MASK_EXPANSION_MM:.2f} mm mask expansion"
                )
        minimum_web = float("inf")
        for index, pad_a in enumerate(pads):
            for pad_b in pads[index + 1:]:
                copper_gap = bbox_gap_mm(pad_a.GetBoundingBox(), pad_b.GetBoundingBox())
                if copper_gap > 0.30:
                    continue
                web = copper_gap - 2 * TSSOP_SOLDER_MASK_EXPANSION_MM
                minimum_web = min(minimum_web, web)
        if minimum_web + 1e-6 < MIN_TSSOP_SOLDER_MASK_WEB_MM:
            raise RuntimeError(
                f"{ref} solder-mask web {minimum_web:.3f} mm is below "
                f"{MIN_TSSOP_SOLDER_MASK_WEB_MM:.3f} mm"
            )

    bad_silk = []
    for item in board.GetDrawings():
        if item.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            continue
        if isinstance(item, pcbnew.PCB_TEXT):
            width = pcbnew.ToMM(item.GetTextThickness())
        elif hasattr(item, "GetWidth"):
            width = pcbnew.ToMM(item.GetWidth())
        else:
            continue
        if width + 1e-6 < MIN_SILK_WIDTH_MM:
            bad_silk.append(f"{item.GetClass()} width={width:.3f}")
    if bad_silk:
        raise RuntimeError("DFM-incompatible silkscreen: " + "; ".join(bad_silk))

    def pin_map(ref: str) -> dict[str, str]:
        return {
            pad.GetNumber(): pad.GetNetname()
            for pad in footprints[ref].Pads()
            if pad.GetNumber()
        }

    # Lock both complete Classical-CAN channels, not just their part names.
    # The TSSOP-20 maps are the package-specific pinout from the MCP2515 data
    # sheet; the SOIC-8 maps select normal mode on both TCAN3404-Q1 devices.
    mcp_common = {
        "3": "", "4": "", "5": "", "6": "", "7": "",
        "10": "GND", "11": "", "12": "", "14": "SCK",
        "15": "", "16": "MOSI", "17": "MISO", "20": "3V3",
    }
    expected_mcp = {
        "U1": mcp_common | {
            "1": "HS_TX_ENABLE", "2": "HS_RX", "8": "OSC2_HS",
            "9": "OSC1_HS", "13": "HS_INT", "18": "HS_CS",
            "19": "HS_RESET",
        },
        "U2": mcp_common | {
            "1": "MS_TX_ENABLE", "2": "MS_RX", "8": "OSC2_MS",
            "9": "OSC1_MS", "13": "MS_INT", "18": "MS_CS",
            "19": "MS_RESET",
        },
    }
    expected_tcan = {
        "U3": {"1": "HS_TXD", "2": "GND", "3": "3V3", "4": "HS_RX",
               "5": "GND", "6": "HS_CANL", "7": "HS_CANH", "8": "GND"},
        "U4": {"1": "MS_TXD", "2": "GND", "3": "3V3", "4": "MS_RX",
               "5": "GND", "6": "MS_CANL", "7": "MS_CANH", "8": "GND"},
    }
    for ref, expected in expected_mcp.items():
        if footprints[ref].GetValue() != "MCP2515-E/ST" or pin_map(ref) != expected:
            raise RuntimeError(f"{ref} MCP2515-E/ST pinout changed: {pin_map(ref)}")
    for ref, expected in expected_tcan.items():
        if footprints[ref].GetValue() != "TCAN3404DRQ1" or pin_map(ref) != expected:
            raise RuntimeError(f"{ref} TCAN3404DRQ1 pinout/mode changed: {pin_map(ref)}")

    expected_tvs = {
        "D1": {"1": "HS_CANH", "2": "HS_CANL", "3": "GND"},
        "D2": {"1": "MS_CANH", "2": "MS_CANL", "3": "GND"},
        "D3": {"1": "GND", "2": "SW_CAN", "3": ""},
    }
    for ref, expected in expected_tvs.items():
        approved = "SZNUP1105LT1G" if ref == "D3" else "PESD2CANFD24L-TR"
        if footprints[ref].GetValue() != approved or pin_map(ref) != expected:
            raise RuntimeError(f"{ref} protection topology changed: {pin_map(ref)}")

    # Lock the exact SOIC-8 variant and its physical pin-to-net contract.  This
    # prevents a similarly named 14-pin NCV7356 or another onsemi transceiver
    # from being substituted silently in a future board revision.
    u5 = footprints["U5"]
    expected_u5_pins = {
        "1": "SW_TXD",
        "2": "3V3",       # MODE0 = H
        "3": "3V3",       # MODE1 = H -> normal mode
        "4": "SW_RX",
        "5": "SW_VBAT",   # regulated 6.5 V VBAT
        "6": "NCV_LOAD",
        "7": "SW_CAN_PRE",
        "8": "GND",
    }
    actual_u5_pins = pin_map("U5")
    if (u5.GetValue() != "NCV7356D1R2G"
            or u5.GetPadCount() != 8
            or u5.IsFlipped()
            or actual_u5_pins != expected_u5_pins):
        raise RuntimeError(
            "U5 must be the top-side NCV7356D1R2G SOIC-8 with the locked "
            f"pinout; found value={u5.GetValue()!r}, pins={actual_u5_pins}"
        )

    # The NCV7356 application circuit requires 6.49 kohm from LOAD to CANH.
    # The routed board implements it as R8 + R9 so the intermediate node can
    # follow the established layout; lock both values and the series nets.
    r8 = footprints["R8"]
    r9 = footprints["R9"]
    if (r8.GetValue() != "FRQ0603F5491TS"
            or {pad.GetNetname() for pad in r8.Pads()}
               != {"NCV_LOAD", "NCV_LOAD2"}
            or r9.GetValue() != "CRCW06031K00FKEA"
            or {pad.GetNetname() for pad in r9.Pads()}
               != {"NCV_LOAD2", "SW_CAN_PRE"}):
        raise RuntimeError(
            "NCV7356 LOAD network must be R8=5.49k plus R9=1k in series "
            "between LOAD and CANH"
        )

    # Values and endpoints that implement oscillator loading, fail-safe input
    # bias, reset, decoupling and the NCV7356 reference EMC network.
    critical_two_terminal = {
        "C1": ("CL10C270JB8NNNC", {"OSC1_HS", "GND"}),
        "C2": ("CL10C270JB8NNNC", {"OSC2_HS", "GND"}),
        "C3": ("CL10C270JB8NNNC", {"OSC1_MS", "GND"}),
        "C4": ("CL10C270JB8NNNC", {"OSC2_MS", "GND"}),
        "C5": ("AM03B104K500NT", {"3V3", "GND"}),
        "C6": ("AM03B104K500NT", {"3V3", "GND"}),
        "C7": ("AM03B104K500NT", {"3V3", "GND"}),
        "C8": ("AM03B104K500NT", {"3V3", "GND"}),
        "C9": ("AM03B104K500NT", {"SW_VBAT", "GND"}),
        "C10": ("CGA3E1X7R1E105KT0Y0E", {"SW_VBAT", "GND"}),
        "C11": ("LMK212BB7106KGHT", {"3V3", "GND"}),
        "C12": ("AM03B104K500NT", {"3V3", "GND"}),
        "C13": ("AM03B104K500NT", {"HS_RESET", "GND"}),
        "C14": ("AM03B104K500NT", {"MS_RESET", "GND"}),
        "C15": ("GCM1885C2A101JA16D", {"SW_CAN", "SW_VBAT"}),
        "C16": ("GCM1885C2A101JA16D", {"SW_CAN", "GND"}),
        "R1": ("CRCW060310K0FKEA", {"HS_CS", "3V3"}),
        "R2": ("CRCW060310K0FKEA", {"MS_CS", "3V3"}),
        "R3": ("CRCW060310K0FKEA", {"HS_RESET", "3V3"}),
        "R4": ("CRCW060310K0FKEA", {"MS_RESET", "3V3"}),
        "R5": ("CRCW060310K0FKEA", {"HS_TXD", "3V3"}),
        "R6": ("CRCW060310K0FKEA", {"MS_TXD", "3V3"}),
        "R7": ("RK73H1JTTD2701F", {"SW_RX", "3V3"}),
        "R10": ("CRCW06031K00FKEA", {"SW_CAN", "SW_CAN_PRE"}),
        "L1": ("B82432C1473J000", {"SW_CAN", "SW_CAN_PRE"}),
        "Y1": ("ECS-80-18-30Q-VY-TR", {"OSC1_HS", "OSC2_HS"}),
        "Y2": ("ECS-80-18-30Q-VY-TR", {"OSC1_MS", "OSC2_MS"}),
    }
    for ref, (value, nets) in critical_two_terminal.items():
        actual_nets = {pad.GetNetname() for pad in footprints[ref].Pads()}
        if footprints[ref].GetValue() != value or actual_nets != nets:
            raise RuntimeError(
                f"{ref} critical value/topology changed: "
                f"value={footprints[ref].GetValue()!r}, nets={actual_nets}"
            )

    expected_boost = {
        "U6": ("TPS61040QDBVRQ1", {"1": "SW_NODE", "2": "GND",
                "3": "BOOST_FB", "4": "5V", "5": "5V"}),
        "L2": ("LQH3NPN100MMEL", {"1": "5V", "2": "SW_NODE"}),
        # Nexperia PMEG4010BEA,115: pin 1 is cathode, pin 2 is anode.
        "D4": ("PMEG4010BEA,115", {"1": "SW_VBAT", "2": "SW_NODE"}),
        "C17": ("GCM21BR71A106KE22L", {"1": "5V", "2": "GND"}),
        "C18": ("GCM21BR71A106KE22L", {"1": "SW_VBAT", "2": "GND"}),
        "C19": ("MT18N100J101CT", {"1": "BOOST_FB", "2": "SW_VBAT"}),
        "R11": ("CRCW0603866KFKEA", {"1": "BOOST_FB", "2": "SW_VBAT"}),
        "R12": ("CRCW0603200KFKEA", {"1": "BOOST_FB", "2": "GND"}),
    }
    for ref, (value, pins) in expected_boost.items():
        if (footprints[ref].GetValue() != value or pin_map(ref) != pins
                or footprints[ref].IsFlipped()):
            raise RuntimeError(f"{ref} boost supply contract changed: {pin_map(ref)}")

    # Pin-number geometry matters for asymmetric packages.  Netlist checks do
    # not detect a mirrored SOT-23-5 because the pad numbers still look valid.
    # U6 is the standard top-view package rotated 90 degrees clockwise.
    u6 = footprints["U6"]
    u6_pos = u6.GetPosition()
    expected_u6_offsets = {
        "1": (0.95, -1.10), "2": (0.00, -1.10), "3": (-0.95, -1.10),
        "4": (-0.95, 1.10), "5": (0.95, 1.10),
    }
    for number, (expected_x, expected_y) in expected_u6_offsets.items():
        pad_pos = u6.FindPadByNumber(number).GetPosition()
        actual = (pcbnew.ToMM(pad_pos.x - u6_pos.x),
                  pcbnew.ToMM(pad_pos.y - u6_pos.y))
        if (abs(actual[0] - expected_x) > 0.01
                or abs(actual[1] - expected_y) > 0.01):
            raise RuntimeError(
                f"U6 mirrored/rotated pad geometry: pad {number} offset={actual}, "
                f"expected={(expected_x, expected_y)}"
            )

    bottom_refs = sorted(ref for ref, fp in footprints.items() if fp.IsFlipped())
    if bottom_refs:
        raise RuntimeError(
            f"All components must be on TOP; BOTTOM footprints: {bottom_refs}"
        )

    # JL124D-35002G01 has 0.8 x 0.5 mm leads and a 7.0 x 7.5 mm body.
    # Use a 1.2/2.0 mm drill/pad pair and a courtyard that covers
    # the real body depth rather than the former 4.5 mm placeholder drawing.
    for ref in ("J3", "J4", "J5"):
        terminal = footprints[ref]
        pads = list(terminal.Pads())
        bounds = terminal.GetBoundingBox(False, False)
        if (terminal.GetValue() != "JL124D-35002G01"
                or len(pads) != 2
                or any(abs(pcbnew.ToMM(pad.GetDrillSize().x) - 1.2) > 1e-6
                       or abs(pcbnew.ToMM(pad.GetSize().x) - 2.0) > 1e-6
                       for pad in pads)
                or pcbnew.ToMM(bounds.GetWidth()) < 7.70
                or pcbnew.ToMM(bounds.GetHeight()) < 7.90):
            raise RuntimeError(
                f"{ref} must retain the verified JL124D-35002G01 footprint"
            )


def write_zip(destination: Path, files: list[Path]) -> None:
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.name)
    with zipfile.ZipFile(destination) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"Corrupt member {bad} in {destination.name}")


def write_project_zip(destination: Path) -> None:
    root_files = [
        "GMLAN_USB.kicad_pcb", "GMLAN_USB.kicad_sch", "GMLAN_USB.kicad_pro",
        "GMLAN_USB.kicad_sym", "sym-lib-table",
        "LICENSE", "LICENSES.md", "LICENSES/GPL-3.0-or-later.txt",
        "LICENSES/CC-BY-SA-4.0.txt",
        "README.md", "README.es.md",
        "HARDWARE_VERIFICATION_ES.md",
        "ESP32C3_ORIENTATION.md",
        "ORDERING_COSTS.es.md", "ORDERING_COSTS.md",
        "firmware/esp32c3_can_ble/esp32c3_can_ble.ino",
        "firmware/esp32c3_can_ble/CanStateCache.h",
        "firmware/esp32c3_can_ble/README.md", "firmware/esp32c3_can_ble/README.es.md",
        "DIY/README.es.md", "DIY/README.md", "DIY/generate_diagrams.py",
        "DIY/images/prototype.jpg", "DIY/images/prototype_open.jpg",
        "DIY/images/vcc_sel.jpg", "DIY/images/esp32_pins.jpg",
        "DIY/images/1_mcp2515_es.svg", "DIY/images/1_mcp2515_en.svg",
        "DIY/images/2_sn65hvd230_es.svg", "DIY/images/2_sn65hvd230_en.svg",
        "DIY/images/3_mikroe_4225_es.svg", "DIY/images/3_mikroe_4225_en.svg",
        "DIY/images/4_wiring_es.svg", "DIY/images/4_wiring_en.svg",
        "GMLAN_USB_DRC.txt", "GMLAN_USB_ERC.txt",
        "GMLAN_USB_Top.png", "GMLAN_USB_Bottom.png",
        "generate_manufacturing.py", "generate_pcba_files.py",
        "compare_schematic_pcb.py", "update_symbol_pin_types.py",
    ]
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in root_files:
            path = ROOT / name
            if path.exists():
                archive.write(path, path.relative_to(ROOT).as_posix())
        for directory in (ASSEMBLY, MANUFACTURING):
            for path in sorted(directory.iterdir()):
                if path.is_file():
                    if path.name == "GMLAN_USB_GERBERS_DFM5.zip":
                        continue
                    archive.write(path, path.relative_to(ROOT).as_posix())
        enclosure = ROOT / "Enclosure"
        for name in (
            "README.md", "README.es.md",
            "GMLAN_USB_base_M3.stl", "GMLAN_USB_lid_M3_insert.stl",
            "GMLAN_USB_M3_insert_drawing.png",
            "GMLAN_USB_enclosure_preview.png",
            "GMLAN_USB_enclosure.blend", "gmlan_usb_enclosure.py",
            "generate_insert_drawing.ps1",
        ):
            path = enclosure / name
            if path.exists():
                archive.write(path, path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(destination) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"Corrupt member {bad} in {destination.name}")


def count_designators(path: Path) -> set[str]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle)
        return {
            reference.strip()
            for row in rows
            for reference in row["Designator"].split(",")
        }


def run_report(kind: str, source: Path, destination: Path) -> None:
    """Run a KiCad report even when Windows has the canonical file open.

    Some preview/indexing programs keep the existing text report open without
    write sharing. The fresh report is always generated and checked first. If
    replacement is denied, continuing is allowed only when the old and new
    reports differ solely in their generated timestamp.
    """
    with tempfile.TemporaryDirectory(prefix=f"gmlan_usb_{kind}_") as temp_name:
        fresh = Path(temp_name) / destination.name
        run(KICAD, kind, "drc" if kind == "pcb" else "erc",
            "--output", fresh, "--exit-code-violations", source)
        fresh_text = fresh.read_text(encoding="utf-8-sig")
        try:
            shutil.copy2(fresh, destination)
            return
        except PermissionError:
            if not destination.exists():
                raise

        old_text = destination.read_text(encoding="utf-8-sig")

        def without_timestamp(text: str) -> list[str]:
            return [
                line for line in text.splitlines()
                if not line.startswith("** Created on ")
                and not line.startswith("ERC report (")
            ]

        if without_timestamp(old_text) != without_timestamp(fresh_text):
            raise RuntimeError(
                f"{destination.name} is locked and its fresh result changed"
            )
        print(f"Validated locked but current {destination.name}")


def main() -> None:
    if not KICAD.exists():
        raise RuntimeError(f"KiCad CLI not found: {KICAD}")

    # Keep the reviewed electrical pin types synchronized in both the project
    # library and the schematic's embedded cache before running ERC.
    run(sys.executable, ROOT / "update_symbol_pin_types.py")

    # Refresh assembly helper footprints and BOM/CPL without touching board text.
    run(sys.executable, ROOT / "generate_pcba_files.py")
    validate_silkscreen()
    validate_dfm_geometry()

    run_report("pcb", BOARD, ROOT / "GMLAN_USB_DRC.txt")
    run_report("sch", SCHEMATIC, ROOT / "GMLAN_USB_ERC.txt")
    # The schematic netlist is a validation intermediate, not a deliverable.
    with tempfile.TemporaryDirectory(prefix="gmlan_usb_netlist_") as temp_name:
        netlist = Path(temp_name) / "GMLAN_USB_Schematic.xml"
        run(KICAD, "sch", "export", "netlist", "--format", "kicadxml",
            "--output", netlist, SCHEMATIC)
        run(sys.executable, ROOT / "compare_schematic_pcb.py", netlist)

    MANUFACTURING.mkdir(exist_ok=True)
    ASSEMBLY.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gmlan_usb_manufacturing_") as temp_name:
        temp = Path(temp_name)
        run(KICAD, "pcb", "export", "gerbers", "--output", temp,
            "--layers", GERBER_LAYERS, "--subtract-soldermask",
            "--check-zones", BOARD)
        run(KICAD, "pcb", "export", "drill", "--output", temp,
            "--format", "excellon", "--drill-origin", "absolute",
            "--excellon-units", "mm", "--excellon-separate-th",
            "--generate-map", "--map-format", "pdf", "--generate-report",
            "--report-path", temp / "GMLAN_USB_drill_report.txt", BOARD)

        generated = [path for path in temp.iterdir() if path.is_file()]
        for old in MANUFACTURING.iterdir():
            if old.is_file() and (old.suffix.lower() in PRODUCTION_EXTENSIONS
                                  or old.name == "GMLAN_USB_drill_report.txt"):
                old.unlink()
        for source in generated:
            shutil.copy2(source, MANUFACTURING / source.name)

    gerbers = sorted(
        path for path in MANUFACTURING.iterdir()
        if path.is_file() and path.suffix.lower() in UPLOAD_EXTENSIONS
    )
    write_zip(ASSEMBLY / "GMLAN_USB_GERBERS.zip", gerbers)

    bom = ASSEMBLY / "GMLAN_USB_JLCPCB_BOM.csv"
    cpl = ASSEMBLY / "GMLAN_USB_JLCPCB_CPL.csv"
    bom_refs = count_designators(bom)
    cpl_refs = count_designators(cpl)
    if bom_refs != cpl_refs or len(bom_refs) != 58:
        raise RuntimeError(
            f"BOM/CPL mismatch: BOM={len(bom_refs)}, CPL={len(cpl_refs)}, "
            f"only_bom={sorted(bom_refs-cpl_refs)}, only_cpl={sorted(cpl_refs-bom_refs)}"
        )

    pcba_files = [
        ASSEMBLY / "GMLAN_USB_GERBERS.zip", bom, cpl,
        ASSEMBLY / "GMLAN_USB_MANUAL_ASSEMBLY.csv",
        ASSEMBLY / "GMLAN_USB_GLOBAL_SOURCING.csv",
        ASSEMBLY / "GMLAN_USB_DNP.csv",
        ASSEMBLY / "README.md",
        ASSEMBLY / "README.es.md",
    ]
    write_zip(ROOT / "GMLAN_USB_PCBA_Package.zip", pcba_files)

    manufacturing_artifacts = sorted(
        path for path in MANUFACTURING.iterdir()
        if path.is_file() and (
            path.suffix.lower() in PRODUCTION_EXTENSIONS
            or path.name == "GMLAN_USB_drill_report.txt"
        )
    )
    manufacturing_files = manufacturing_artifacts + [
        MANUFACTURING / "JLCPCB_ORDER_SPEC.txt",
        MANUFACTURING / "MANUFACTURING_README.txt",
    ]
    write_zip(ROOT / "GMLAN_USB_Manufacturing.zip", manufacturing_files)

    # Review renders are regenerated after the production checks.
    run(KICAD, "pcb", "render", "--output", ROOT / "GMLAN_USB_Top.png",
        "--width", "1600", "--height", "1200", "--side", "top",
        "--background", "opaque", "--quality", "high", BOARD)
    run(KICAD, "pcb", "render", "--output", ROOT / "GMLAN_USB_Bottom.png",
        "--width", "1600", "--height", "1200", "--side", "bottom",
        "--background", "opaque", "--quality", "high", BOARD)

    write_project_zip(ROOT / "GMLAN_USB_Project.zip")

    print("PRODUCTION_PACKAGE_OK")
    print("ESP32C3_ORIENTATION_LOCK_OK")
    print(f"ASSEMBLY_REFERENCES {len(bom_refs)}")


if __name__ == "__main__":
    main()
