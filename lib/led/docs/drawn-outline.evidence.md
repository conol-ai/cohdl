# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Lite-On: LTST-C193KRKT-5A data sheet BNS-OD-C131/A4; vendored as `lib/led/docs/liteon-ltst-c193krkt-5a.pdf`, SHA-256 `a735509f0638262d6d43851e13f42ca05bf37c70e9afedbf3173f71591e392ac`. Note 2: +/-0.10 mm unless otherwise noted. Read from the page rendered at 110 dpi.
- Würth Elektronik: 150060GS75000 WL-SMCW data sheet, drawing revision 002.009 (2019-02-26); vendored as `lib/led/docs/wurth-150060gs75000.pdf`, SHA-256 `4e12ec7220fb4cb46c61b9f837bef372d82709fbba410caaf7aecae204abd60a`. Every dimension carries its own +/-0.1 on the drawing. Read from the page rendered at 110 dpi.

## Lands

- `FP_LED_0603_1608Metric` (LTST-C193KRKT-5A data sheet BNS-OD-C131/A4 p. 2): L x W x H [1.6, 0.8, 0.35] mm (1.5..1.7 x 0.7..0.9 x 0.25..0.45). [p. 2 (printed page 1), Package Dimensions, top/bottom views; +/-0.10 by Note 2] the body is 1.60 x 0.80 mm with 0.30 mm terminals at the ends of its 1.60 side, which runs along the land's x, centred on the two terminals. [the same drawing, end view; +/-0.10] the height is 0.35 mm (the 0.18 is the substrate). the land carries the one part LTST-C193KRKT-5A, the drawing's own.
- `FP_LED_0603_1608Metric_WURTH` (150060GS75000 WL-SMCW data sheet, drawing revision 002.009 (2019-02-26) p. 1): L x W x H [1.6, 0.8, 0.7] mm (1.5..1.7 x 0.7..0.9 x 0.6..0.8). [p. 1, Dimensions: side view; toleranced +/-0.1] the body is 1.6 x 0.8 mm (bottom view 0.8 +/-0.1), centred on the two terminals, long side along the land's x. [p. 1, end view; toleranced +/-0.1] the height is 0.7 mm; the 0.3 +/-0.1 in the side view is the terminal step, not the height. the land carries this one part, 150060GS75000, the drawing's own order code.
