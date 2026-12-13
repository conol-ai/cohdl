# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. The source of each drawing is recorded below by SHA-256 and either its path in the package or a retrieval URL. The generator checks pad numbers and centres against the ledger. The derivations distinguish PCB land patterns from physical terminals and describe any allowed offset.

## Documents

- Diodes Incorporated: DMG1012T DS31783 Rev. 8-2 (February 2022); vendored as `lib/mosfet/docs/diodes-dmg1012t.pdf`, SHA-256 `2f226aaee67a900773753a79c93d565820d01a300a4b1b7409fd07072da8aa40`. SOT523, millimetre limits on p. 6. Overall height is a derived outer bound.

## Lands

- `SOT3P100X160X80N` (DMG1012T DS31783 Rev. 8-2 (February 2022) p. 6): L x W x H [1.6, 1.6, 0.8] mm (1.45..1.75 x 1.5..1.7 x 0.6..0.9). the side view measures A1 from the seating plane to the lower mould surface and A2 from that surface to the top. No A is printed. A1 0..0.10 + A2 0.60..0.80 bounds 0.60..0.90. The typ values 0.05 + 0.75 give 0.80. Use both maxima for clearance. E 1.60 across leads, E1 0.80 across the mould and D 1.60 along the pair. Use b 0.22, c 0.12, e 0.50 and A3 0.50 above the mould bottom. Show a 0.22 flat within L 0.20..0.40, leaving space for the heel bend. C 1.29 and e1 1.00 locate the lands. CoHDL +Y is down. Pin 1 is at the upper left after orientation. The generator checks lead order, pitch and flat toes on their own pads. Folds, draft and locator ink are illustrative.
