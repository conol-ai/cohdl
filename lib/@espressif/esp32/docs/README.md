# Espressif ESP32 reference documents

Version 0.3.0 fixes antenna keepouts in twenty generated module footprints
and the hand-audited `FP_ESP32_S3_WROOM_1`. The original antenna rectangles
now prohibit tracks, vias, pads, copper pours, and components on all copper
layers in KiCad output. External-antenna variants without a source antenna
region do not gain an invented exclusion. Pin mappings and pad geometry are
unchanged.

This version requires a CoHDL compiler built with the antenna-keepout fix
(after v0.8.1); v0.8.1 rejects the new `keepout` syntax. Use
`build --emit kicad_pcb`. IPC-2581 export currently rejects these footprints
explicitly because it cannot preserve the full restrictions. Additional RF
clearance, board-edge placement, and cutouts remain board-level obligations
from the particular module's datasheet.

The pinned S31-WROOM-3 source lists only front, back, and one inner copper
layer. This release conservatively extends its rectangle to all copper
layers and retains the original layer list in the source snapshot.

The generated catalog uses the local deterministic source index in
`esp32-part-catalog.md`; it accounts for all 318 exact MPNs in the frozen
Espressif Product Selector response, including an explicit reason for every
omitted row. The index records the official document URL, lifecycle, exact
device/pin source, concrete footprint, upstream revisions, retrieval date, and
snapshot hashes for every admitted part. This catalog-scale index avoids
duplicating hundreds of datasheet binaries in the immutable registry archive.

The two PDFs retained here are unmodified Espressif downloads used by the four
preserved, hand-audited ESP32-S3 declarations.

| File | Applies to | Official source | Version |
|---|---|---|---|
| `esp32-s3_datasheet_en.pdf` | Bare `ESP32-S3` and `ESP32-S3R8` SoCs | <https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf> | v2.2 (2026-03-05) |
| `esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf` | `ESP32-S3-WROOM-1-N8` and `ESP32-S3-WROOM-1-N8R2` | <https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf> | v1.8 (2026-03-02) |

SHA-256 checksums:

```text
2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f  esp32-s3_datasheet_en.pdf
27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435  esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf
```

Footprint geometry was checked against the unmodified CAD sources linked by
these datasheets. Both unversioned files were retrieved from Espressif on
2026-07-30:

| CAD source | Footprint coverage | SHA-256 |
|---|---|---|
| [`ESP32-S3_Footprint.asc`](https://www.espressif.com/sites/default/files/chips-dxf/ESP32-S3_Footprint.asc) | `qfn::ESPRESSIF_QFN56_0P4_7B` | `2f0e059f9ecef4350413068280a14e6f1f3e3792f512116b27138d4a6810fb5c` |
| [`ESP32-S3-WROOM-1 PCB Footprint.dxf`](https://www.espressif.com/sites/default/files/modules-dxf/ESP32-S3-WROOM-1%20PCB%20Footprint.dxf) | `FP_ESP32_S3_WROOM_1` | `565cb080dc99eb49e6e5ccfa97da0295ae1f1dc8113ff83ae10575a1e64f77e4` |

The module footprint remains in this package; the bare SoC footprint is
exported by the dedicated `qfn` package.

The complete 55-footprint frozen geometry set and its projection limits are
documented in `generated-footprints.md` here and
`qfn/docs/esp32-generated-footprints.md` in the dependency. The generated
geometry is derived from Espressif's pinned KiCad 3.2.1 library and direct
manufacturer PADS evidence; the corresponding CC-BY-SA-4.0 notice and KiCad
library exception are shipped as `LICENSE.kicad.md`.

`ESP32-S3R8` uses the same QFN56 land as the base `ESP32-S3`, but its 8 MB
Octal SPI PSRAM is internal to the package. `SPICS1` and `GPIO33` through
`GPIO37` are therefore modeled as required reserved terminals rather than
optional board GPIOs. `VDD_SPI` is fixed at 3.3 V for this variant. These
variant constraints follow the comparison and flash/PSRAM pin-mapping tables
in the stored v2.2 datasheet.

## qfn 0.3.0 in 0.3.2

Only the `qfn` dependency pin changed, from 0.2.1 to 0.3.0. `qfn` 0.3.0 removes `QFN48N40P600X600_1EP405X360`, which this package never used. The generated ESP32 QFN lands it takes from `qfn` are byte-identical in 0.3.0. No part, pin or land changed.

## ESP32-S3-WROOM-1 thermal-via lands in 0.3.3

The twelve plated thermal vias in pad 41 of `FP_ESP32_S3_WROOM_1` have 0.575mm copper lands, up from 0.50mm, around
the same 0.25mm drills. That gives a 0.1625mm annular ring, 0.0125mm above JLCPCB's 0.15mm plated-hole ring; 0.50mm
left 0.125mm and failed it on every hole, and 0.55mm would have met it with no margin. Espressif's DXF fixes only the
drills. At 0.575mm the lands reach 0.0375mm into the neighbouring islands, so pad 41's copper and mask opening are one
region, as Espressif's own 0.508mm PADS vias already make them; the mask left inside is four 0.67mm-wide dams.
Paste is unchanged. Its share of the exposed copper goes from 80.5% to 75.6%. No other part, pin or land changed.

## 3D bodies (0.4.0)

Twenty-six module lands gain a generated 3D body through RFC-035's footprint
`model` clause. Espressif publishes a model for these modules
(<https://github.com/espressif/kicad-libraries>, `3dmodels/espressif.3dshapes/`,
commit `d5b68fd9269c639b3a60681e00b91df33b4db4a3`), under a licence that permits
redistribution, but each file is 1.8 to 19.9 MB: manufacturer model exists and
permits redistribution; not vendored because it exceeds the package size
policy (1 MB per model file, RFC-035 open question 5). Each body is instead
generated (`tools/gen_esp32_models.py`) from the real body's measured extents
(`tools/esp32_data/model_measurements.json`): a PCB slab across the module and
the shield can on top, the antenna end bare. The 26 bodies total 338,720 bytes.

Espressif's model origins are not these lands' origins: each was measured
through the `(model …)` transform of Espressif's own footprint for the module,
which these footprints reproduce coordinate for coordinate, and the transform
is recorded in each body's `models/<land>.step.md`. Twenty-five lands needed
that recorded transform (two of them, C6-MINI-1U and H2-MINI-1U, a −90° turn
about x); ESP8684-WROOM-02UC's is the identity. No body leaves its courtyard,
misses a pad or puts its can over the antenna keepout.

Not modelled yet, and why:

- `FP_ESP32_C6_MINI_1` and `FP_ESP32_WROOM_32E`: Espressif's transform puts the
  model's lowest point at z = 0.483 mm and 0.099 mm, above the board. Seating
  them would correct Espressif's placement by judgment, so they wait.
- `FP_ESP32_S3_WROOM_2`: Espressif's footprint names the WROOM-1 model, not
  the WROOM-2 one.
- `FP_ESP32_C5_MINI_1`: a model exists, but Espressif's footprint has no
  `(model …)` clause, so there is no frame evidence.
- No Espressif model at all: `FP_ESP32_MINI_1U`, `FP_ESP32_PICO_D4`,
  `FP_ESP32_PICO_MINI_02`, `FP_ESP32_PICO_MINI_02U`, `FP_ESP32_PICO_V3`,
  `FP_ESP32_PICO_V3_02`, `FP_ESP32_S3_PICO_1`, `FP_ESP32_WROOM_DA`,
  `FP_ESP8685_WROOM_05`, `FP_ESP8685_WROOM_06`.
- `FP_ESP32_S3_WROOM_1`, the hand-audited land, is not one of the generated
  footprints, so its frame has not been compared with Espressif's.

Every part entry's height is recorded as unknown: no module datasheet is
vendored for most MPNs. Each record's review line is unsigned.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `esp32-s3-wroom-1_wroom-1u_datasheet_en.digest.md` | `esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf` | draft |
| `esp32-s3_datasheet_en.digest.md` | `esp32-s3_datasheet_en.pdf` | draft |
