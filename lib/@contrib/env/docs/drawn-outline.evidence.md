# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Bosch Sensortec: BME280 data sheet BST-BME280-DS001-23, Revision 1.23 (01/2022); vendored as `lib/@contrib/env/docs/bst-bme280-ds001.pdf`, SHA-256 `a2ccdb449fec94380742fe8eec851a11d9bd4142252d332b34682b4deecd7d89`. Figure 20 is an image, read from the page rendered at 300 dpi: body X and Y 2.50 basic, body Z 1.00 MAX, side view 0.93 +/-0.070.

## Lands

- `FP_Bosch_BME280_LGA8_2_5x2_5mm` (BME280 data sheet BST-BME280-DS001-23, Revision 1.23 (01/2022) p. 42): L x W x H [2.5, 2.5, 1.0] mm (NOM 2.5 x NOM 2.5 x ..1). [p. 42, Figure 20 table; basic] the body is 2.50 x 2.50 mm (BODY X, BODY Y), centred on the eight lands (the drawing is symmetric about its centre lines). [Figure 20 table; max-only] BODY Z 1.00 (MAX); [side view; toleranced] 0.93 +/-0.070, consistent with it; the body is the 1.00 mm maximum envelope. [bottom view] two rows of four 0.35 mm lands, 0.65 pitch, rows 1.95 apart, pad 1 top-right; mirrored into the top view and turned 90 degrees clockwise this is the land's arrangement (pads 1-4 down the +x column, 5-8 up the -x column). The rotation was determined from the drawing's own pad numbering, not fitted to the land, and the check compares the land against the drawing's centres (+/-0.975), never against the land's own coordinates. the land carries the one part BME280, the data sheet's own.
