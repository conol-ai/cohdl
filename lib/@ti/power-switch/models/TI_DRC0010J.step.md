# TI_DRC0010J.step — provenance

The 3D body bound to the `@ti/power-switch` land `TI_DRC0010J` by its `model "models/TI_DRC0010J.step"` clause.
The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.

## Source

- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>
- Upstream path: `Package_SON.3dshapes/VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm.step`
- Commit pinned: `706ebf838bc436fbfd8ff19ad9da44e89574bc11` (master, 2026-11-24); the file last changed in `5dde3dd953d485d36493940920d88f7bf7d1efe6` (2018-01-27)
- STEP header time stamp: `none`
- sha256: 85804ba94b0730ed3d056007f77b4e0d612870916a4c6134f9b44fb798c4b30a
- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).

## Licence

- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.
- Attribution: the KiCad project and contributors.
- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).

## Modification and transform

- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does.

## Fit to the land (checked)

- Measured body (bounding box): 3.000 x 3.000 x 0.930 mm, z from 0.000.
- Datasheet body (L x W x H): 3 x 3 x 0.9 mm
- Datasheet range (L x W x H): 2.9..3.1 x 2.9..3.1 x 0.8..1 mm
- Deviation from nominal (L, W, H): +0.000, +0.000, +0.030 mm
- Datasheet row: Texas Instruments TPS2662x data sheet SLVSDT4F (October 2017, revised December 2021), vendored as `lib/@ti/power-switch/docs/tps2662.pdf` (SHA-256 `ff038eaa557fb618f93c0b6276a5ae08d0d3d9fbff1dddf0c45974a89120aefa`), PACKAGE OUTLINE DRC0010J (4218878/B 07/2018), p. 43: top view 2.9..3.1 x 2.9..3.1 (toleranced, max over min), side view height 0.8..1.0 (toleranced), stand-off 0.00..0.05, exposed pad 1.65 +/-0.1 x 2.4 +/-0.1; transcribed, then confirmed by CoHDL against the rendered page; nominal taken as each range's midpoint (TI states ranges only). The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule).
- Max part height on the land: unknown
- Body represents parts up to: 1 mm (the row's maximum height)
- Entries without height evidence: 2 of 2
- Height evidence: `TI_DRC0010J.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted.

## Review

- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, not by this review. Signed per batch: review log entry `vendor-kicad-1` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.
