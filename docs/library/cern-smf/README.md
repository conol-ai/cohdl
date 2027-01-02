# Littelfuse SMF bidirectional TVS orders

The [register](parts.tsv) preserves four exact orders from the CERN
`Diodes` table. In each row, `Part Number` and `Manufacturer Part Number`
agree. CoHDL spells the source maker `LITTELFUSE` as `Littelfuse`.
Match the maker as well as the code. This selection excludes Diotec and
Hongjiacheng parts with similar names.

| Review ID | SQLite rowid | Order code | Stand-off | Body mark |
|---|---:|---|---:|---|
| R06192 | 777 | SMF17CA | 17 V | IR |
| R06194 | 779 | SMF24CA | 24 V | IZ |
| R06195 | 966 | SMF28CA | 28 V | JG |
| R06197 | 781 | SMF5.0CA | 5.0 V | HE |

## Ordering and use

Littelfuse lists two SOD-123FL packing options on page 6. The base
`SMFXXX` order takes 3,000 pieces on a 7-inch reel. Appending `-T13`
selects 10,000 pieces on a 13-inch reel. Both use 8 mm tape. Only the
base codes above are included, with no aliases, alternates or supplier
bindings. Confirm the reel with the supplier before ordering. The database
does not establish which packing CERN received.

Page 2 gives the bidirectional codes and marks. For SMF5.0CA, note 4
doubles the tabulated 400 µA leakage limit once to 800 µA at 5 V.
The 200 W rating applies to a 10/1000 µs pulse. Check derating and clamp
voltage for the application in the [electrical evidence](../../../lib/diode/docs/littelfuse-smf.evidence.md).

## Terminal mapping

All four rows specify two pins, `Sense = No`, symbol
`Diodes:Diode TVS Bi-Directional` and footprint
`ICs And Semiconductors SMD:SODFL3718X108N`. The CERN symbol and the
front copper agree on left 1 and right 2 in their native orientations.

| Pin | Symbol connection (x, y) in mm | Pin extends toward body | CERN pad centre (x, y) in mm, top view | CoHDL terminal |
|---|---|---|---|---|
| 1 | (0, 0) | Right, 0° | (−1.56, 0) | `IO1`, left pad 1 |
| 2 | (7.62, 0) | Left, 180° | (+1.56, 0) | `IO2`, right pad 2 |

Both symbol pins are 2.54 mm long. These schematic coordinates describe
where wires connect. Use the footprint for physical distances.

KiCad classifies both pins as `passive` for electrical rules checking.
CoHDL follows the existing `TVS_Bidirectional` convention. Both pins
require a connection, and the `bidirectional` role reflects protection
in either direction. Neither pin has a fixed cathode assignment. No
polarity or `ReverseBiased` marker applies. The shared pin hash covers
`IO1=1:bidirectional:required|IO2=2:bidirectional:required` without a newline.
It excludes positions and rotations.

## Board migration

Use only `diode::LITTELFUSE_SOD123FL_CA` for these orders. Compare the
lands in top view with the pair along X and the origin midway between
pads. All dimensions are in millimetres.

| Land | Pad X × Y | Pad 1 centre | Pad 2 centre | Pitch | Inner gap | Outer span |
|---|---|---|---|---:|---:|---:|
| CERN `SODFL3718X108N` | 1.20 × 1.22 | (−1.56, 0) | (+1.56, 0) | 3.12 | 1.92 | 4.32 |
| Littelfuse SMF | 1.30 × 1.40 | (−1.45, 0) | (+1.45, 0) | 2.90 | 1.60 | 4.20 |

CERN specifies 1.22 × 1.20 mm rectangular SMD pads rotated 90° each,
placing 1.20 mm along X. For the new land, the metric labels on page 5
give a 1.60 mm gap and a 1.30 mm pad length along X. Their sum gives
2.90 mm pitch. Half the pitch gives the 1.45 mm centre offset, and
adding one more pad length to the pitch gives the 4.20 mm outer span.

Each pad moves 0.11 mm inward and grows along both axes. Recheck the
net at each pad, reroute as needed and verify copper clearances, mask
and paste against the [mechanical evidence](../../../lib/diode/docs/littelfuse-smf-land.evidence.md)
before fabrication. Neither the CERN land nor a generic SOD-123FL land
has been qualified as interchangeable.

## Sources and changes

CERN KiCad Libraries. Copyright 2024-2025 CERN.

SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027).
The rowids refer to `CERN.sqlite` with SHA-256
`02891423ed8f8dd0c4eb45d3147efdf135ce4d9cb84659c5bcaea0991576c457`.

The pin and pad comparison uses these files from the same snapshot.

| Source path | File SHA-256 |
|---|---|
| `SchLib/Diodes.kicad_sym` | `50122e7e1328cf9246bd8ab8ae601bef127e0a45c9542d2ee56b0b8eeda34b9a` |
| `PcbLib/ICs And Semiconductors SMD.pretty/SODFL3718X108N.kicad_mod` | `272f0a1dc3929c99c321bb1fc994716b881a0ba6b0b5671a28b73d31968ac542` |

Both file hashes and Git blob IDs match the snapshot inventory. The
inventory flags both CAD files as differing from upstream `CHECKSUMS`.
The comparison applies only to the files identified here. Verify their
provenance independently before relying on another copy.

Modified 2027-01-02. The register adds local review IDs, CoHDL names,
pin hashes and an independently derived land assignment. It omits the
database, symbol artwork, CAD files and manufacturer PDFs.

Reviewed 2027-01-02 using readings from the [Littelfuse SMF datasheet](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af)
(JC 11/02/23) and the [earlier printing on Octopart](https://datasheet.octopart.com/SMF18A-Littelfuse-datasheet-170905047.pdf)
(GD 05/18/23). Both editions have six pages. The four orders on page 2
and the land labels on page 5 agree. The GD mechanical table ends at H.
Check dimensions I and J in JC. Reel quantities and sizes above come
from GD page 6. Only the GD mirror file is identified by 831,969 bytes
and SHA-256
`0afc718a2d9377c7b3733d5f00dfa069b7bc52a7f68345baf9ea877c0e4a3eac`.
