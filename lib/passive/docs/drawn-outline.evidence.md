# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Murata: DFE201612E reference specification J(E)TE243A-0006D-01 (headed 'Reference Only', Murata's label for this specification); vendored as `lib/passive/docs/murata_dfe201612e_detailed_specification.pdf`, SHA-256 `6fbbdccedc9f58904a3e60d7e9c0e33917a03b7dd0d96716821988e89e4fb8ad`. 2.0 +/-0.2 x 1.6 +/-0.2, height 1.2 max. Read from the page rendered at 110 dpi.
- Sunlord: WPN series catalogue, Revised 2022/05/15, SHAPE AND DIMENSIONS table; vendored as `lib/passive/docs/sunlord_wpn_series.pdf`, SHA-256 `8885516070f2b85f5e57fa7a3fe390441f488912065e7b4f2f317e6d27d3f72d`. Per-series rows: A and B +/-0.2, C as a maximum. Read from the page rendered at 110 dpi.

## Lands

- `FP_L_0806_2016Metric` (DFE201612E reference specification J(E)TE243A-0006D-01 (headed 'Reference Only', Murata's label for this specification) p. 1): L x W x H [2.0, 1.6, 1.2] mm (1.8..2.2 x 1.4..1.8 x ..1.2). [p. 1, Physical Dimensions, top view; toleranced +/-0.2] the body is 2.0 x 1.6 mm with 0.5 +/-0.3 mm electrodes at the ends of its 2.0 mm side, so that side runs along the land's x, centred on the two terminals. [p. 1, end view; max-only] the height is 1.2 max, so the body is the 1.2 mm maximum envelope. the land carries the one part DFE201612E-2R2M=P2, a member of the series this specification covers.
- `FP_L_WPN201610U_2016Metric` (WPN series catalogue, Revised 2022/05/15, SHAPE AND DIMENSIONS table p. 2): L x W x H [2.0, 1.6, 1.0] mm (1.8..2.2 x 1.4..1.8 x ..1.0). [p. 2, SHAPE AND DIMENSIONS table, row WPN201610U (Fig. 3); toleranced +/-0.2] A 2.0 x B 1.6 mm; Fig. 3's bottom view puts the electrodes at the ends of A, so A runs along the land's x, centred on the two terminals. [the same row; max-only] C (height) 1.0 max, so the body is the 1.0 mm maximum envelope. the land carries the one part WPN201610U4R7MT, a member of the WPN201610U row (not the 1610H/M/P/S rows, whose heights differ).
