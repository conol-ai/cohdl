# Vishay MKP1848C

Vishay Roederstein 26015, 09-Aug-2023, 19 pages. Private reading of `inputs/phase3/doc/yvh-mkp.pdf` with adjacent `.pdf.source.json` dated 2026-12-24 UTC. Manufacturer URL recorded in the supplied metadata. Redistribution rights have not been established. Keep the PDF out of the package. No CAD used.
Source <https://www.vishay.com/docs/26015/mkp1848cdclink.pdf> · SHA-256 `a5e1b850908b1390c0b3b1ce0c36191fee8da8d522703892b85bd4477b062d14`.

## Selection

Industrial wound metallized PP for DC link. Page 2 gives multiplier
5/6/7 = 100/1000/10000 nF times the next two digits, so 510 is 1 µF
and 710 is 100 µF. Voltage codes 12 and 50 give 1200 and 500 V DC
respectively. J means ±5%. K/P/Y select P1 of 27.5/37.5/52.5 mm.
Use the complete order row or replace the terminal star only as allowed
by that row. Code 2 selects two wires even on the JP* row that lists
a possible P2. Codes 4 and 5 select four wires with P2 of 10.2 and
20.3 respectively. Use the corresponding electrical columns.

RMS in A at 10 kHz, 85 °C, 15 K rise, tolerance ≤±5%. Typical ESR in
mΩ from 10 kHz to 100/70/50 kHz for K/P/Y. Loss column gives the
upper tan δ threshold in 10⁻⁴ at 10 kHz (p. 7 notes). SPQ in pieces,
pp. 8 and 11. No AC rating inferred.

| ID | MPN | Page | C | ±% | DC V | AC V | V/µs | Peak A | RMS / ESR / loss / SPQ | Land |
|---|---|---|---|---|---|---|---|---|---|---|
| R02645 | MKP1848C51012JK2 | 7 | 1uF | 5 | 1200 | - | 85 | 85 | 3 / 45 / 45 / 130 | `VISHAY_MKP1848C51012JK2` |
| R02646 | MKP1848C53012JK2 | 7 | 3uF | 5 | 1200 | - | 85 | 255 | 6 / 15 / 45 / 80 | `VISHAY_MKP1848C53012JK2` |
| R02647 | MKP1848C55012JK2 | 7 | 5uF | 5 | 1200 | - | 85 | 425 | 8 / 10 / 45 / 70 | `VISHAY_MKP1848C55012JK2` |
| R02648 | MKP1848C62550JP2 | 4 | 25uF | 5 | 500 | - | 20 | 500 | 9 / 8 / 210 / 91 | `VISHAY_MKP1848C62550JP2` |
| R02649 | MKP1848C62550JP4 | 4 | 25uF | 5 | 500 | - | 20 | 500 | 10 / 6 / 200 / 91 | `VISHAY_MKP1848C62550JP4` |
| R02650 | MKP1848C65050JP5 | 4 | 50uF | 5 | 500 | - | 20 | 1000 | 17 / 3 / 200 / 63 | `VISHAY_MKP1848C65050JP5` |
| R02651 | MKP1848C71050JY5 | 4 | 100uF | 5 | 500 | - | 10 | 1000 | 19 / 3 / 400 / 40 | `VISHAY_MKP1848C71050JY5` |


## Application limits

- Pages 1, 14–15. Use UNDC at 85 °C for D001. For 1200/500 V the
  UOPDC rows give 1440/600 at 70 °C and 850/350 at 105 °C. Keep a
  non-reversing waveform with continuous peak ≤UNDC even at 70 °C,
  respecting any lower hot limit. Peak-to-peak ripple ≤0.2 × UNDC
  (240/100 V). The 1.5 × UNDC, 10 s withstand test and time-limited
  surges give no continuous operating margin. No direct mains suppression.
  Consult Vishay before paralleling for proof and rating reductions.
- Enforce peak current, slope and the ambient RMS curve. At lower
  pulse voltage p. 15 allows slope scaling by UNDC/applied voltage.
  For other pulses require 2∫(dU/dt)²dt < UNDC × rated slope over
  the pulse. Check actual loss and temperature rise (I² ESR / thermal
  conductance), ≤15 K rise at rated temperature, case ≤105 °C.
  Lifetime figures are estimates. Verify the solder profile separately
  against the document referenced on p. 12, unavailable here.

## Mounting

- Page 2 shows the two wires on each short end electrically common
  on four-wire versions. Local numbering by row gives A = 1,3 and
  B = 2,4, first row at −P2/2 and second at +P2/2. Connect all four.
  Two wires use A = 1 and B = 2. Lead lengths marked 6 −1 for two
  and 6 −2 for four. Keep the seating pips on the PCB, fix by leads
  and clamp the body for shock and vibration (p. 11).
- Wire diameter K/P/Y = 0.8/1.0/1.2 ±10% (pp. 3, 8, 11). Pitch
  ±0.4 for K and ±0.5 otherwise on each axis. Two-wire holes leave
  0.62/0.70 for K/P versus required 0.55/0.65. Page 12 shows ØD
  1.5/1.7 for multiwire P/Y. This leaves 0.40/0.38 over maximum
  wire against √(0.5² + 0.5²) + 0.15 ≈ 0.857 required by our
  rigid-grid screen. **The four-wire lands deliberately use larger
  holes** leaving 0.90/0.88. Qualify insertion and solder volume
  before fabrication. No manufacturer approval of this change.
- Pages 4 and 7 give standard dimensions (note 5 on p. 7). The models
  use the nominal L × W from the order row and the maximum seated H.
- Two wires only. The “For 2 pins” section starts on p. 11 and includes
  the minimum dimensions on p. 12. Subtract (L,W,H) = (1,0.5,0.5)
  for K and (1,1,1) for P. For upper bounds add (0.5,0.5,0.1) for K
  and (0.7,0.7,0.5) for P. Reserve a further maximum wire diameter
  on each Y side for eccentricity.
- Four wires. The separate table on p. 12 adds (1.5,1.8) for P and
  (1.8,2) for Y to the nominal plan on p. 4 for maximum board space.
  Add 0.5 to the standard height on p. 4 for maximum seated height.
  All three lower bounds are unknown, including for JP4 despite its
  shared order row with JP2.

## Footprint audit in mm

| Land | L × W × H table | Upper bounds | P1 | P2 | Hole / pad | A–B gap | Courtyard |
|---|---|---|---|---|---|---|---|
| `VISHAY_MKP1848C51012JK2` | 32 × 11 × 21 | 32.5 × 11.5 × 21.1 | 27.5 | 0 | 1.5 / 2.5 | 25 | 34.5 × 15.26 |
| `VISHAY_MKP1848C53012JK2` | 32 × 18 × 28 | 32.5 × 18.5 × 28.1 | 27.5 | 0 | 1.5 / 2.5 | 25 | 34.5 × 22.26 |
| `VISHAY_MKP1848C55012JK2` | 32 × 20 × 35 | 32.5 × 20.5 × 35.1 | 27.5 | 0 | 1.5 / 2.5 | 25 | 34.5 × 24.26 |
| `VISHAY_MKP1848C62550JP2` | 42 × 21.5 × 38.5 | 42.7 × 22.2 × 39 | 37.5 | 0 | 1.8 / 2.8 | 34.7 | 44.7 × 26.4 |
| `VISHAY_MKP1848C62550JP4` | 42 × 21.5 × 38.5 | 43.5 × 23.3 × 39 | 37.5 | 10.2 | 2 / 3 | 34.5 | 45.5 × 25.3 |
| `VISHAY_MKP1848C65050JP5` | 42 × 30 × 45 | 43.5 × 31.8 × 45.5 | 37.5 | 20.3 | 2 / 3 | 34.5 | 45.5 × 33.8 |
| `VISHAY_MKP1848C71050JY5` | 57.5 × 35 × 50 | 59.3 × 37 × 50.5 | 52.5 | 20.3 | 2.2 / 3.2 | 49.3 | 61.3 × 39 |

Top view, +Y down. X = ±P1/2, A left, B right. P2 = 0 denotes a single
row at Y = 0. The dot marks pad 1 by library convention. No polarity or
outer foil assignment. All leads require soldered plated holes through
the stack, no paste. Round lands add 1 mm to the finished hole diameter.
The gap is nominal copper edge to edge across electrodes on the bare land.
It does not establish creepage, clearance, working voltage or isolation.
Check solder menisci, track and plane setbacks on every layer, adjacent
components, fasteners, pollution, material, altitude and surge requirements
for the actual assembly. No safety class or mains approval is claimed.

Library process assumptions for insertion screening, in mm

- Finished holes ±0.05, centre position within radius 0.05 of nominal.
  For straight parallel wires at a common midpoint, require hole minus
  maximum wire to cover the pitch error plus 0.15 (hole undersize and
  twice the radial positioning error). For four leads use the diagonal
  of the two pitch errors. This tests a rectangular grid only.
- Confirm skew, lead straightness, body offsets, solder fill, current
  capacity, mechanical retention and protrusion on physical samples.
  Do not force the wires. Trim as appropriate for the board and reserve
  space on the opposite side. The holes and lands need fabricator review.
- Courtyard adds 1 mm each side of the stated upper bounds plus any
  lateral eccentricity allowance specified above. Silk
  runs 0.5 mm inside this boundary with a break by pad 1. Generated
  boxes start at the seating plane and omit leads. Use the courtyard
  for plan clearance and review underside access separately.
