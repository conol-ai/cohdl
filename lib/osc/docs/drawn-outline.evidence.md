# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Abracon: ABM8 ceramic SMD crystal data sheet, REVISED: 07-29-20; vendored as `lib/osc/docs/abracon-abm8.pdf`, SHA-256 `564ac331d8bf38b4ae1222444b0d9cfea3a6ba29148a8be906b2e0ffe40471d8`. Tolerances printed on the outline: +/-0.20 on the body, +/-0.10 on the terminals; the height is Table 2's 0.80 max for the ABM8 series (ABM81 and ABM82 are the lower-height series).

## Lands

- `FP_Crystal_3225` (ABM8 ceramic SMD crystal data sheet, REVISED: 07-29-20 p. 2): L x W x H [3.2, 2.5, 0.8] mm (3..3.4 x 2.3..2.7 x ..0.8). [p. 2, OUTLINE DRAWING, top view (image, confirmed on the page rendered at 130 dpi); toleranced +/-0.20] the body is 3.2 x 2.5 mm, centred on the four-terminal pattern (the drawing is symmetric and the land's pads are), long side along the land's x. [p. 2, Table 2 (text layer); max-only] the ABM8 height is 0.80 max; every part on this land is series ABM8 (the height options are the separate series ABM81 0.65 and ABM82 0.60), so the body is the 0.80 mm maximum envelope. [p. 2, bottom/top views] pin 1 is at the bottom-left of the top view, as the land's pad 1 (-1.15, +0.875) is; the four 1.2 x 0.9 mm terminals lie under the body and are not drawn separately.
