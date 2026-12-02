# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- u-blox: MIA-M10Q data sheet UBX-22015849 R08, Figure 4 (drawing u-blox_MIA_M-LGA53, 21.06.2021); vendored as `lib/@contrib/gnss/docs/mia-m10q.pdf`, SHA-256 `bd8e04d2520251d70565a5187369db84b4e979fc14cf0a0b47c1adfdc2131a43`. Figure 4 is an image, read from a 450 dpi render: 4.5 +/-0.1 square, height 1 max, lands 0.27 on a 0.5 grid.

## Lands

- `FP_Ublox_MIA_M10Q_MLGA53_45x45mm` (MIA-M10Q data sheet UBX-22015849 R08, Figure 4 (drawing u-blox_MIA_M-LGA53, 21.06.2021) p. 19): L x W x H [4.5, 4.5, 1.0] mm (4.4..4.6 x 4.4..4.6 x ..1). [p. 19, Figure 4, top view; toleranced] the module is 4.5 +/-0.1 mm square, centred on its land grid. [side view; max-only] the height is 1 max, so the body is the 1.0 mm maximum envelope. [bottom view] 53 lands on a 9 x 9, 0.5 mm grid, rows A-J (no I) and columns 1-9, populated A1-A9, B1 B2 B8 B9, C1 C3-C7 C9, D1 D2 D9, E1-E4 E7 E9, F1 F3 F4 F7 F9, G1 G3-G7 G9, H1 H8 H9, J1-J9. The bottom view (A at the bottom, column 1 at the left) mirrored into the top view and turned 180 degrees puts A1 at the upper left, rows advancing down and columns right, which is the land's frame; every one of the 53 positions, read from the drawing, matches the land exactly - five fixed points (A1, A9, J1, J9, E9) determine the transform, and the other 48 confirm it. the land carries the one part MIA-M10Q-00B, the drawing's own.
