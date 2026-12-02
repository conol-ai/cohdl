# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Texas Instruments: TPS255x data sheet SLVS841G; package outline DRV0006A, drawing 4222173/D 09/2026; vendored as `lib/load-switch/docs/tps255x.pdf`, SHA-256 `b6a2d18ce02fb21eafcc7e1f1d8c4d69074cac38fad44d496682f3393f26445e`. Read from the PDF's text layer and placed view by view on the page rendered at 120 dpi; TI prints each toleranced dimension as max over min and reference values in parentheses.

## Facts used (mm, [min, typ, max]; null = not printed)

- `TI_DRV0006A` (Texas Instruments p. 43, PACKAGE OUTLINE DRV0006A WSON (4222173/D)): A [0.7, None, 0.8], A1 [0.0, None, 0.05], A3 (0.2) TYP, the side view's terminal thickness, reference only, D [1.9, None, 2.1], E [1.9, None, 2.1], D2 [0.9, 1.0, 1.1], E2 [1.5, 1.6, 1.7], b [0.25, None, 0.35], L [0.2, None, 0.3], e 0.65. Views (confirmed by CoHDL against the rendered page): top view 2.1 over 1.9 both ways (max over min) -> D, E; side view 0.8 over 0.7 -> A, 0.05 over 0.00 -> A1, (0.2) TYP -> A3 (reference); bottom view 1 +/-0.1 across and 1.6 +/-0.1 along -> the exposed pad; '6X 0.3 over 0.2' -> terminal length L and '6X 0.35 over 0.25' -> terminal width b, the pairing fixed by the ALTERNATIVE TERMINAL SHAPE detail (0.3/0.2 horizontal, 0.35/0.25 vertical); boxed 0.65 pitch. Every part on this land is a TI part in package DRV0006A (TPS2552/TPS2553/TPS2553-1, TLV755P, LP5912), so TI's single drawing 4222173/D describes all of them; it was read from the TPS255x data sheet.
