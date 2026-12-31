# SRR6038 and Slim-Mox orders from the CERN comparison

[Sixteen exact orders](parts.tsv) are candidates for passive 2.7.0.
They use three new lands. None has an alternate or a supplier binding.
The pin digest covers the public A/1 and B/2 passive terminals. Matching
the order code does not qualify an existing board for these lands.

| Orders | New land | Review before use |
|---|---|---|
| 3 [Bourns SRR6038](../../../lib/passive/docs/bourns_srr6038.evidence.md) | `FP_BOURNS_SRR6038` | Check the recessed copper, square outer corners, mask and 1:1 paste opening. Verify thermal rise and inductance at peak current separately. |
| 6 [Ohmite SM10203](../../../lib/passive/docs/ohmite_slim_mox.evidence.md) | `FP_OHMITE_SM10203_GAUGED` | Gauge the 10.16 mm lead form, finished bores and trimmed tails. |
| 7 [Ohmite SM10403](../../../lib/passive/docs/ohmite_slim_mox.evidence.md) | `FP_OHMITE_SM10403_GAUGED` | Apply the same acceptance procedure to the 22.86 mm form. |

The Ohmite parts need incoming inspection. Their operating ceilings apply
to the components. Check actual drop, power derating, creepage, clearance
and insulation for the application. The gauge conditions do not establish
the yield of an unscreened lot. The F order code, product heading and
distributor listing support ±1%. Verify the separate web attribute labelled
Tol with Ohmite before purchasing. Its value of 0.50 has no displayed unit.

## Evidence and limits

[Connector batch 71](../../design/rfc-035-review/connector-71.json) covers
the SRR6038 envelope. Compare the nominal plan and maximum height with
the manufacturer's drawing before signing. Both radial bodies remain
pending a qualified seated drawing, including roots and trimmed leads.

The remaining 35 source records in this review have no new declarations.

* R10878 lacks an exact FE listing. Decoding the resistance does not
  establish a saleable tolerance and packing combination.
* The three historical 91J records lack the E suffix. Keep these separate
  from modern E orders and qualify any proposed lead form.
* The 31 SIMID 0805-B records use historical short codes. TDK's
  [withdrawal notice](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2366/240906MAG2e.pdf)
  lists full orders and possible alternatives. Check the exact suffix,
  core, electrical data and land independently. No alias was added.

## Recheck

```sh
cargo test --offline --locked --test cern_bourns_srr6038 --test cern_ohmite_slim_mox --test passive_epcos
cargo test --offline --locked --test library
cargo build --offline --locked
python3 -I tools/frame_carry.py --check
python3 -I tools/gen_connector_models.py --check
python3 -I tools/check_models.py
```

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified 2026-12-31. The selected identifiers and orders are linked
to CoHDL declarations. The local lands use published dimensions and
explicit process assumptions. No upstream CAD, vendor PDF or import
program is included.
