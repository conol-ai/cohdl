# Vishay axial Zener order options

The [register](parts.tsv) maps 20 basic types in the CERN `Diodes` table
to separate reel orders. It makes no claim about the packing used at CERN.
Select the complete `-TR` part explicitly. The library provides no bare
alias, automatic substitution or supplier binding.

| Source family | Review IDs | SQLite rowids, in register order | Primary evidence |
|---|---|---|---|
| DO-35 | R06520–R06532 | 284, 285, 286, 287, 289, 290, 291, 292, 293, 294, 295, 296, 297 | [BZX55C electrical table and orders](../../../lib/diode/docs/vishay-bzx55.evidence.md) |
| SOD-57 | R06621–R06627 | 230, 231, 232, 233, 234, 235, 236 | [BZT03C stand-off, pulse limits and orders](../../../lib/diode/docs/vishay-bzt03.evidence.md) |

The CERN maker labels are `VISHAY GENERAL SEMICONDUCTOR` and
`VISHAY SEMICONDUCTORS`, respectively. The primary records use the
existing diode manufacturer spelling `Vishay`. For the independent order
strings, each evidence record links individual distributor listings.
The electrical and mechanical limits come from the manufacturer.

## Before using a part

- Connect the cathode (pad 1) to the positive rail and anode (pad 2)
  to ground. The compiler needs explicit `ReverseBiased` support.
  Review other applications separately. D002 checks only the grounded pin.
- BZX55C records a pulsed Zener range at 5 mA. No D001 ceiling is inferred.
  BZT03C uses the recommended supply column for D001. The 600 W figure
  applies to a 100 µs single pulse under the documented conditions.
- Recheck the [10.16 mm horizontal forms](../../../lib/diode/docs/vishay-axial.evidence.md).
  DO-35 changes from 7.62 mm centres. SOD-57 retains the source pitch.
  Confirm the bend, lift, finished holes, marking and thermal path before assembly.
  Both installed models are pending.

Run `cargo test --test library vishay_axial` for the parameter, polarity and
land checks, and `cargo test --test library every_shipped_component_library_has_consistent_part_footprints -- --exact`
to compare the register to the compiled library.

## Source and changes

CERN KiCad Libraries. Copyright 2024-2025 CERN.

SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027).

Modified 2027-01-02. The R codes are local review IDs. SQLite rowids
refer to `CERN.sqlite` with SHA-256
`02891423ed8f8dd0c4eb45d3147efdf135ce4d9cb84659c5bcaea0991576c457`.
The register adds CoHDL names, pin hashes, independent order choices and
new lands. The upstream database, vendor PDFs and CAD files are omitted.
