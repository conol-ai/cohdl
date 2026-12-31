# Littelfuse orders in the CERN comparison

The [order register](parts.tsv) covers 40 distinct source IDs. Every
source order is unchanged. The 154 devices are replaceable-fuse assemblies.
An installed element alone is a different product. The four TVS lands
separate orientation, case technology and mounting method.

| Record | Orders | Mounting | Check before use |
|---|---:|---|---|
| [1.5KE](../../../lib/diode/docs/littelfuse-1_5ke.evidence.md) | 14 | Axial DO-201 | Forming, bores and tails |
| [SMCJ](../../../lib/diode/docs/littelfuse-smcj.evidence.md) | 12 | SMC J-bend | New copper, polarity and thermal conditions |
| [154](../../../lib/fuse/docs/littelfuse-154.evidence.md) | 14 | Assembly on two pads | Fuse characteristic, clearance and breaking capacity |

No alternate, purchasing alias, reel orientation or LCSC binding is
assigned. The maximum standoff and the pulse clamp are different
ratings. A positive-line shunt can trip D002 on its grounded anode.
This library change preserves the correct pinout and the diagnostic.
Check the voltage across a part, discharge path, fault current and
actual load separately. None of these lands has a supplier preview.

## Held source IDs

* R06128, R06130, R06131 and R06132 specify 1500 W where the
  manufacturer marks a 2000 W stacked part.
* R06188 has different current ratings and stacking annotations between
  two printings of the SMCJ sheet.
* R06778 has a second period in `0154.062.DR`. Do not strip it.
* R06788 requires confirmation of the 7 A time-lag assembly range and
  separate AC and DC limits.

## Review

The order checks run in the library walk. The separate ratings test
checks marked net potentials at VR and at VR + 1 mV for both mounting
styles and the assembly current specs. Rebuild the two drawn SMC
models with the existing model tool. The axial and holder outlines
remain pending a controlled installed envelope.

```sh
cargo test --test library every_shipped_component_library_has_consistent_part_footprints
cargo test --test library littelfuse_ratings
python3 -I tools/gen_connector_models.py --check
python3 -I tools/check_models.py
```

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified on 2026-12-28. Selected CERN catalogue fields have been
paired with CoHDL declarations. The lands were drawn locally. The
upstream files, third-party drawings and one-off tooling are excluded.
No endorsement by CERN or the manufacturers is implied.
