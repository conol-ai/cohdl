# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Nexperia: PMEG6010ELR product data sheet (1 January 2023), Fig. 16 package outline CFP3 (SOD123W), 08-11-06; vendored as `lib/diode/docs/nexperia-pmeg6010elr-datasheet.pdf`, SHA-256 `c0eb3503d558ac894117e0dc520c33b0fe4e832f98602b6f56dfc4fc9538f112`. Each dimension printed as max over min (millimetres). Read from the page rendered at 110 dpi.

## Lands

- `FP_D_SOD_123W` (PMEG6010ELR product data sheet (1 January 2023), Fig. 16 package outline CFP3 (SOD123W), 08-11-06 p. 8): L x W x H [3.5, 1.7, 1.0] mm (3.3..3.7 x 1.5..1.9 x 0.9..1.1). [p. 8, Fig. 16 top view; toleranced, max over min] the moulded body is 2.4..2.8 x 1.5..1.9 mm and the lead tips span 3.3..3.7 mm, along the land's x (pin 1, the cathode, at the land's pad 1). [p. 8, the same view] each lead is 0.75..1.05 mm wide; [side view] 0.10..0.22 mm thick and the overall height 0.9..1.1 mm. the land carries the one part PMEG6010ELR, the data sheet's own part.
