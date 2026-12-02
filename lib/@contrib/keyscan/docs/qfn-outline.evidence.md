# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Texas Instruments: SCPS215G–SEPTEMBER2009–REVISEDJUNE2018; vendored as `lib/@contrib/keyscan/docs/tca8418.pdf`, SHA-256 `fdd74a30911f0a92a592be42f5f040600ce41609a1ce5d87b287ce435df6a944`. Read from the PDF's text layer and placed view by view on the page rendered at 150 dpi (millimetres); TI prints each toleranced dimension as max over min and reference values in parentheses.

## Facts used (mm, [min, typ, max]; null = not printed)

- `QFN24N50P400X400_1EP245X245` (Texas Instruments p. 50, PACKAGE OUTLINE RTW0024B WQFN - 0.8 mm max height, PLASTIC QUAD FLATPACK-NO LEAD, 4219135/B 11/2016): A [None, None, 0.8], A1 [0.0, None, 0.05], A3 (0.2) TYP, reference only, D [3.85, None, 4.15], E [3.85, None, 4.15], D2 [2.35, 2.45, 2.55], E2 [2.35, 2.45, 2.55], b [0.18, None, 0.3], L [0.3, None, 0.5], e 0.5. Views (transcribed, then confirmed by CoHDL against the rendered page): Top view: horizontal 4.15/3.85 and vertical 4.15/3.85 (toleranced) -> D, E. Side view: '0.8 MAX' (MAX-only) -> A; '0.05/0.00' (toleranced) -> A1. Rotated side view at right: '(0.2) TYP' extension lines are on the terminal's outer and inner faces (terminal thickness) -> A3, parenthesised = REF. Bottom view: square-box '2.45±0.1' (± toleranced, square symbol = both axes) -> D2 = E2; '24X 0.3/0.18' (toleranced) -> b; '24X 0.5/0.3' (toleranced) -> L; '20X [0.5]' boxed basic -> e; '2X [2.5]' boxed basic row span. Quotes: leading/trailing whitespace trimmed and internal runs of spaces collapsed to one; otherwise verbatim.
