# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- DongGuan XunPu Electronics (XUNPU): TS-1088R-XXX manufacture drawing, REV: A (the copy LCSC serves for C455280; fetched 2026-12-09, SHA-256 equal to `lib/switches/docs/xunpu-ts-1088r-02026.evidence.md`, deleted after reading); <https://datasheet.lcsc.com/datasheet/pdf/d36ef8d43e89de62c59fa43456d00a3f.pdf?productCode=C455280>, read and hashed, not vendored, SHA-256 `fbcea844b292de8d0377a6b6023cca960ec9907c43e9849f1dad22680ab06383`. Title-block tolerances: 0.5~2 +/-0.10, 2~5 +/-0.25, 5~10 +/-0.30 mm. Read from p. 1 rendered at 400 dpi.

## Lands

- `FP_XUNPU_TS_1088R` (TS-1088R-XXX manufacture drawing, REV: A (the copy LCSC serves for C455280 p. 1): L x W x H [5.0, 3.0, 2.0] mm (4.75..5.25 x 2.75..3.25 x 1.9..2.1). [p. 1, top view and PCB.WELDING DRAWING; title-block 2~5 +/-0.25] the LCP housing is 3.90 x 3.00 mm, centred on the two 1.05 x 2.00 mm pads (5.50 mm outer span, 3.40 mm inner gap -> centres +/-2.225 mm), and the two 1.30 mm-wide gull-wing terminals span 5.00 mm along x (-2.50 .. +2.50 mm). [p. 1, side view and ordering code table; title-block 0.5~2 +/-0.10] the housing height is 1.50 mm, and for suffix `020` (TS-1088R-02026, `020: 2.0H`, `R: without post`) the 1.80 mm-diameter actuator button rises to H = 2.0 mm above the board. the land carries the one part SW_XUNPU_TS_1088R_02026 (TS-1088R-02026).
