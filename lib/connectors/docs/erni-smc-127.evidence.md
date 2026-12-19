# ERNI SMC, vertical 1.27 mm parts

[Manufacturer series](https://www.te.com/en/products/brands/erni/erni-smc-connectors.html). The historic ordering codes in
this record have no `-E` suffix. Newer product pages and drawings may
describe revised parts. Compare the whole terminal span, bracket gap
and seating height before considering a replacement.

- [E 074473, Edition 2, 09/00, Type B low profile](https://cdn-reichelt.de/documents/datenblatt/C100/SMCFLG~ERN.pdf) (7 pages, SHA-256 `1b5123744d4305b55d7d6e4f19029368aa031e3fc0bbf7060374ae075f119f8f`).
- [E 074473, Edition 2, 09/00, Type Q low profile](https://cdn-reichelt.de/documents/datenblatt/C100/SMCMLG~ERN.pdf) (7 pages, SHA-256 `8e9145987596b4c68babaf95c8d1e183fc300852caf2dc1c73e2ccb6f56be01f`).
- [E 074473, Edition 7, 12/08](https://media.distrelec.com/Web/Downloads/20/00/04362000.pdf) (44 pages, SHA-256 `54c3016beccdb58f10023d48219db1879154856be3e0360489ae255be8d3cf1f`).
- [E 074473, Edition 8, 09/14](https://media.distrelec.com/Web/Downloads/80/46/ERNI-SMC_eng.pdf) (48 pages, SHA-256 `703f61657ed04ccd3fa9bce6286da39b804caeac41bef97ca734c133390c3242`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

## Which drawing applies

All dimensions in mm. Pages count the PDF including its cover or
opening page. The third and fourth columns distinguish parts with
similar layouts across revisions. The height excludes the transport
hood and the locating pegs, which are represented by unplated drills
in the board. Allow separate space for the hood during assembly.

| Order | Contacts | Body | Edition | Drawing / order pages | Hole span | Clip gap | L × W × H |
|---|---:|---|---:|---|---:|---:|---|
| `064317` | 26 | socket | 2 | 6 / 7 | 19.66 | 2.6 | 21.60 × 7.20 × 6.20 |
| `064318` | 12 | socket | 2 | 6 / 7 | 10.77 | 2.6 | 12.70 × 7.20 × 6.20 |
| `064321` | 12 | plug | 2 | 6 / 7 | 10.77 | 2.6 | 12.70 × 7.20 × 6.70 |
| `124044` | 26 | socket | 7 | 31 / 33 | 19.66 | 2.6 | 21.60 × 7.20 × 9.00 |
| `154805` | 12 | socket | 7 | 30 / 33 | 10.77 | 2.6 | 12.70 × 7.20 × 6.20 |
| `204763` | 26 | socket | 8 | 27 / 29 | 19.66 | 2.2 | 21.60 × 7.20 × 13.65 |
| `354071` | 20 | socket | 8 | 27 / 29 | 15.85 | 2.2 | 17.78 × 7.20 × 13.65 |

Edition 2 shows A1 on the lower right of the plug, upper right of
the socket, with the board viewed from above. The two face each
other after flipping the mating board about X. Edition 7, pp. 30–31,
gives unhooded socket heights of 6.20 and 9.00. The corresponding
6.25 and 9.05 stacking values on p. 33 serve to select a mate.
Use the relevant housing drawing for 3D clearance.

Edition 8, pp. 27 and 29, lists the tall 20- and 26-position sockets
with height 13.65. The dimension table and SMT layout on p. 27 apply
to the vertical family. Use the height from the 13.65 row rather
than copying the 9.05 example. Page 13 gives the permissible board
spacing per plug and socket combination. A nominal shell model
does not certify the mating pair.

## Copper and drills

Viewed from above, +Y down. From A1 and B1 work left at 1.27 pitch.
The two rows of 0.80 × 1.10 lands have centres at y = ±2.75. The
outer contact is 2.21 ±0.03 from its nearest locator axis. The two
locator holes are 1.60 +0/−0.03, on the centreline, with spacing
tolerance ±0.03. The printed peg is 1.50 +0/−0.03. Specify these
finished tolerances separately to the fabricator.

Each end carries a single metal bracket. Do not connect the four
mechanical lands to nets. Their centres are 0.30 outboard of the
locator axes (the drawing also gives 0.30 inboard to the inner
edge of a 1.20 land). The outer Y span is 7.60. A 2.60 inner gap
gives 2.50-deep lands, while 2.20 gives 2.70. Check the 0.30
hole-edge to clip clearance on the latter. No voltage, current,
transmission-line performance or alternate order code is assumed.

## Manufacturer and source references

- `064317` [drawing p. 6](https://cdn-reichelt.de/documents/datenblatt/C100/SMCFLG~ERN.pdf) SHA-256 `1b5123744d4305b55d7d6e4f19029368aa031e3fc0bbf7060374ae075f119f8f`
- `064318` [drawing p. 6](https://cdn-reichelt.de/documents/datenblatt/C100/SMCFLG~ERN.pdf) SHA-256 `1b5123744d4305b55d7d6e4f19029368aa031e3fc0bbf7060374ae075f119f8f`
- `064321` [drawing p. 6](https://cdn-reichelt.de/documents/datenblatt/C100/SMCMLG~ERN.pdf) SHA-256 `8e9145987596b4c68babaf95c8d1e183fc300852caf2dc1c73e2ccb6f56be01f`
- `124044` [drawing p. 31](https://media.distrelec.com/Web/Downloads/20/00/04362000.pdf) SHA-256 `54c3016beccdb58f10023d48219db1879154856be3e0360489ae255be8d3cf1f`
- `154805` [drawing p. 30](https://media.distrelec.com/Web/Downloads/20/00/04362000.pdf) SHA-256 `54c3016beccdb58f10023d48219db1879154856be3e0360489ae255be8d3cf1f`
- `204763` [drawing p. 27](https://media.distrelec.com/Web/Downloads/80/46/ERNI-SMC_eng.pdf) SHA-256 `703f61657ed04ccd3fa9bce6286da39b804caeac41bef97ca734c133390c3242`
- `354071` [drawing p. 27](https://media.distrelec.com/Web/Downloads/80/46/ERNI-SMC_eng.pdf) SHA-256 `703f61657ed04ccd3fa9bce6286da39b804caeac41bef97ca734c133390c3242`
