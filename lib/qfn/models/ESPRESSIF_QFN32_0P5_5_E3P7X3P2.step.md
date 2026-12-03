# ESPRESSIF_QFN32_0P5_5_E3P7X3P2.step — provenance

The 3D body bound to the `qfn` land `ESPRESSIF_QFN32_0P5_5_E3P7X3P2` by its `model "models/ESPRESSIF_QFN32_0P5_5_E3P7X3P2.step"` clause.
The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.

## Source

- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>
- Upstream path: `Package_DFN_QFN.3dshapes/QFN-32-1EP_5x5mm_P0.5mm_EP3.7x3.7mm.step`
- Commit pinned: `706ebf838bc436fbfd8ff19ad9da44e89574bc11` (master, 2026-11-24); the file last changed in `6a893991ceb58ce235c7aa67308c4364cec0ac7b` (2025-09-19)
- STEP header time stamp: `none`
- sha256: 7e77a52b3e261a45529e0df739376ea7cd79204fb1afad81332a50f4f1607000
- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).

## Licence

- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.
- Attribution: the KiCad project and contributors.
- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).

## Modification and transform

- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does.

## Fit to the land (checked)

- Measured body (bounding box): 5.000 x 5.000 x 0.850 mm, z from 0.000.
- Datasheet body (L x W x H): 5 x 5 x 0.85 mm
- Datasheet range (L x W x H): 4.95..5.05 x 4.95..5.05 x 0.8..0.9 mm
- Deviation from nominal (L, W, H): +0.000, +0.000, +0.000 mm
- Datasheet row: Espressif ESP32-C6 Series Datasheet v1.6, Figure 7-2 QFN32 (5x5 mm) (p. 78; <https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf>, SHA-256 `c9bf7ece109859a93be2b4d780370478655a7830c0c171cea6670caf8ab3c339`), Dimensional Ref. table, transcribed from the rendered drawing (millimetres only, no inch column): D/E 4.950/5.000/5.050, A (overall height) 0.800/0.850/0.900. The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule).
- Max part height on the land: unknown
- Body represents parts up to: 0.9 mm (the row's maximum height)
- Entries without height evidence: 2 of 2
- Height evidence: `ESPRESSIF_QFN32_0P5_5_E3P7X3P2.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted.

## Review

- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, not by this review. Signed per batch: review log entry `vendor-kicad-1` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.
