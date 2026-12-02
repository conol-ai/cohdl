# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Texas Instruments: SLUSAV7–JANUARY2012; vendored as `lib/@ti/dcdc/docs/tps59650-datasheet.pdf`, SHA-256 `5afb9e1c3ff9da14259014c3315bc56cb099ed725d6c8f20aadcca3b1463cc68`. The outline is an image with no text layer: read from the page rendered at 150 dpi (millimetres), cross-checked by CoHDL against the rendered page.

## Facts used (mm, [min, typ, max]; null = not printed)

- `TI_RSL_S_PVQFN_N48` (Texas Instruments p. 49, MECHANICAL DATA RSL (S-PVQFN-N48) PLASTIC QUAD FLATPACK NO-LEAD, 4207548/B 06/11 (exposed pad on p50: THERMAL PAD MECHANICAL DATA, Exposed Thermal Pad Dimensions, 4207841-3/P 03/13)): A [0.8, None, 1.0], A1 [0.0, None, 0.05], A3 0,20 REF., reference only, D [5.85, None, 6.15], E [5.85, None, 6.15], D2 [3.5, 3.6, 3.7], E2 [3.95, 4.05, 4.15], b [0.14, None, 0.26], L [0.3, None, 0.5], e 0.4. Views (transcribed, then confirmed by CoHDL against the rendered page): p49 top view: horizontal '6,15/5,85' and vertical '6,15/5,85' (toleranced) -> D, E. p49 side view: '1,00/0,80' (toleranced) -> A; '0,05/0,00' (toleranced) -> A1; '0,20 REF.' -> A3 (REF). p49 bottom view: '48X 0,26/0,14' (toleranced) -> b; '48X 0,50/0,30' (toleranced) -> L; boxed '0,40' basic -> e; boxed '4,40' basic row span. p50 (bottom view, exposed thermal pad): '3,60±0,10' measured perpendicular to the pin 1-12 row -> D2 (land x); '4,05±0,10' measured parallel to the pin 1-12 / 25-36 rows -> E2 (land y), both ± toleranced; '1,20 NOM.' nominal from the EP edge to the pin 13-24 body edge (EP is off-centre); 'PIN 1 INDICATOR C0,30' chamfer.
