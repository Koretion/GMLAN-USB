"""Synchronize reviewed electrical pin types in the symbol source and schematic."""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = (ROOT / "GMLAN_USB.kicad_sym", ROOT / "GMLAN_USB.kicad_sch")
PIN_TYPES = {
    # J1 represents the complete USB-powered module, so its three rails are
    # sources from the carrier board's point of view (including the GND return).
    "ESP32-C3-SuperMini": {"1": "power_out", "2": "power_out", "3": "power_out", **{str(n): "bidirectional" for n in range(4, 17)}},
    "MCP2515": {"1":"output","2":"input","3":"output","4":"input","5":"input","6":"no_connect","7":"input","8":"output","9":"input","10":"power_in","11":"output","12":"output","13":"open_collector","14":"input","15":"no_connect","16":"input","17":"tri_state","18":"input","19":"input","20":"power_in"},
    "TCAN3404": {"1":"input","2":"power_in","3":"power_in","4":"output","5":"input","6":"bidirectional","7":"bidirectional","8":"input"},
    "NCV7356": {"1":"input","2":"input","3":"input","4":"open_collector","5":"power_in","6":"passive","7":"bidirectional","8":"power_in"},
    "TPS61040": {"1":"power_out","2":"power_in","3":"input","4":"input","5":"power_in"},
}
PIN_RE = re.compile(r'^(\s*\(pin)\s+\w+(\s+.*\(number\s+"([^"]+)")')
SYMBOL_RE = re.compile(r'^\s*\(symbol\s+"(?:[^"]+:)?([^"_]+(?:-[^"_]+)*)"')

def update(path: Path) -> None:
    current = None
    seen = {name: set() for name in PIN_TYPES}
    changed = 0
    output = []
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        symbol = SYMBOL_RE.match(line)
        if symbol and symbol.group(1) in PIN_TYPES:
            current = symbol.group(1)
        pin = PIN_RE.match(line) if current else None
        if pin and pin.group(3) in PIN_TYPES[current]:
            number = pin.group(3)
            replacement = f"{pin.group(1)} {PIN_TYPES[current][number]}{pin.group(2)}{line[pin.end():]}"
            changed += replacement != line
            line = replacement
            seen[current].add(number)
        output.append(line)
    missing = {name: sorted(set(PIN_TYPES[name]) - pins) for name, pins in seen.items() if set(PIN_TYPES[name]) - pins}
    if missing:
        raise RuntimeError(f"Missing reviewed pins in {path.name}: {missing}")
    updated = "".join(output)
    # Avoid needless rewrites: CAD tools, sync clients and antivirus scanners
    # may hold a read handle, and an already-correct source should not make a
    # reproducible build fail merely because its timestamp cannot be touched.
    if updated != path.read_text(encoding="utf-8"):
        path.write_text(updated, encoding="utf-8", newline="")
    print(f"{path.name}: {changed} pin types updated")

if __name__ == "__main__":
    for target in FILES:
        update(target)
