# Coilcraft 0805CS ceramic wirewound inductors

[Coilcraft Document 100, Chip Inductors – 0805CS (2012)](https://www.coilcraft.com/getmedia/dd5f20e4-1ff7-43df-8317-b693eb2dce3e/0805cs.pdf),
revised 08/05/22 (2022-08-05), three pages. The supplied copy (retrieval
record dated 2026-12-24) has SHA-256
`fccf2b1840d888222bd553cb4d73ef84a9d1a66a9f641e66c53fc11da2dd09fe`.
Only this evidence ships under LIBRARY.md §2 condition 3. The package
already exceeds 27,288,503 bytes without the PDF.

## Ordering and electrical data

Page 1, rows 151 and 470, notes 1–9. Electrical data at 25 °C.

| Exact MPN | Inductance ±2% | Minimum Q | Typical SRF | Maximum DCR | Reference Irms | Dot |
|---|---|---|---|---|---|---|
| 0805CS-151XGLC | 150 nH at 100 MHz | 50 at 250 MHz | 920 MHz | 0.56 ohm | 400 mA | Blue |
| 0805CS-470XGLC | 47 nH at 200 MHz | 60 at 500 MHz | 1700 MHz | 0.31 ohm | 500 mA | Black |

X belongs to each printed stem. Note 1 assigns no separate meaning to X.
The three ordering fields after it are G (±2%, offered in both rows),
L (RoHS silver-palladium-platinum-glass frit, **not halogen-free**)
and C (7-inch EIA-481 embossed plastic tape, 2,000 parts per full reel).
The L-specific note takes precedence over the general environmental
description on p. 2 and replaces the table's standard R finish. Confirm
quantity, availability and feed arrangement separately. Partial C orders
can come on tape without machine-ready leader and trailer.

The inductance test uses an HP 4286A with SMD-A fixture and correlation
pieces. Q uses a 4291A with 16193 fixture, SRF an 8720D with SMD-D and
DCR a Cambridge Technology micro-ohmmeter with CCF858. Only nominal
inductance enters the typed spec. Irms gives a 15 °C rise from 25 °C
ambient for reference. It establishes neither an absolute maximum nor
a saturation or RF current rating. Page 2 gives ambient −40 to +125 °C
with Irms and maximum part temperature +140 °C including rise. Page 3
shows typical curves only.

## Terminals, copper and clearance

Page 2, terminal face and side views, metric table and Recommended Land
Pattern. The winding joins two wraparound ends without a tap or assigned
numbers. The dot is a nonunique value mark (p. 1 note 8). No winding
start or polarity is specified. In board top view (+x right, +y down)
turn the vertical land sketch 90° counterclockwise. The upper rectangle
becomes required passive A/1 on the left and the lower B/2 on the right
by library convention. There is no pin-one mark.

H = 1.78 across the winding, I = 1.02 along it and inner gap J = 0.76 mm
give two rectangular SMD lands 1.02 × 1.78 mm at x = ±0.89 mm, y = 0.
Copper spans 2.80 × 1.78 mm. Terminal width E = 1.27, F = 0.43, G = 1.17
and approximate wrap 0.38 mm at each end describe the part. D = 0.51 mm
is a reference at the pick-and-place material. These dimensions do not
define pad sizes or a toleranced terminal model.

For these two codes A × B × C maxima are 2.29 × 1.73 × 1.52 mm before
optional solder. The wider B exception starts at -562. Allow an additional
0.152 mm with solder (1.672 mm total per the table note). The generated
STEP encloses the dry maximum only. Maximum-only dimensions cannot
qualify an external body. No third-party CAD was used.

The centred 3.30 × 2.28 mm courtyard adds 0.25 mm per side around the
union of copper and dry body. Courtyard, reference position and default
mask and paste openings are library choices. Check assembly clearances,
stencil, solder and RF performance for the actual process and board.
