# Vishay Dale IHLP-2525CZ-01 orders

[Five orders](parts.tsv) extend the 1.0 µH entry in
[the first register](../cern-793/parts.tsv). All use the same
`passive::FP_VISHAY_IHLP2525CZ_01` land. The A/1 and B/2 labels identify
the unpolarized ends. The new declarations have no alternate or supplier
assignment.

| Review ID | CERN row¹ | Order | Inductance | DCR typ / max at 25 °C |
|---|---:|---|---:|---:|
| R07631 | 538 | `IHLP2525CZER100M01` | 10 µH | 102 / 105 mΩ |
| R07633 | 539 | `IHLP2525CZER1R5M01` | 1.5 µH | 14 / 15 mΩ |
| R07634 | 537 | `IHLP2525CZER3R3M01` | 3.3 µH | 28 / 30 mΩ |
| R07635 | 536 | `IHLP2525CZER4R7M01` | 4.7 µH | 37 / 40 mΩ |
| R07636 | 535 | `IHLP2525CZER6R8M01` | 6.8 µH | 54 / 60 mΩ |

¹ SQLite rowid in the frozen `Inductors SMD` table. The R codes are
local review IDs. For another snapshot, match the full manufacturer order
and verify the value. Code `100` here denotes 10 µH. The database used
for this comparison has SHA-256
`02891423ed8f8dd0c4eb45d3147efdf135ce4d9cb84659c5bcaea0991576c457`.

[Vishay 34104](../../../lib/passive/docs/vishay_ihlp2525cz_01.evidence.md)
gives the electrical rows, minimum land and ER packing option. The
[existing CoHDL land](../../../lib/passive/src/vishay_ihlp2525cz_01.cohdl)
uses the manufacturer's minimum layout. The copper differs from CERN's
`INDM6965X300N`. In the local axes the two pad centres are at x = ±2.921 mm
with 2.413 × 3.429 mm pads. The CERN land uses ±2.900 mm and 2.400 ×
3.400 mm after pad rotation. Recheck copper and mask before transferring
a routed design. The 3D solid uses the nominal plan and maximum height.
Check the maximum plan dimensions for enclosure clearance.

The generated URL index labels the five links `unverified`, as it does
for the 1.0 µH entry. The review here used the recorded PDF digest and
the tables on pages 1 and 2. Page 2 illustrates a different packing option
and lists ER separately.

R07637 (`IHLP2525CZERR82M01`, row 540) remains outside the register.
The CERN resistance reads 6.7 Ω while Vishay gives 6.7 mΩ typical and
8 mΩ maximum. Reconcile the units at source before recording a match.

## Recheck

```sh
cargo test --offline --locked --test passive_power_inductors
cargo test --offline --locked --test library every_shipped_component_library_has_consistent_part_footprints
cargo build --offline --locked
python3 -I tools/gen_connector_models.py --check
python3 -I tools/check_models.py
python3 -I tools/frame_carry.py --check
```

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified 2027-01-01. The selected orders are linked to CoHDL declarations
with a local pin map and a manufacturer-based land. No third-party CAD,
vendor PDF or import program is included.
