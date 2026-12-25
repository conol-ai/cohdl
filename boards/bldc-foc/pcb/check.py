"""Check a routed copy against the CoHDL placement and run KiCad DRC."""
from pathlib import Path
import json
import subprocess
import tempfile

import pcbnew as k
from spacing import HV, LV, verify_rules

verify_rules()


def check_mechanics(board):
    corners = [(10, 10), (134, 10), (134, 92), (10, 92)]
    expected = [frozenset((a, b)) for a, b in zip(corners, corners[1:] + corners[:1])]
    edges = [item for item in board.GetDrawings() if item.GetLayer() == k.Edge_Cuts]
    actual = [frozenset((k.ToMM(item.GetStart()), k.ToMM(item.GetEnd())))
              for item in edges if item.GetShape() == k.SHAPE_T_SEGMENT]
    if len(edges) != 4 or set(actual) != set(expected):
        raise SystemExit('Expected the 124 x 82 mm Rev B outline')

    copper = set(board.GetEnabledLayers().CuStack())
    areas = set()
    for f in board.GetFootprints():
        for z in f.Zones():
            if not (z.GetIsRuleArea() and z.GetDoNotAllowTracks() and
                    z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills() and
                    copper <= set(z.GetLayerSet().CuStack())):
                raise SystemExit(f'Incomplete copper exclusion at {f.GetReference()}')
            outline = z.Outline()
            poly = outline.Outline(0)
            if outline.OutlineCount() != 1 or poly.PointCount() != 4:
                raise SystemExit('Expected rectangular keepouts')
            areas.add(frozenset(k.ToMM(poly.CPoint(i)) for i in range(4)))
    for low, high in [(53, 65), (78, 82)]:
        if frozenset((x, y) for x in (37.5, 40.5) for y in (low, high)) not in areas:
            raise SystemExit('Missing 3 mm power bay fence')
    if len(areas) != 26:
        raise SystemExit('Expected 24 mounting exclusions and two fences')
    return areas


def positions(board):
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
export = k.LoadBoard(str(here.parent / 'out' / pcb.name))
routed = k.LoadBoard(str(pcb))
if routed.GetCopperLayerCount() != 6 or check_mechanics(export) != check_mechanics(routed):
    raise SystemExit('Check layer count and keepout geometry')
print('124 x 82 mm outline and 26 keepouts match on all six copper layers')
expected = positions(export)
actual = positions(routed)
nets = {pad[1] for footprint in expected.values() for pad in footprint[-1] if pad[1]}
if nets != HV | LV or HV & LV:
    raise SystemExit(f'Review voltage classes for {(nets ^ (HV | LV)) | (HV & LV)}')
print(f'{len(HV)} HV and {len(LV)} LV nets reviewed')
diff = sorted(r for r in expected.keys() | actual.keys()
              if expected.get(r) != actual.get(r))
if diff or len(expected) != 139:
    raise SystemExit(f"expected 139 footprints, export has {len(expected)}, differences {diff}")
print(f"{len(expected)} footprint positions, sides, angles and pad maps match")
with tempfile.TemporaryDirectory() as tmp:
    report = Path(tmp) / 'drc.json'
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json',
                    '--refill-zones', '--all-track-errors', '--severity-all', '-o', report, pcb],
                   check=True)
    data = json.loads(report.read_text())
    errors = data['violations'] + data['unconnected_items']
    for entry in errors:
        print(entry['description'], [i['description'] for i in entry['items']])
    if errors:
        raise SystemExit(1)
    print(f"KiCad {data['kicad_version']} clean after refill")
