# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Awinic: Jul. 2021 V1.1; vendored as `lib/@contrib/led-driver/docs/aw21009.pdf`, SHA-256 `a49ae3a166609686a001bf45c0002fef231b7919d4e1a0f357f4cb4428ece6bc`. Read from the PDF's text layer and placed view by view on the rendered page; confirmed by CoHDL against the page.

## Facts used (mm, [min, typ, max]; null = not printed)

- `QFN20N40P300X300_1EP170X170` (Awinic p. 31, PACKAGE DESCRIPTION (no drawing number printed); Unit: mm): A [0.7, 0.75, 0.8], A1 [0.0, None, 0.05], A3 0.20 REF, D [2.95, 3.0, 3.05], E [2.95, 3.0, 3.05], D2 [1.65, 1.7, 1.75], E2 [1.65, 1.7, 1.75], b [0.15, 0.2, 0.25], L [0.35, 0.4, 0.45], e 0.4. Views (transcribed, then confirmed by CoHDL against the rendered page): A: side view '0.75±0.05' (toleranced). A1: side view '0.00~0.05' (min~max). A3: side view '0.20 REF' (lead thickness). D, E: top view '3.00±0.05' horizontal and vertical. D2, E2: bottom view '1.70±0.05' horizontal and vertical. b: '20X(0.20±0.05)'. L: '20X(0.40±0.05)' (terminal length, measured on pin 15/16 corner). e: '0.40 TYP' (untoleranced). '1.60 REF' terminal span and '0.3 REF' EP pin-1 chamfer not in schema.
