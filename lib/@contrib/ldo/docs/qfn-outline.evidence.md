# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Richtek: DS9080-09 December 2024; vendored as `lib/@contrib/ldo/docs/rt9080.pdf`, SHA-256 `52d09967ef32672003df93d1382bc249715365406f59d110d9ebad6d618017d4`. Read from the PDF's text layer and placed view by view on the rendered page; confirmed by CoHDL against the page.

## Facts used (mm, [min, typ, max]; null = not printed)

- `FP_Richtek_ZQFN4L_1X1` (Richtek p. 18, 19.2 ZQFN-4L 1x1 Package (Z-Type 4L QFN 1x1 Package)): A [0.3, None, 0.4], A1 [0.0, None, 0.05], A3 A3 0.117 0.162 (Min Max), D [0.9, None, 1.1], E [0.9, None, 1.1], D2 [0.45, None, 0.55], E2 [0.45, None, 0.55], b [0.175, None, 0.275], L [0.2, None, 0.3], e 0.625. Views (transcribed, then confirmed by CoHDL against the rendered page): All from the p18 table (Min/Max columns only, no typ). side view A, A1, A3 (A3 = lead thickness). e '0.625' single value in the Min column, no Max = untoleranced (typ). D2 and E2 are dimensioned along the two 45-degree diagonals of the diamond-shaped (rotated-square) exposed pad, i.e. they are the diamond's side lengths, not x/y extents. H 0.039 and H1 0.064 (single values) are corner-cut offsets on the terminals, not in this schema. Problems noted: A3 is toleranced (min/max) so it is given as a [min, typ, max] cell, not a single number. D2/E2 measure a rotated (45 deg) diamond EP, not an axis-aligned rectangle; a generator must rotate it. Land SGND pad (0.283 side) is deliberately smaller than the package EP (0.45-0.55 side) - a land-pattern choice, not a contradiction of the outline. No typ values anywhere (Min/Max table).
