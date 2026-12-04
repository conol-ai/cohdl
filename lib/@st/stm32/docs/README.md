# Official documentation

## Generated device catalog

The broad device catalog is generated from two pinned, BSD-3-Clause-licensed
STMicroelectronics repositories. The checked-in normalized snapshot and
generator make the import reproducible without network access:

- [`stm32-open-pin-data.md`](stm32-open-pin-data.md) records the provenance,
  transformation rules, and limits for STM32CubeMX 6.18.0 pin data.
- [`stm32c5xx-dfp.md`](stm32c5xx-dfp.md) records the equivalent information
  for the STM32C5 device-family pack 2.1.0.
- [`STM32_OPEN_PIN_DATA_LICENSE.txt`](STM32_OPEN_PIN_DATA_LICENSE.txt) and
  [`STM32C5XX_DFP_LICENSE.md`](STM32C5XX_DFP_LICENSE.md) preserve the upstream
  license notices.

These sources establish package-specific physical pin identity. They do not
establish recommended land geometry or turn wildcard product patterns into
purchasable order codes. The generator emits `pub device` models broadly, but
emits an exact `pub part` only after checking an exact ST order code, generated
device, official ST datasheet URL, and qualified dependency-owned footprint.
The broader source join is recorded locally in
[`stm32-part-catalog.md`](stm32-part-catalog.md); its importer admits a mapping
only when every footprint pad number exactly matches the ST pin source.
Unsupported order codes remain devices and are never promoted by guessing from
a broad package label.

The emitted families are C0/C5, F0/F1/F2/F3/F4/F7, G0/G4, H5/H7,
L0/L1/L4/L4+/L5, N6, U0/U3/U5, WB/WB0/WBA, and WL. Families or package
variants with no complete source-backed physical pinout remain visible in the
generated coverage ledger rather than disappearing silently. STM32MP
application processors are an explicit product-category boundary: they are
not imported into this MCU package and require a separate interface and
package policy.

The exact-part catalog adds 2,389 electrical identities covering 3,303 exact
order-code rows and 103 concrete package variants. Reusable geometry lives in
the focused `qfp`, `bga`, `soic`, and `csp` packages. The fourteen F072 parts
retain the stronger local DS9826 audit and its five directly transcribed land
patterns. QFN/QFPN parts remain excluded where the primary ST pin source omits
their required exposed pad; newer package variants without one exact concrete
mapping likewise remain device-only.

The catalog-scale source index replaces 1,240 duplicate local PDFs with one
deterministic local mapping document containing each identity's official ST
datasheet URL. This keeps the immutable package archive bounded while retaining
per-part source traceability. The exact KiCad library commits and unmodified
CC-BY-SA-4.0 notice are included; KiCad is used as an attributed secondary
cross-reference, while ST remains authoritative for MPN spelling and pins.

The 2,284-device catalog produces a large API-docs schema-v1 sidecar. Registry
uploads remove insignificant JSON whitespace for transport, and the registry's
200 MB application limit accommodates the complete catalog without silently
dropping device coverage. The browser fetches this document only when the API
tab or an item deep link is selected. Its compact sidecar exceeds the Worker's
16,000,000-byte in-memory indexing threshold, so it is streamed and remains
fully browsable but does not contribute part rows to registry search.

## `stm32f072cb-datasheet.pdf`

- Covers: the 14 DS9826-backed F072 part identities in LQFP48, LQFP64,
  LQFP100, UFBGA64, and UFBGA100 listed in `tools/stm32_data/parts.json`.
- Document identity: DS9826 Rev 6, 2019-09-03.
- Official URL:
  <https://www.st.com/resource/en/datasheet/stm32f072cb.pdf>
- Retrieval mirror:
  <https://www.mouser.cn/datasheet/2/389/stm32f072c8-1851113.pdf>
- Retrieved: 2026-07-30.
- SHA-256:
  `660bc16b5cf99b649da4ebcd2d1bb8d232edd3fb1dc275977b3c6389a85d2453`
- Footprint authority: Figure 50, "Recommended footprint for LQFP48
  package."
- Exact order-code authority: the ordering-information scheme identifies
  `STM32F072CBT6` as the tray code and the `TR` suffix as tape-and-reel
  packing. Both codes resolve to one generated part identity.
- Geometry ownership: `qfp::QFP50P900X900X160_48N` in the focused `qfp`
  package. The STM32 package owns the device/part binding and datasheet, not
  the reusable copper geometry.

The official global and China ST endpoints were available for browser review
on 2026-07-30 but timed out during binary retrieval. The stored file is the
same ST-authored DS9826 Rev 6 production datasheet served by authorized
distributor Mouser; its cover, document identity, pin tables, and LQFP-48
recommended-land page were independently checked after download.

## Footprint frame change in 0.3.0

Version 0.3.0 follows qfp 0.3.0 and soic 0.3.0, which turned `qfp::QFP50P900X900X160_48N`, `qfp::KICAD_LQFP_32_7X7MM_P0_8MM`, `qfp::KICAD_LQFP_48_7X7MM_P0_5MM`, `soic::KICAD_SOIC_8_3_9X4_9MM_P1_27MM` and `soic::KICAD_TSSOP_20_4_4X6_5MM_P0_65MM` by a quarter turn (270) onto the
assembler's frame (library plan W3). Pad numbers and lands are unchanged, but
a design that places a part on one of these lands sees its copper turn after
`cohdl update`, with `check` and `build` still passing. Migrate the design's
`place` statements first, as the land package's README describes, with
`tools/realign_place.py`.

## LCSC supplier bindings in 0.3.0

Six entries carry a `supplier lcsc` binding (RFC-034). Each part number is
confirmed on its JLCPCB part page (`tools/sourcing_data/lcsc_map.json`), and
each frame was read on the assembler's preview of frame board 2 on 2026-11-02
(`tools/sourcing_data/jlc_frames.json`).

| Part | Entry | LCSC | Land | Binding |
|---|---|---|---|---|
| `MCU_STM32L412K8T6` | primary | C529436 | `qfp::KICAD_LQFP_32_7X7MM_P0_8MM` | `supplier lcsc "C529436"` |
| `MCU_STM32F427VGT6` | primary | C117815 | `qfp::KICAD_LQFP_100_14X14MM_P0_5MM` | `supplier lcsc "C117815" rotate 270` |
| `MCU_STM32L496VGT6` | primary | C717701 | `qfp::KICAD_LQFP_100_14X14MM_P0_5MM` | `supplier lcsc "C717701" rotate 270` |
| `MCU_STM32F767BIT6` | primary | C129276 | `qfp::KICAD_LQFP_208_28X28MM_P0_5MM` | `supplier lcsc "C129276" rotate 270` |
| `MCU_STM32H743VIH6` | alt `STM32H743VIH6TR` | C1857444 | `bga::KICAD_TFBGA_100_8X8MM_LAYOUT10X10_P0_8MM` | `supplier lcsc "C1857444"` |
| `MCU_STM32G431RBI6` | primary | C730103 | `bga::KICAD_UFBGA_64_5X5MM_LAYOUT8X8_P0_5MM` | `supplier lcsc "C730103"` |

The LQFP100 and LQFP208 lands are not yet on the assembler's frame, so their
bindings carry the measured quarter turn. When qfp moves those lands, these
bindings return to the default in the same release, and designs that place
them migrate with `tools/realign_place.py`, as for the moves above.

A binding changes no connection, no geometry and no verdict. A plain `build`
writes the same neutral BOM and CPL. The KiCad netlist gains an `LCSC` field
for each instance whose primary entry is bound (five of the six; the H743
binding is on an alternate). `cohdl build --supplier lcsc` adds the LCSC BOM,
map and CPL, and selects the bound `STM32H743VIH6TR` alternate there.

## LCSC supplier bindings in 0.3.1

0.3.1 keeps the six bindings of 0.3.0 and adds four. The first three part
numbers entered `tools/sourcing_data/lcsc_map.json` when the B2 full run was
promoted (`lcsc_backfill/2026-11-06-full-aliases/`), and each already had a
frame row:

| Part | Entry | LCSC | Land | Binding | Preview |
|---|---|---|---|---|---|
| `MCU_STM32F103C8T6` | primary | C8734 | `qfp::KICAD_LQFP_48_7X7MM_P0_5MM` | `supplier lcsc "C8734"` | frame board 2, 2026-11-02 |
| `MCU_STM32L151C8T6` | primary | C9861 | `qfp::KICAD_LQFP_48_7X7MM_P0_5MM` | `supplier lcsc "C9861"` | frame board 3, 2026-11-05 |
| `MCU_STM32F030C8T6` | primary | C23922 | `qfp::KICAD_LQFP_48_7X7MM_P0_5MM` | `supplier lcsc "C23922"` | frame board 3, 2026-11-05 |
| `MCU_STM32L152VCH6` | primary | C1338995 | `bga::KICAD_UFBGA_100_7X7MM_LAYOUT12X12_P0_5MM` | `supplier lcsc "C1338995" rotate 270` | frame board 3, 2026-11-05 |

**C1338995 rests on weaker evidence than the others.** It was read by hand,
on one top copy: both of the preview's marks sit at the corner a quarter turn
counter-clockwise from ball A1, and none sits near A1. The three LQFP48
bindings were read by the script on four copies each. C1338995 was held back
from 0.3.0 for that reason and is to be reviewed on its own. If the review
rejects it, removing its row from `jlc_frames.json` and regenerating drops only
that clause.

The land versions are those of the packages that own the lands (`qfp` 0.3.0,
`bga` 0.2.0), not this package's. The KiCad netlist gains an `LCSC` field for
the four instances' primaries.


## Datasheets recorded, not shipped

Rule B condition 3 keeps these ten out of the package (together they would take its files to 43,949,330 B). Each has an evidence record with its URL, revision, page count and SHA-256.

| Record | Parts | Document | Pages | SHA-256 |
|---|---|---|---:|---|
| `stm32f030c8-datasheet.evidence.md` | `STM32F030C8T6`, `STM32F030C8T6TR` | DocID024849 Rev 1, July 2013 (initial release, 04-Jul-2013) | 88 | `2cb57cb91b7694e1e0f76b6847aaf4fb3205e7903aa044886d0b3ff7265c8519` |
| `stm32f103c8-datasheet.evidence.md` | `STM32F103C8T6`, `STM32F103C8T6TR` | DS5319 Rev 18, March 2022 (29-Mar-2022) | 116 | `0596dd57693c93d214c9cb69186429883c853bad8650926def57c1ed3cdf2e9f` |
| `stm32f427vg-datasheet.evidence.md` | `STM32F427VGT6`, `STM32F427VGT6TR` | DocID024030 Rev 4, January 2015 | 226 | `9eccb942b0df757c906979b15deb36ac24a52f1f9f425e220da25ccc68266451` |
| `stm32f767bi-datasheet.evidence.md` | `STM32F767BIT6` | DocID029041 Rev 5, August 2017 | 256 | `3d2a3b76d5ba156ecb71683b9e9e8678ebbb8b0e98f74ff211d7313ff248cdc3` |
| `stm32g431rb-datasheet.evidence.md` | `STM32G431RBI6`, `STM32G431RBI6TR` | DS12589 Rev 2, 2019-10-28 | 200 | `5994e7e78a451db7cb0b7ab3f475aea094901f1298a311e0f5826d27e55db98f` |
| `stm32h743vi-datasheet.evidence.md` | `STM32H743VIH6`, `STM32H743VIH6TR` | DS12110 Rev 8, April 2021 | 358 | `1aaff172abf59e6d78504e735a428865f636b22f3af0d4871e30ff4ba7129b13` |
| `stm32l151c8-datasheet.evidence.md` | `STM32L151C8T6`, `STM32L151C8T6TR` | Doc ID 17659 Rev 7, October 2012 (26-Oct-2012) | 117 | `f6403fa4ebb08ec3f1e40ad8e040aaa25ccceb980c01c6c36af59a3bb3f07d0b` |
| `stm32l152vc-datasheet.evidence.md` | `STM32L152VCH6` | DocID022799 Rev 13, August 2017 (25-Aug-2017) | 136 | `5e6d5674cd06c1088d8cff4a0daba2283ea6d022277c94899326fe0298b928e6` |
| `stm32l412k8-datasheet.evidence.md` | `STM32L412K8T6`, `STM32L412K8T6TR` | DS12469 Rev 7, 2019-09-26 | 193 | `5104ae3be2936485c977a38fc8a3da92018581bb5c13c6e0f3b501e1f6a7902e` |
| `stm32l496vg-datasheet.evidence.md` | `STM32L496VGT6`, `STM32L496VGT6TR` | DS11585 Rev 11, 2020-01-20 | 281 | `f285c0ab8ccf5d95df61cf9aad87c3766bc7f1bb49956970701ea088f24fbdaa` |

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `stm32f072cb-datasheet.digest.md` | `stm32f072cb-datasheet.pdf` | draft |
| `stm32f030c8-datasheet.digest.md` | `stm32f030c8-datasheet.evidence.md` | draft |
| `stm32f103c8-datasheet.digest.md` | `stm32f103c8-datasheet.evidence.md` | draft |
| `stm32f427vg-datasheet.digest.md` | `stm32f427vg-datasheet.evidence.md` | draft |
| `stm32f767bi-datasheet.digest.md` | `stm32f767bi-datasheet.evidence.md` | draft |
| `stm32g431rb-datasheet.digest.md` | `stm32g431rb-datasheet.evidence.md` | draft |
| `stm32h743vi-datasheet.digest.md` | `stm32h743vi-datasheet.evidence.md` | draft |
| `stm32l151c8-datasheet.digest.md` | `stm32l151c8-datasheet.evidence.md` | draft |
| `stm32l152vc-datasheet.digest.md` | `stm32l152vc-datasheet.evidence.md` | draft |
| `stm32l412k8-datasheet.digest.md` | `stm32l412k8-datasheet.evidence.md` | draft |
| `stm32l496vg-datasheet.digest.md` | `stm32l496vg-datasheet.evidence.md` | draft |
