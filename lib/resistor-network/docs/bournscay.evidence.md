# Bourns CAT/CAY 16 Series — Chip Resistor Arrays

The supplied cache copy at `inputs/phase2/doc/bournscay.pdf` has six
pages and 701837 bytes. Page 3 identifies Rev. 02/23. The recorded
manufacturer URL and final URL are
<https://www.bourns.com/docs/product-datasheets/catcaya69e4f2c90e165f58a72ff000066632f.pdf>.

- PDF SHA-256 `b8cbbbebbc450b4c8d45370a888429e38bf918ff165dceb47d5ff3bb89564277` matches the receipt.
- Receipt `inputs/phase2/doc/bournscay.pdf.source.json`, SHA-256 `cd457419b1c1aac456d90880101f21f45477888c0019ef2cec89287d2e5a66a4`, reports HTTP 200 at 2026-12-24T12:35:02.202434Z.
- No independent download or authentication. Redistribution permission was not established. See the [private evidence exception](README.md).

The voltage review used `inputs/netguard/doc/bournscay.pdf` and
`inputs/netguard/doc/bournscay.pdf.source.json`. Both local hashes
match the records above.

## Order decoding and ratings

Page 1 gives convex CAY16, four isolated resistors (4) in one 1206
array with LF tin plating. F uses three significant digits here and J
two. The final digit of the numeric field counts trailing zeros. All
six values are E24 within the stated 10 ohm to 1 megohm range. These
are ordering-rule matches, without a stock or availability claim.

| CERN | MPN | Calculation in ohms per element | Tolerance | Derived D001 (mV) |
|---|---|---|---|---:|
| R10738 | CAY16-1002F4LF | 100 × 100 = 10000 | ±1% | 25000 |
| R10739 | CAY16-1501F4LF | 150 × 10 = 1500 | ±1% | 9682 |
| R10740 | CAY16-2201F4LF | 220 × 10 = 2200 | ±1% | 11726 |
| R10741 | CAY16-220J4LF | 22 × 1 = 22 | ±5% | 1172 |
| R10742 | CAY16-221J4LF | 22 × 10 = 220 | ±5% | 3708 |
| R10743 | CAY16-4700F4LF | 470 × 1 = 470 | ±1% | 5419 |

Page 1 limits each element to 62.5 mW and the package to 250 mW at
70 °C. Working voltage is capped at 50 V and overload at 100 V.
TCR is ±200 ppm/°C. Page 2 shows full power from −55 through 70 °C
then linear derating to zero at 125 °C. Check V²/R per branch and
the sum at the actual temperature and resistance extremes. For example,
5 V across a nominal 220 ohm branch dissipates 114 mW, already over
the element limit despite being below 50 V.

The D001 column is a library calculation at 70 °C. Take the integer
square root of 62500 µW times nominal ohms and cap at 50000 mV.
All six values are below the 40000 ohm crossover. Four branches at
62.5 mW consume the full 250 mW package allowance. A lightly loaded
neighbour does not raise the individual limit.

## Pin map and geometry

Page 2 shows R1 through R4 left to right, each between opposed
terminals. There are no pin numbers, common node or orientation mark.
Read the page 3 CAY16-F4, -J4 land from the component side with +y
down. The library numbers the lower row A1…A4 as 1…4 left to right
and the upper row B1…B4 as 8…5 left to right. Thus the four pairs
are 1–8, 2–7, 3–6 and 4–5. A bottom placement at zero rotation,
viewed through the board from above, puts 1 at lower right and
8 at upper right. The silk dot identifies the local pad 1.

Page 3 gives pitch p = 0.80 mm, land width b = 0.40…0.45,
inside gap a = 0.70…0.90 and outside span f = 2.40…2.80 mm.
Choose the midpoint of each range. The broken drawing's arrows
define the spans across both rows. The radial land length is
(f − a)/2 = 0.90 and the row offset (f + a)/4 = 0.85 mm.
Centres at x = −1.20, −0.40, 0.40, 1.20 mm put the 0.425 mm
wide lands under the convex terminals. At nominal dimensions the
page 2 contact depth F spans |y| = 0.50…0.80 within 0.40…1.30.
Outer terminations extend 0.70 mm in from |x| = 1.60, covering
the outer lands at |x| = 0.9875…1.4125. Inner widths are 0.50 mm.

Local process choices are rectangular SMD lands without holes, full
paste, 0.05 mm mask relief per edge (0.275 mm web), end strokes,
dot and reference at y = −2.45 mm. The centred 4.0 × 3.4 mm
courtyard clears the maximum 3.40 × 1.80 body by at least 0.30 mm
and copper by at least 0.40 mm. Confirm stencil, mask registration
and placement tolerances with the assembler. Page 4 warns about
bridging on misplacement. See the [seated model](../models/BOURNS_CAY16.step.md).
