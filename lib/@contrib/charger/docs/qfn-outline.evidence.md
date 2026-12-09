# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Texas Instruments: BQ25185 data sheet SLUSF65B (revised August 2026; fetched 2026-12-09, SHA-256 equal to `lib/@contrib/charger/docs/bq25185.evidence.md`, deleted after reading); <https://www.ti.com/lit/ds/symlink/bq25185.pdf>, read and hashed, not vendored, SHA-256 `c73ed7d63e6532bb05e26df30edd37c6ac2de310c1222a84a77625e15e133684`. Read from the PDF's text layer and placed view by view on the page rendered at 300 dpi (millimetres); TI prints each toleranced dimension as max over min and reference values in parentheses.

## Facts used (mm, [min, typ, max]; null = not printed)

- `FP_TI_DLH0010A` (Texas Instruments p. 29, PACKAGE OUTLINE DLH0010A WSON - 0.8 mm max height, PLASTIC QUAD FLATPACK- NO LEAD, 4226298/A 10/2020): A [None, None, 0.8], A1 [0.0, None, 0.05], A3 (0.1) TYP, reference only, D [2.1, None, 2.3], E [1.9, None, 2.1], D2 [0.8, None, 1.0], E2 [1.4, None, 1.6], b [0.15, None, 0.25], L [0.25, None, 0.35], e 0.4. Views (transcribed, then confirmed by CoHDL against the rendered page): Top view: horizontal body 2.3/2.1 across the two 5-lead sides (datum B) -> D; vertical body 2.1/1.9 along the 5-lead rows (datum A) -> E. Side view: '0.8 MAX' (MAX-only) -> A; '0.05/0.00' (toleranced) -> A1. Right-hand side view: '(0.1) TYP' terminal thickness -> A3 (parenthesised REF). Bottom view: exposed pad 11 is '1.0/0.8' horizontal -> D2 and '1.6/1.4' vertical -> E2 (pin-1 chamfer lower-left in bottom view, upper-left in top view, matching the land); '10X 0.25/0.15' -> b; '10X 0.35/0.25' -> L; '8X [0.4]' boxed basic pitch -> e; '[1.6]' boxed basic row span.
