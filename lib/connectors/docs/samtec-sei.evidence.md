# Samtec SEI single-row spring contacts

## Records read on 2026-12-16

- `SEI-120-02-G-S-AT` and `SEI-125-02-G-S-AB` [Assembly AJ, 3 sheets, original date 1996-12-11, revision date not printed](https://suddendocs.samtec.com/prints/sei-1xx-02-xx-s-x-xx-xx-mkt.pdf) (SHA-256 `26360e46debd110d7bcf4751a9fe7c1932e851f62fa5d45bbe1efb3a48e2172c`).
- `SEI-120-02-G-S-AT` and `SEI-125-02-G-S-AB` [Land pattern D, 3 sheets, ECN-237655, 2014-10-09](https://suddendocs.samtec.com/prints/sei-1xx-02-xx-s-x-xx-xx-footprint.pdf) (SHA-256 `9625aeef2c31a234d6a8ae4b30478fcd222c81042aabcb6a382712fca49814c8`).
- `SEI-120-02-G-S-AT` and `SEI-125-02-G-S-AB` [SEI/SIBF F-226 catalogue, 1 page, undated](https://suddendocs.samtec.com/catalog_english/sei.pdf) (SHA-256 `8159d43744ef0be7933683f0ff926a1cecd6d5992e170068adc7910b9649f561`).

The proprietary notice on both AJ and D requires written permission
to reproduce the drawings. Keep the URLs and checksums under LIBRARY.md
section 2, condition 1. Adding the catalogue PDF exceeds the package
size threshold in condition 3.

## Ordering and pinout

Assembly AJ sheet 1, order key and Fig. 1, specifies series SEI, lead
style 02, G selective gold, S single row, short body without threaded
inserts, and tube packing. The first contact is on the left when the
solder tails point towards +Y in plan view. Contacts P1 through PN
carry independent signals. The electrical contact on the other board
is the spring crown on the top of the connector.

| Order code | Contact count | Alignment posts | Holes in the PCB carrying the solder tails |
|---|---:|---|---|
| `SEI-120-02-G-S-AT` | 20 | top, Fig. 3 | none, posts face the mating board |
| `SEI-125-02-G-S-AB` | 25 | bottom, Fig. 4 | two unplated holes, Ø0.99 at (±11.50, 0) mm |

The SEI column of the F-226 catalogue lists 250 V AC / 354 V DC,
2.3 A with one pin powered and -55 to +125 °C. The field used by D001
is the DC connector rating. Establish insulation, contact loading,
the mating design and allowable working voltage separately.

## Solder-side lands in mm

PCB layout D p. 1 places the origin used here halfway between the two
alignment axes. The contact pitch is 1.000. X runs from -(N-1)/2 to
+(N-1)/2. Y is 5.84 to the end of each 0.56 × 1.35 land, hence 5.165
to its centre. Layout D p. 2 uses matching apertures and specifies
a 0.15 stencil. There are no insert holes. Use p. 3 separately for
the mating board, including its finish and alignment features.

The post pitch is (N-2) × 1.00. The metric tolerance in assembly Fig. 3
is malformed (0.0.5). Both Figs. 1 and 3 give ±0.002 inch, and the
title block defines inches as primary. The PCB hole positions above
come directly from the layout. The drawing allows up to two degrees
of post sway. Verify fit, board spacing and deflection in the assembly.

## Uncompressed outline in mm

The height to the top posts on -AT uses the 0.0650 inch REF housing
height in Fig. 1 plus the 0.050 inch post projection in Fig. 3.
Their sum, 2.921 mm, is a reference. Allow for tolerances separately.
On -AB, the contact sets the upper envelope. Section A-A prints
0.083 inch [2.104]. In inches, its nominal is 2.1082 mm and its
upper tolerance is 0.005 inch. The model uses 2.2352 mm. The two
bottom posts project 1.27 mm nominal below the board seating plane.
They have matching NPTHs and are omitted below that plane in the STEP.
The models omit the mating PCB and deflected contact geometry.
