# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. The source of each drawing is recorded below by SHA-256 and either its path in the package or a retrieval URL. The generator checks pad numbers and centres against the ledger. The derivations distinguish PCB land patterns from physical terminals and describe any allowed offset.

## Documents

- Torex Semiconductor: XC6206 ETR0305_004b; vendored as `lib/@contrib/ldo/docs/xc6206.pdf`, SHA-256 `8fda1e40ea3e7c17178353aceba9c9a9794e56a1960d02b105c576429ce418ed`. Read only SOT-23 on p. 13. The overall height is a derived outer bound.

## Lands

- `SOT3P190X290X160N` (XC6206 ETR0305_004b p. 13): L x W x H [2.8, 2.9, 1.15] mm (2.6..3 x 2.7..3.1 x 1..1.3). the side view gives 1.1 ±0.1 across the body plus 0..0.1 to the seating plane. The end of one dimension is the start of the other. No A is printed. The midpoint sum is 1.15 and the outside limits are 1.00 and 1.30. Model 1.20 over a 0.10 stand-off. span 2.8 ±0.2, mould 1.6 (+0.2/−0.1) by 2.9 ±0.2, b 0.4, c 0.15, pair spacing 1.9 ±0.2. Use 0.30 for the flat portion (0.20 minimum). The exit is shown at mid-body. The ±1.15 copper centres are the library's construction. CoHDL +Y is down. Pin 1 is at the upper left after orientation. The generator checks lead order, pitch and flat toes on their own pads. Folds, draft and locator ink are illustrative.
