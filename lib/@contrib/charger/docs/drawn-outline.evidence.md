# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. The source of each drawing is recorded below by SHA-256 and either its path in the package or a retrieval URL. The generator checks pad numbers and centres against the ledger. The derivations distinguish PCB land patterns from physical terminals and describe any allowed offset.

## Documents

- Texas Instruments: BQ25185 SLUSF65B, DLH0010A 4226298/A (10/2020); <https://www.ti.com/lit/ds/symlink/bq25185.pdf>, read and hashed, not vendored, SHA-256 `c73ed7d63e6532bb05e26df30edd37c6ac2de310c1222a84a77625e15e133684`. Use the package limits on p. 29 and the separate PCB and stencil views on pp. 30–31.

## Lands

- `FP_TI_DLH0010A` (BQ25185 SLUSF65B, DLH0010A 4226298/A (10/2020) p. 29): L x W x H [2.2, 2, 0.8] mm (2.1..2.3 x 1.9..2.1 x ..0.8). p. 29 sizes each terminal to 0.25..0.35 × 0.15..0.25 and the centre paddle to 0.8..1.0 × 1.4..1.6. Take midpoints. The outer terminals reach the body edges at ±1.10, so their centres are ±0.95. Orient the bottom drawing to match the p. 30 top view. Pin 1 and the clipped paddle corner are at −X, −Y. the mould starts at 0.025, the midpoint of 0.00..0.05 above the seating plane. The distinct 0.10 REF metal is embedded in the mould. The paddle chamfer and locator spot are illustrative. p. 30 puts the centres of the 0.50 × 0.20 lands at x = ±1.05. Each pin has 0.20 toe extension to the outside. The 1.60 dimension is four 0.40 steps along Y. Use R0.05 corners and the separate p. 31 exposed-pad paste aperture 0.85 × 1.38. Thermal vias and process-specific stencil adjustments remain board decisions.
