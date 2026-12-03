# FP_D_SOD_123.step — provenance

The 3D body bound to the `diode` land `FP_D_SOD_123` by its `model "models/FP_D_SOD_123.step"` clause.
The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.

## Source

- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>
- Upstream path: `Diode_SMD.3dshapes/D_SOD-123.step`
- Commit pinned: `706ebf838bc436fbfd8ff19ad9da44e89574bc11` (master, 2026-11-24); the file last changed in `6a893991ceb58ce235c7aa67308c4364cec0ac7b` (2025-09-19)
- STEP header time stamp: `none`
- sha256: b3dc4065573abc72e3d5b4cca0e908f72a24205a41b6284b1f75ccacbe99adf8
- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).

## Licence

- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.
- Attribution: the KiCad project and contributors.
- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).

## Modification and transform

- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does.

## Fit to the land (checked)

- Measured body (bounding box): 3.800 x 1.600 x 1.260 mm, z from -0.000.
- Datasheet body (L x W x H): 3.7 x 1.55 x 1.175 mm
- Datasheet range (L x W x H): 3.55..3.85 x 1.4..1.7 x 1..1.35 mm
- Deviation from nominal (L, W, H): +0.100, +0.050, +0.085 mm
- Datasheet row: Diodes Incorporated SOD123 package file (`lib/sod/docs/diodes-sod123.evidence.md`, the JEDEC SOD-123 outline this land follows): He 3.55-3.85, D 1.40-1.70, A 1.00-1.35 mm; nominal taken as each range's midpoint. The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule).
- Max part height on the land: unknown
- Body represents parts up to: 1.35 mm (the row's maximum height)
- Entries without height evidence: 1 of 1
- Height evidence: `FP_D_SOD_123.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted.

## Review

- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, not by this review. Signed per batch: review log entry `vendor-kicad-1` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.
