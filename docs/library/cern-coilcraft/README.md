# Coilcraft DO3316P from the CERN comparison

The [register](parts.tsv) adds **eight separate reel options** to passive
2.6.0. The local validation used an intermediate 2.5.0 build. Each
source manufacturer field ends in `ML`.
The CERN internal Part Number ends in `MLD`, and Coilcraft lists each
D code as a separate order. The short manufacturer strings stay intact.
Do not infer the packaging of an existing assembly from this register.

The [evidence](../../../lib/passive/docs/coilcraft_do3316p.evidence.md)
gives the manufacturer URLs, measurements and assembly limits. The
source column called Power contains amperes and agrees with the thermal
reference. No current limit is inferred. The original pad sizes and
centres agree with the printed metric land pattern. The CERN courtyard
left about 0.195 mm at the copper ends. The new land retains the copper
and increases this to 0.295 mm. Existing lands remain unchanged.

## Held for reconciliation

R07089 has a 330 µH short code. Document 179-1 gives 1.02 Ω maximum
DCR and 4.5 MHz typical self-resonance. The
[manufacturer value page](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-334/)
shows 1.0 Ω and 4.0 MHz. Both were read on 2026-12-28. Establish which
specification applies before adding that order.

## Review and reuse

The [body batch](../../design/rfc-035-review/connector-69.json) awaits
human review. The one-land model represents maximum clearance.
No supplier mapping, replacement policy or purchase commitment changes.

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified 2026-12-28. Source identifiers and order fields are paired with
separate CoHDL declarations. The land and clearance solid were drawn
locally from the manufacturer's dimensions. No upstream library files,
manufacturer CAD, PDFs or one-off import tools are included.
