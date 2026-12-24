"""Conservative 0.60 mm copper spacing, including within each floating domain."""
import json
from pathlib import Path

HV = {'VIN', 'FUSED', 'LINK', 'DIV', 'STACK_H', 'STACK_L',
      'rails::SW12', 'rails::BST'}
# A new net needs an explicit voltage review, even if it uses Default.
LV = set('''ARM ARM_CMD BIAS BOOT CAN_RX CAN_TX CS GND GOOD IRQ IU IV IW
            MISO MON MOSI NRST SCK SWCLK SWDIO TEMP UH UL VDD VDRV VH VL
            WH WL XIN XOUT comm::CANH comm::CANL rails::FB rails::RIPPLE
            rails::RON rails::SW3'''.split())
for phase in 'uvw':
    LV.update(phase + '::' + node for node in ('GL', 'KELVIN', 'LO', 'RAW'))
    HV.add('PH_' + phase.upper())
    HV.update(phase + '::' + node for node in ('BOOST', 'HO', 'GH'))


def verify_rules():
    project = Path(__file__).with_name('bldc-foc.kicad_pro')
    ns = json.loads(project.read_text())['net_settings']
    classes = {c['name']: c['clearance'] for c in ns['classes']}
    patterns = sorted((a['pattern'], a['netclass']) for a in ns['netclass_patterns'])
    if classes.get('HV', 0) < .6 or patterns != sorted((n, 'HV') for n in HV):
        raise SystemExit('HV rules differ from the routing policy')
