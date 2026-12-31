# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. The source of each drawing is recorded below by SHA-256 and either its path in the package or a retrieval URL. The generator checks pad numbers and centres against the ledger. The derivations distinguish PCB land patterns from physical terminals and describe any allowed offset.

## Documents

- NSIWAY: NS4150B V1.4 (December 2022) `10.1, original JPEG page; <https://nsiway.com.cn/static/upload/image/20250402/1743579774117583.jpg>, read and hashed, not vendored, SHA-256 `d0e496e0f21de85eadbe4c19478638593dc2e603e8f614639243b59a72fbd30a`. MSOP-8, millimetres on p. 9. The archived NS4150 is a different document.

## Lands

- `SOP8P65X490X110N` (NS4150B V1.4 (December 2022) `10.1, original JPEG page p. 9): L x W x H [4.9, 3.0, 1.1] mm (4.7..5.1 x 2.9..3.1 x ..1.1). the manufacturer's NS4150B page shows A 1.10 max, D and E1 3.00, E 4.90, e 0.65 BSC. Use A1 0.15 + A2 0.95 at the top of their ranges. No inference from NS4150 is needed. b 0.29..0.38, c 0.15..0.20, L 0.40..0.70 use midpoints. A3 0.35 above the lower mould plane. The ±2.175 copper centres correspond to E/2 − L/2. CoHDL +Y is down. Pin 1 is at the upper left after orientation. The generator checks lead order, pitch and flat toes on their own pads. Folds, draft and locator ink are illustrative.
