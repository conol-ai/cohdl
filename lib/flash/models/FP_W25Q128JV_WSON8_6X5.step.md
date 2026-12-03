# FP_W25Q128JV_WSON8_6X5.step — provenance

The 3D body bound to the `flash` land `FP_W25Q128JV_WSON8_6X5` by its `model "models/FP_W25Q128JV_WSON8_6X5.step"` clause.
The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.

## Source

- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>
- Upstream path: `Package_SON.3dshapes/WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm.step`
- Commit pinned: `706ebf838bc436fbfd8ff19ad9da44e89574bc11` (master, 2026-11-24); the file last changed in `8c2e3b64de493700a1016ca3403a0ad3169de5db` (2024-02-26)
- STEP header time stamp: `none`
- sha256: 9e3cdbeba31188d6f31ec43bee1d94aff5a79d880edd12d016eef9c7c70f4d13
- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).

## Licence

- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.
- Attribution: the KiCad project and contributors.
- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).

## Modification and transform

- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does.

## Fit to the land (checked)

- Measured body (bounding box): 6.000 x 4.980 x 0.750 mm, z from 0.000.
- Datasheet body (L x W x H): 6 x 5 x 0.75 mm
- Datasheet range (L x W x H): 5.9..6.1 x 4.9..5.1 x 0.7..0.8 mm
- Deviation from nominal (L, W, H): +0.000, -0.020, +0.000 mm
- Datasheet row: Winbond W25Q128JV data sheet, Revision G (April 08, 2019), vendored as `lib/flash/docs/w25q128jv.pdf` (SHA-256 `5e2f6a77e0225a5c61b8f4b5b9680b57e0e1fe68cfc011465e30f665fe282057`), section 10.3 8-Pad WSON 6x5-mm (Package Code P), PDF p. 70 (printed 69), dimension table with inch column: D 5.90/6.00/6.10, E 4.90/5.00/5.10, A 0.70/0.75/0.80, A1 0.00/0.02/0.05, D2 3.35/3.40/3.45, E2 4.25/4.30/4.35; transcribed, then confirmed by CoHDL against the rendered page. The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule).
- Max part height on the land: unknown
- Body represents parts up to: 0.8 mm (the row's maximum height)
- Entries without height evidence: 1 of 1
- Height evidence: `FP_W25Q128JV_WSON8_6X5.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted.

## Review

- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, not by this review. Signed per batch: review log entry `vendor-kicad-1` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.
