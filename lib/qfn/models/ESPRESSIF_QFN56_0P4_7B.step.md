# ESPRESSIF_QFN56_0P4_7B.step — provenance

The 3D body bound to the `qfn` land `ESPRESSIF_QFN56_0P4_7B` by its `model "models/ESPRESSIF_QFN56_0P4_7B.step"` clause.
The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.

## Source

- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>
- Upstream path: `Package_DFN_QFN.3dshapes/QFN-56-1EP_7x7mm_P0.4mm_EP4x4mm.step`
- Commit pinned: `706ebf838bc436fbfd8ff19ad9da44e89574bc11` (master, 2026-11-24); the file last changed in `add8ed9aae7001680ea23eba350690733253543b` (2022-12-29)
- STEP header time stamp: `none`
- sha256: b42d9b0c7a8d55564f4e9bb74be3ab877d958a268411c07a496787496cfb1b99
- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).

## Licence

- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.
- Attribution: the KiCad project and contributors.
- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).

## Modification and transform

- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does.

## Fit to the land (checked)

- Measured body (bounding box): 7.000 x 7.000 x 0.885 mm, z from 0.000.
- Datasheet body (L x W x H): 7 x 7 x 0.85 mm
- Datasheet range (L x W x H): 6.95..7.05 x 6.95..7.05 x 0.8..0.9 mm
- Deviation from nominal (L, W, H): +0.000, +0.000, +0.035 mm
- Datasheet row: Espressif ESP32-S3 Series Datasheet v2.2, Figure 7-1 QFN56 (7x7 mm) (p. 77 of the copy vendored as `lib/@espressif/esp32/docs/esp32-s3_datasheet_en.pdf`, SHA-256 `2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f`; source <https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf>), Dimensional Ref. table, transcribed from the rendered drawing (millimetres only, no inch column): D/E 6.950/7.000/7.050, A (overall height) 0.800/0.850/0.900. The ESP32-S2 parts on this land have the identical rows (ESP32-S2 Series Datasheet v1.9, Figure 7-1, p. 57, SHA-256 `7c0c54f11e79cc77b09ae070221f056e2c21a3746a8f3a23a0371c4efcf8e02d`); the exposed pad differs between variants and does not change the body. The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule).
- Max part height on the land: unknown
- Body represents parts up to: 0.9 mm (the row's maximum height)
- Entries without height evidence: 3 of 3
- Height evidence: `ESPRESSIF_QFN56_0P4_7B.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted.

## Review

- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, not by this review. Signed per batch: review log entry `vendor-kicad-1` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.
