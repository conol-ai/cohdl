"""Negative control. Ask KiCad to reject a 0.50 mm gap on each HV net."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

from spacing import HV, verify_rules

verify_rules()
here = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp) / 'bldc-foc'
    for ext in ('.kicad_pro', '.kicad_dru'):
        shutil.copyfile(here / (base.name + ext), base.with_suffix(ext))
    board = base.with_suffix('.kicad_pcb')
    original = (here / board.name).read_text().rstrip()
    segments = []
    expected = {}
    # Adjacent 0.2 mm traces on 0.7 mm centers, away from footprints.
    # Compare exact UUID pairs, ignoring intentionally disconnected test tracks.
    # Three clear strips on the rear at the south edge, between mounts.
    sites = [21, 25, 29, 45, 49, 53] + list(range(68, 121, 4))
    for x, name in zip(sites, sorted(HV), strict=True):
        pair = []
        for j, net in enumerate((name, 'GND')):
            y = 90.3 + .7 * j
            ident = str(uuid.uuid4())
            pair.append(ident)
            segments.append(f'(segment (start {x} {y}) (end {x+2} {y}) '
                            f'(width 0.2) (layer "B.Cu") (net "{net}") (uuid "{ident}"))')
        expected[frozenset(pair)] = name
    board.write_text(original[:-1] + '\n'.join(segments) + ')\n')
    report = base.with_suffix('.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--all-track-errors',
                    '--severity-all', '-o', report, board], check=True, stdout=subprocess.PIPE)
    for error in json.loads(report.read_text())['violations']:
        if error['type'] == 'clearance' and error['severity'] == 'error':
            expected.pop(frozenset(item['uuid'] for item in error['items']), None)
    if expected:
        raise SystemExit('KiCad missed 0.50 mm test gaps on ' + ', '.join(expected.values()))
    print(f'KiCad rejected all {len(HV)} injected 0.50 mm gaps')

    # Drop the custom rule only in this temporary copy. The only failures
    # allowed are the three D3 cathode-to-exposed-pad gaps.
    board.write_text(original + '\n')
    base.with_suffix('.kicad_dru').unlink()
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--all-track-errors',
                    '--severity-all', '--refill-zones', '-o', report, board],
                   check=True, stdout=subprocess.PIPE)
    result = json.loads(report.read_text())
    pairs = set()
    for entry in result['violations']:
        if entry['type'] != 'clearance' or entry['severity'] != 'error':
            raise SystemExit(entry['description'])
        pairs.add(frozenset(i['description'] for i in entry['items']))
    allowed = {frozenset([f'Pad {pin} [LINK] of D3 on F.Cu',
                          'Pad 7 [STACK_H] of D3 on F.Cu']) for pin in (4, 5, 6)}
    if pairs != allowed or len(result['violations']) != 3 or result['unconnected_items']:
        raise SystemExit(f'Unexpected result without D3 rule: {result}')
    print('Without the custom rule only D3 pads 4, 5 and 6 to pad 7 fail')
