# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Richtek: RT6150A/B data sheet DS6150A/B-06, July 2018; vendored as `lib/@richtek/dcdc/docs/rt6150a-rt6150b-datasheet.pdf`, SHA-256 `35fcd01e0c71fc4249341b3704bb3ce4a032d13d2f78db494e34238d75bc8b93`. Read from the PDF's text layer: a symbol-labelled Min/Max table whose inch column restates every millimetre value.

## Facts used (mm, [min, typ, max]; null = not printed)

- `QFN10N50P250X250_1EP120X200` (Richtek p. 13, Outline Dimension, W-Type 10L DFN 2.5x2.5 Package): A [0.7, None, 0.8], A1 [0.0, None, 0.05], A3 A3 0.175..0.250 (toleranced), D [2.4, None, 2.6], E [2.4, None, 2.6], D2 [1.15, None, 1.25], E2 [1.95, None, 2.05], b [0.2, None, 0.3], L [0.35, None, 0.45], e 0.5. Views: all from the p. 13 table (Min/Max with inch restatement): A 0.700..0.800, A1 0.000..0.050, A3 0.175..0.250, b 0.200..0.300, D = E 2.400..2.600, the table's D2 1.950..2.050 and E2 1.150..1.250 (the exposed pad's long side runs along the land's y, so its 1.15..1.25 side is the land's x), e 0.500, L 0.350..0.450. Page 1 gives RT6150B in WDFN-10L 2.5x2.5 (code QW); the land's one part, RT6150B-33GQW, carries that code, so the table describes it (p. 12's 3x3 table is the RT6150A's).
