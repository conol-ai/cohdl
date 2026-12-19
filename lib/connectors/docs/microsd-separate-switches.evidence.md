# Three microSD socket switch circuits

[DM3 series D49662, January 2017 (March 2025 imprint)](https://media.ret.hu/datasheet/DM3_Catalog_D49662_en.pdf) (12 pages, SHA-256 `a8506aadd6c8036a02d047c3285a2e6674315cacda383030554f28ecc8dfc8fd`).

[SD-502570-001 Rev A, 2009-04-17](https://datasheet.lcsc.com/datasheet/pdf/8e397554c1e7e218caad4d7d87fd106e.pdf?productCode=C429846) (4 pages, SHA-256 `a8955c89129243ffe8651e1a5c16401d00766c339615d42cabf3b5d153ebc75e`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

These are three different PCB designs. Match the full ordering code.
In each case contact 2 is CD/DAT3 on the **card**. Mechanical detection
is on separate lands. The eight contact numbers are DAT2, DAT3, CMD,
VDD, CLK, VSS, DAT0, DAT1 in that order. Check the card voltage separately.
The DM3 series rating of 125 V AC (page 2) applies to the connector.

Coordinates below are in mm in the component-side mounting view. X
increases rightwards and Y downwards. Use the layout side selector to
mount a part on the back. Do not pre-mirror its copper. Hatched areas
on these drawings become rectangular keepouts on **all** copper layers
in KiCad exports. This is a conservative library restriction. They also
exclude vias and other components. Review the remaining card, enclosure
and tool clearance in the actual design.

## DM3BT-DSF-PEJS, Hirose 609-0029-9, page 5

* Reverse push-push. The two switch contacts A and B are open when
  empty and close on insertion. Neither terminal is a shell hold-down.
* Set X = 0 on the card center and Y = 0 on the front edge of pads 1–8.
  Number from −3.2 to +4.5 by 1.1. The separate B land is 8.65 right of
  pad 1, with its forward edge 0.2 behind Y = 0. Ground G1 is 1.9 left
  of pad 1. On the opposite edge the 1.2-wide row is 8.9 from 1 to the
  near edge. Its three centers are at Y = 3.5, 9.7 (A) and 13.3.
* The asymmetric lower-left foot has a 1.5 × 1.9 stem and an extra
  0.5 × 0.5 toe. Preserve the C0.15 inside cut at the transition.
  Its stem's right edge is 3.05 left of pad 1. Keep copper clear between
  9.25 and 10.00 right of pad 1 from Y = −0.35 to 7.70, apart from
  the G2 land at 2.9–4.1.
* Reference along Y from the rear of the connector to the card end
  is 17.55 locked and 21.55 ejected. Allow room past the +Y edge.

## DM3CS-SF, Hirose 609-0032-3, page 7

* Hinged cover, contacts read right to left. Use the component view
  to associate the rear-right 1.2 square pad with DET. The switch shorts
  it to GND(1)–GND(4) on insertion. Tie the four shell lands to ground.
* The rear reference is Y = 0. With pin 1 at X = +3.2, the two rear
  ground centers are 6.3 and 1.4 to the left and DET is 1.65 to the
  right. The 2.6-long outer feet have centers at Y = 12.9. Signal lands
  extend from 12.4 to 14.4.
* Keep copper out of X = −5.05 to +3.75 at Y = 2.90–5.40 and the
  two 0.60 strips at X = −6.6 and +7.0 between Y = 7.80 and 11.60.
  Reserve space for the hinge to swing. Lock position 15.45 is a
  reference from the rear edge to the end of the card.

## Molex 502570-0893, sheets 1 and 2

* Use the embossed-tape ordering column on sheet 1. The solder side
  drawing is mirrored relative to sheet 2. The mounting layout starts
  with terminal 1 at the left of the data row. This is the normal
  socket with the card entering at the −Y end.
* In sheet 2 coordinates measured from the upper-left pattern corner,
  pad 1 is at (4.45, 3.75) with seven more at 1.10 pitch. Subtract
  (8.30, 3.75) to obtain the footprint coordinates. LEVER at
  (13.725, 10.60) is marked VSS. Route it **and** pin 6 to GND.
  Bring DET at (6.55, 15.325) to the sensing input if used. It is open
  when empty and closes to the lever when a card is inserted. Ground
  the four shell mounts.
* Sheet 2, note 3. Keep printed conductors out of three rectangles.
  In sheet coordinates their X/Y intervals are 13.35–13.85 / 8.65–9.65,
  11.15–14.05 / 13.15–14.55 and 7.50–8.50 / 14.95–15.45.
  The ejected card can extend 5.7 beyond the opening (sheet 1 reference).

## Manufacturer and source references

- `DM3BT-DSF-PEJS` [Hirose Electric](https://www.hirose.com/en/product/p/CL0609-0029-9-00)
- `DM3BT-DSF-PEJS` [drawing p. 5](https://media.ret.hu/datasheet/DM3_Catalog_D49662_en.pdf) SHA-256 `a8506aadd6c8036a02d047c3285a2e6674315cacda383030554f28ecc8dfc8fd`
- `DM3CS-SF` [Hirose Electric](https://www.hirose.com/en/product/p/CL0609-0032-3-00)
- `DM3CS-SF` [drawing p. 7](https://media.ret.hu/datasheet/DM3_Catalog_D49662_en.pdf) SHA-256 `a8506aadd6c8036a02d047c3285a2e6674315cacda383030554f28ecc8dfc8fd`
- `502570-0893` [Molex](https://www.molex.com/en-us/products/part-detail/5025700893)
- `502570-0893` [drawing p. 2](https://datasheet.lcsc.com/datasheet/pdf/8e397554c1e7e218caad4d7d87fd106e.pdf?productCode=C429846) SHA-256 `a8955c89129243ffe8651e1a5c16401d00766c339615d42cabf3b5d153ebc75e`
