# Littelfuse 1206 ordering choices

The [register](parts.tsv) relates ten CERN identifiers to ten separate
purchasing choices in `fuse`. It defines neither substitutions nor aliases.
Keep the original orders open for every source below. There are no supplier
bindings.

| Review IDs | Rows in `Fuses` | Source notation | Explicit selection |
|---|---|---|---|
| R06802–R06805 | 20–23 | 466 ends in NR | [Four fast-acting NRHF orders](../../../lib/fuse/docs/littelfuse-466.evidence.md) |
| R06807–R06809 | 24–26 | 468 without packing | [Three time-delay NRHF orders](../../../lib/fuse/docs/littelfuse-468.evidence.md) |
| R06817 | 235, 325 | 1206L005/60 | [1206L005/60WR](../../../lib/fuse/docs/littelfuse-1206l.evidence.md) |
| R06819 | 311, 401 | 1206L020/30 | [1206L020/30YR](../../../lib/fuse/docs/littelfuse-1206l.evidence.md) |
| R06820 | 307, 397 | 1206L035/30 | [1206L035/30WR](../../../lib/fuse/docs/littelfuse-1206l.evidence.md) |

The last three types each occur twice in the source table. Count each
pair once. Preserve the decimal point in Littelfuse order codes even
when it follows a whole number. The original 466 orders with NR have
no automatic equivalence to NRHF.

The 466 and 468 use the reflow drawing. The 1206L has a different pad
pattern and a separate resettable device trait. Review maximum fault
current, time to open or trip, ambient temperature, and soldering
process before selection. These are engineering limits outside the
compiler voltage check. No installed 3D body is claimed.

Use `cargo test --test library littelfuse_chip` for the consumer checks.
The library walk checks all ten rows against the resolved devices and pins.

## Source and changes

CERN KiCad Libraries. Copyright 2024-2025 CERN.

SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027).

Modified 2027-01-02. The R codes are local review IDs. SQLite rowids
refer to `CERN.sqlite` with SHA-256
`02891423ed8f8dd0c4eb45d3147efdf135ce4d9cb84659c5bcaea0991576c457`.
The register adds CoHDL declarations, purchasing options, pin hashes and
reflow lands derived from manufacturer dimensions. The upstream database, vendor PDFs and CAD files are omitted.
