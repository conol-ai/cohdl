# TT Welwyn W22 kilohm orders

[Five independent orders](parts.tsv) extend the W22 family in
`passive 2.9.0` from 18 to 23 parts. The original manufacturer strings
remain unresolved. TT uses uppercase `K` for kilohms and shows the
`2K0` spelling in TN003. Preserve the case of each source field when
looking up an existing assembly. No alias, substitution, stocking claim,
alternate or supplier binding follows from this comparison.

| Review ID | Resistors THD rowid | Source MPN | TT order | Nominal Ω | CoHDL limit (mV) |
|---|---:|---|---|---:|---:|
| R11020 | 551 | `W22-12kJI` | `W22-12KJI` | 12000 | 200000 |
| R11027 | 569 | `W22-2k0JI` | `W22-2K0JI` | 2000 | 118321 |
| R11028 | 570 | `W22-2k2JI` | `W22-2K2JI` | 2200 | 124096 |
| R11029 | 571 | `W22-2k4JI` | `W22-2K4JI` | 2400 | 129614 |
| R11036 | 590 | `W22-4k7JI` | `W22-4K7JI` | 4700 | 181383 |

The [rating and forming record](../../../lib/passive/docs/tt_w20.evidence.md)
compares the two TT sheets and lists an ordering reference for each value.
At 25 °C the limit is the smaller of 200 V and the voltage giving 7 W at
nominal resistance, rounded down to whole millivolts. Check actual drop,
tolerance and hot derating separately. The catalogue's 75 ppm/°C is a
typical magnitude. Use the ±200 ppm/°C maximum for a worst-case check.

The library uses the controlled **36 mm** horizontal form, with a
1.4 mm finished hole and a 2.8 mm pad. A board drilled on the CERN
30.48 mm pitch needs separate forming and fit review. Check lead bends,
stand-off and cooling. This land still lacks a qualified body model.
The short `W22-240RJ` order is outside this set.

## Source and changes

CERN KiCad Libraries. Copyright 2024-2025 CERN.

SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified 2027-01-02. The R codes are local review IDs. Row numbers refer
to the frozen CERN.sqlite file with SHA-256
`02891423ed8f8dd0c4eb45d3147efdf135ce4d9cb84659c5bcaea0991576c457`.
The register pairs those fields with CoHDL declarations, pin digests
and lands. The database, vendor PDFs and CAD files are omitted.
