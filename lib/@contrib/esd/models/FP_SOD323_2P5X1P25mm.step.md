# FP_SOD323_2P5X1P25mm.step — provenance

The 3D body bound to the `@contrib/esd` land `FP_SOD323_2P5X1P25mm` by its `model "models/FP_SOD323_2P5X1P25mm.step"` clause.
The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.

## Source

- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>
- Upstream path: `Diode_SMD.3dshapes/D_SOD-323.step`
- Commit pinned: `706ebf838bc436fbfd8ff19ad9da44e89574bc11` (master, 2026-11-24); the file last changed in `6a893991ceb58ce235c7aa67308c4364cec0ac7b` (2025-09-19)
- STEP header time stamp: `none`
- sha256: cd8619b2119cd95683a2c5e660ab4f2d4db674f696cd6f9e9756f221171a214d
- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).

## Licence

- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.
- Attribution: the KiCad project and contributors.
- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).

## Modification and transform

- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does.

## Fit to the land (checked)

- Measured body (bounding box): 2.500 x 1.250 x 1.110 mm, z from -0.000.
- Datasheet body (L x W x H): 2.5 x 1.3 x 1.1 mm
- Datasheet range (L x W x H): 2.3..2.7 x 1.2..1.4 x 1..1.2 mm
- Deviation from nominal (L, W, H): +0.000, -0.050, +0.010 mm
- Datasheet row: Diodes Incorporated SOD323 package file (`lib/sod/docs/diodes-sod323.evidence.md`), Package Outline Dimensions (p. 1): He (lead span) 2.30-2.70 (typ 2.50), D (body width) 1.20-1.40 (typ 1.30); height = A1 + A2, where the drawing dimensions A2 (1.00-1.10, typ 1.05) from the body top to its underside and A1 (max 0.10, typ 0.05, no minimum) from there to the seating plane, so the overall height is 1.00-1.20 (typ 1.10). A batch-3 refusal of this file compared its 1.11 mm against A2 alone; read against the drawing it fits. The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule).
- Max part height on the land: unknown
- Body represents parts up to: 1.2 mm (the row's maximum height)
- Entries without height evidence: 1 of 1
- Height evidence: `FP_SOD323_2P5X1P25mm.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted.

## Review

- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, not by this review. Signed per batch: review log entry `vendor-kicad-1` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.
