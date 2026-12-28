# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. The source of each drawing is recorded below by SHA-256 and either its path in the package or a retrieval URL. The generator checks pad numbers and centres against the ledger. The derivations distinguish PCB land patterns from physical terminals and describe any allowed offset.

## Documents

- TRACO Power: TEL 8WI, 07-Feb-2024; <https://datasheet.lcsc.com/datasheet/pdf/f71e13fb4130ca1c18024abc36563cf5.pdf>, read and hashed, not vendored, SHA-256 `3f932d901707748b640dce9af72c35ef6a94311ac4560012265935b0c8825f77`. Page 4 metric x.x +/-0.5 and x.xx +/-0.25 mm. The pin diameter has its own +/-0.05 mm tolerance.
- TRACO Power: TVN 3, 07-Aug-2025; <https://static.chipdip.ru/lib2/a/888/DOC066888279.pdf>, read and hashed, not vendored, SHA-256 `ee96075f59be730082438518bac1b21b46cdfed3ec6cc072299b1932bf8b6e4f`. Page 4 metric x.x +/-0.5 and x.xx +/-0.25 mm. The pin dimensions have their own +/-0.1 mm tolerance.

## Lands

- `FP_TRACO_TEL8WI` (TEL 8WI, 07-Feb-2024 p. 4): L x W x H [23.8, 13.7, 8.0] mm (23.3..24.3 x 13.2..14.2 x 7.5..8.5). [p. 4 bottom view, 2024] Reflect Y. Hole 1 is 3.0 in from the left edge. The row centres are at +/-5.08. Use 15.24 and 2.54 mm x steps. [p. 4 side view] Check 3.8 +/-0.5 mm leads below the base separately. [p. 4 outline] Centred nominal case plan. The envelope above the board includes the full upper height tolerance. It omits all below-board tails. Hold space on the reverse independently. A flush light corner marks the side nearest pin 1 for review only. It does not specify a manufacturer's marking or a cut in the case.
- `FP_TRACO_TVN3` (TVN 3, 07-Aug-2025 p. 4): L x W x H [21.8, 9.6, 11.2] mm (21.3..22.3 x 9.1..10.1 x 10.7..11.7). [p. 4 bottom view, 2025] Reflect Y. Hole 8 is 2.0 in from the right edge, row y = 3.60 - 4.80. For case pins 9 and 12 the land assumes flush 0.30 walls. No holes at stand-offs 10 and 11. [p. 4 side view] Fill the stand-off relief to the seating plane for clearance. Check the 4.1 signal and 3.5 case tails below it separately, both +/-0.5 mm. [p. 4 outline] Centred nominal case plan. The envelope above the board includes the full upper height tolerance. It omits all below-board tails. Hold space on the reverse independently. A flush light corner marks the side nearest pin 1 for review only. It does not specify a manufacturer's marking or a cut in the case.
