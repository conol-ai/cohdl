# 62 order codes from the next CERN comparison

The [order register](parts.tsv) covers four packages against
[CoHDL after #200](https://github.com/conol-ai/cohdl/commit/9bae004442b83891a7374a0f6c08f1886cdff49c).
Of 70 source entries, **30 match literally**, **32 have a separately
documented packing option** and **8 remain on hold**. None gains a supplier
binding. No existing part changes its land or pin assignment.

| Candidate package | Added | Basis | Evidence |
|---|---:|---|---|
| `passive` 2.3.0 | 21 | Exact Panasonic ERJP06 and ERJP08 codes ending in V | [Ratings and two reflow lands](../../../lib/passive/docs/panasonic_erjp.evidence.md) |
| `diode` 0.2.11 | 32 | Separate Nexperia BZV55-B/C orders ending in `,115` | [Ordering and cathode orientation](../../../lib/diode/docs/nexperia-bzv55.evidence.md) |
| `dcdc` 0.3.1 | 4 | Three TEL 8WI and one TVN 3 single-output module | [TEL 8WI](../../../lib/dcdc/docs/traco-tel8wi.evidence.md) and [TVN 3](../../../lib/dcdc/docs/traco-tvn3.evidence.md) |
| `voltage-reference` 0.1.0 | 5 | ADI REF19x orders in the Rev. L ordering guide | [Grades, pins and R-8 outline](../../../lib/voltage-reference/docs/adi-ref19x.evidence.md) |

The local comparison IDs retain the original source rows. For each diode,
`source_mpn` names the family member without packing and `order_code`
names an order offered by Nexperia. The original packing remains unknown.
These names are not aliases. Use the exact order when selecting a part.

## Held entries

- R10908, R10916, R10920, R10930 and R10933 lack a verified packaging
  suffix. Leave ERJP06F1200, ERJP06F8200, ERJP08F1004, ERJP08F3300 and
  ERJP08F4700 unresolved.
- R05911 and R05912 are TVN 3-0913 and TVN 3-0915. D001 compares rail
  annotations to a single limit per instance. Both nominal outputs
  (15 and 24 V) exceed the continuous **input** ceiling of 13.2 V. The
  library keeps that ceiling and defers these step-up parts.
- R09746 (REF193GS) appeared in Rev. J. Rev. L does not confirm that
  exact order. REF193GSZ is a different order.

## Review and release

The [library test](../../../tests/library/cern_793.rs) checks all 62 public
parts alongside the [previous 793](../cern-793/). It compares the primary
manufacturer and MPN, footprint, device or variant and a digest of pin names,
numbers, roles and obligations. Run it with
`cargo test --test library every_shipped_component_library_has_consistent_part_footprints`.
The 62 additions have 173 numbered terminals in total.

- Review the five new bodies in [connector-66](../../design/rfc-035-review/connector-66.json).
  The two TRACO bodies omit the projecting tails. Check underside clearance,
  finished-hole fit and metal-case isolation, including TVN 3 pins 9 and 12.
- The five references reuse [the narrow SOIC-8](../../../lib/soic/docs/RELEASE-STATUS.md).
  In `soic` 0.4.7 the simplified leads meet the moulding. The overall
  envelope and land are unchanged. Only the five ADI orders gain height
  evidence. The 18 other entries on that land still lack per-part heights.
  Review the updated body in [leaded-1](../../design/rfc-035-review/leaded-1.json).
  Nineteen other packages change only their dependency, version and lock
  metadata. DCDC also takes the new SOIC dependency.
- The comparison adds no vendor PDFs. See [section 2 of LIBRARY.md](../../../LIBRARY.md)
  and the respective package records. The Panasonic and ADI documents
  exceed the package-size and growth limits respectively. Maintainers need
  to decide on evidence-only distribution for Nexperia and TRACO and
  confirm distributor sources before publication. The [review log](../../design/rfc-035-review-log.md)
  still requires human sign-off.

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence text](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified on 2026-12-28 for this comparison. The register pairs selected
catalogue fields with CoHDL orders and pin mappings. The drawings and
limits come from the package-specific sources above. This change excludes
upstream CAD files, reading copies and one-off import tools. No endorsement
by CERN or by any component manufacturer is implied.
