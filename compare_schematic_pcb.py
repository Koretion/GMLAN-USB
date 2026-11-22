"""Compare a KiCad XML schematic netlist against the routed PCB, pin by pin."""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parent
PCB = ROOT / "GMLAN_USB.kicad_pcb"


def normalized(name):
    name = (name or "").lstrip("/")
    if name.startswith("unconnected-("):
        return ""
    return name


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: compare_schematic_pcb.py schematic.xml")

    board = pcbnew.LoadBoard(str(PCB))
    # Mechanical footprints intentionally do not exist in the electrical
    # schematic.  DNP electrical parts (J1) must still be compared: DNP only
    # controls assembly, not circuit connectivity.
    electrical = [
        fp for fp in board.GetFootprints()
        if any(pad.GetNumber() for pad in fp.Pads())
    ]
    pcb_components = {fp.GetReference() for fp in electrical}
    pcb_pins = {}
    for fp in electrical:
        for pad in fp.Pads():
            pcb_pins[(fp.GetReference(), pad.GetNumber())] = normalized(pad.GetNetname())

    root = ET.parse(sys.argv[1]).getroot()
    sch_components = {comp.attrib["ref"] for comp in root.findall("./components/comp")}
    sch_pins = {}
    duplicate_pins = []
    for net in root.findall("./nets/net"):
        net_name = normalized(net.attrib.get("name"))
        for node in net.findall("node"):
            key = (node.attrib["ref"], node.attrib["pin"])
            if key in sch_pins and sch_pins[key] != net_name:
                duplicate_pins.append((key, sch_pins[key], net_name))
            sch_pins[key] = net_name

    missing_in_schematic = sorted(pcb_components - sch_components)
    extra_in_schematic = sorted(sch_components - pcb_components)
    pin_set_mismatches = []
    net_mismatches = []
    for key in sorted(set(pcb_pins) | set(sch_pins)):
        if key not in pcb_pins or key not in sch_pins:
            # A PCB pin absent from the XML is equivalent to an unconnected pin.
            pcb_net = pcb_pins.get(key, "")
            sch_net = sch_pins.get(key, "")
            if key not in pcb_pins or pcb_net or sch_net:
                pin_set_mismatches.append((key, pcb_net, sch_net))
            continue
        if pcb_pins[key] != sch_pins[key]:
            net_mismatches.append((key, pcb_pins[key], sch_pins[key]))

    pcb_nets = {name for name in pcb_pins.values() if name}
    sch_nets = {name for name in sch_pins.values() if name}
    print(f"PCB_COMPONENTS {len(pcb_components)}")
    print(f"SCH_COMPONENTS {len(sch_components)}")
    print(f"PCB_NAMED_NETS {len(pcb_nets)}")
    print(f"SCH_NAMED_NETS {len(sch_nets)}")
    print(f"PCB_PADS {len(pcb_pins)}")
    print(f"SCH_NETLIST_NODES {len(sch_pins)}")
    print(f"MISSING_COMPONENTS {len(missing_in_schematic)} {' '.join(missing_in_schematic)}")
    print(f"EXTRA_COMPONENTS {len(extra_in_schematic)} {' '.join(extra_in_schematic)}")
    print(f"DUPLICATE_PIN_ASSIGNMENTS {len(duplicate_pins)}")
    print(f"PIN_SET_MISMATCHES {len(pin_set_mismatches)}")
    for (ref, pin), pcb_net, sch_net in pin_set_mismatches:
        print(f"PINSET {ref}.{pin}: PCB={pcb_net or '<NC>'} SCH={sch_net or '<NC>'}")
    print(f"NET_MISMATCHES {len(net_mismatches)}")
    for (ref, pin), pcb_net, sch_net in net_mismatches:
        print(f"NET {ref}.{pin}: PCB={pcb_net or '<NC>'} SCH={sch_net or '<NC>'}")
    print("PCB_ONLY_NETS " + ", ".join(sorted(pcb_nets - sch_nets)))
    print("SCH_ONLY_NETS " + ", ".join(sorted(sch_nets - pcb_nets)))
    return 1 if (missing_in_schematic or extra_in_schematic or duplicate_pins
                 or pin_set_mismatches or net_mismatches) else 0


if __name__ == "__main__":
    raise SystemExit(main())
