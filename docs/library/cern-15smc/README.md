# Littelfuse 1.5SMC unidirectional TVS

The [register](parts.tsv) lists three exact manufacturer orders from
`Diodes`. These use the existing `diode::LITTELFUSE_SMC_A` land and
its banded model. Each part has one primary entry and no supplier binding.

| Review ID | Rowid | Order | CERN voltage (V) | Standoff VR (V) | Peak power (W) |
|---|---:|---|---:|---:|---:|
| R06136 | 21 | `1.5SMC300A` | 300 | 256 | 1500 |
| R06137 | 22 | `1.5SMC440A` | 440 | 376 | 2000 |
| R06138 | 23 | `1.5SMC480A` | 480 | 408 | 2000 |

## What differs from the source

The [manufacturer table and land comparison](../../../lib/diode/docs/littelfuse-1_5smc.evidence.md)
describe the breakdown interval, clamping current and mounting conditions.
The voltage in the order name indicates nominal breakdown. CoHDL checks
the lower reverse standoff. The catalogue lists 1,500 W for all three.
The two starred rows in the sheet use stacked dies rated for 2,000 W.
All three limits apply to the specified single 10/1000 µs pulse at 25 °C.

The original pad pattern has a 4.80 mm gap against a 4.20 mm maximum.
CoHDL uses the existing 4.00 mm gap, with 2.60 × 3.50 mm copper per pad.
Recheck layout and insulation before adapting a board.

## Polarity regression

For positive-rail protection the cathode band is on pad 1 at the rail.
Connect pad 2 to `[gnd]`. The explicit `ReverseBiased` implementation
requires the corresponding compiler change. An older compiler flags a
correct shunt and can miss a reversed one. Neither check validates a
negative supply or sizes the clamp for a surge.

Run `cargo test --test library tvs_` and
`cargo test --test library every_shipped_component_library_has_consistent_part_footprints -- --exact`
to verify polarity, ratings and register identity.

## Source and changes

CERN KiCad Libraries. Copyright 2024-2025 CERN.

SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified 2027-01-02. The R codes are local review IDs. Row numbers refer
to the frozen CERN.sqlite file with SHA-256
`02891423ed8f8dd0c4eb45d3147efdf135ce4d9cb84659c5bcaea0991576c457`.
The register pairs those fields with CoHDL declarations, pin digests
and lands. The database, vendor PDFs and CAD files are omitted.
