"""Check a routed copy against the CoHDL placement and run KiCad DRC."""
from pathlib import Path
import json
import subprocess
import tempfile

import pcbnew as k


def positions(path):
    board = k.LoadBoard(str(path))
    result = {}
    for f in board.GetFootprints():
        ref = f.GetReference()
        if ref in result:
            raise SystemExit(f"duplicate {ref} in {path}")
        pads = sorted((p.GetNumber(), p.GetNetname(), p.GetPosition().x,
                       p.GetPosition().y, p.GetShape(), p.GetSize().x,
                       p.GetSize().y, p.GetDrillSize().x, p.GetDrillSize().y,
                       p.GetOrientationDegrees() % 360)
                      for p in f.Pads())
        result[ref] = (f.GetPosition().x, f.GetPosition().y, f.IsFlipped(),
                       f.GetOrientationDegrees() % 360, pads)
    return result


here = Path(__file__).resolve().parent
pcb = here / 'bldc-foc.kicad_pcb'
expected = positions(here.parent / 'out' / pcb.name)
actual = positions(pcb)
diff = sorted(r for r in expected.keys() | actual.keys()
              if expected.get(r) != actual.get(r))
if diff or len(expected) != 138:
    raise SystemExit(f"expected 138 footprints, export has {len(expected)}, differences {diff}")
print(f"{len(expected)} footprint positions, sides, angles and pad maps match")
with tempfile.TemporaryDirectory() as tmp:
    report = Path(tmp) / 'drc.json'
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json',
                    '--refill-zones', '--all-track-errors', '-o', report, pcb],
                   check=True)
    data = json.loads(report.read_text())
    errors = data['violations'] + data['unconnected_items']
    for entry in errors:
        print(entry['description'], [i['description'] for i in entry['items']])
    if errors:
        raise SystemExit(1)
    print(f"KiCad {data['kicad_version']} clean after refill")
