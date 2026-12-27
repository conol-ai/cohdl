# KEMET R60

KEMET F3103_R60, 2025-11-18, 26 pages. Private reading of `inputs/phase3/doc/kem-r60.pdf` with adjacent `.pdf.source.json` dated 2026-12-24 UTC. Manufacturer URL recorded in the supplied metadata. Redistribution rights have not been established. Keep the PDF out of the package. No CAD used.
Source <https://content.kemet.com/datasheets/KEM_F3103_R60.pdf> · SHA-256 `832395ca5cb91447279046134df2d650f53fc2513811594811dd753f34a53c5c`.

## Selection

Metallized PET, tinned radial wires (pp. 1, 4). Read the customer column
of Table 1A (stacked, p. 10) or 1B (wound, pp. 11–13). The first
capacitance digit counts trailing zeros after the other three in pF.
For example 5150 = 150 × 10⁵ pF = 15 µF. D/E/G select 63/100/160 V.
Insert packaging at (1), retain the following internal code, then insert
J (5%) or K (10%) at (2). The 100 µF internal 00 row has (3), K or M only.
The 22 µF internal 40 and 47 µF internal 50 rows have distinct dimensions
from the other cases at those values.

Check pp. 2 and 23 together. Code 50 gives 25 +2/−1 mm long leads,
AA gives 4 +2/−0 mm short leads. Bag at 10, 15 and 22.5 mm, tray at
27.5 and 37.5 mm. The stacked 10 mm exclusion concerns packaging 40.
The EF order uses 50. Quantities describe the sheet, without a stock claim.

| ID | MPN | Page | C | ±% | DC V | AC V | V/µs | k0 | Pack / internal / pcs | Land |
|---|---|---|---|---|---|---|---|---|---|---|
| R02169 | R60DN51505030J | 11 | 15uF | 5 | 63 | 40 | 1.5 | 189 | 50 / 30 / 250 | `KEMET_R60_L265_W110_H200` |
| R02170 | R60DN51505030K | 11 | 15uF | 10 | 63 | 40 | 1.5 | 189 | 50 / 30 / 250 | `KEMET_R60_L265_W110_H200` |
| R02171 | R60DR52205040J | 11 | 22uF | 5 | 63 | 40 | 1 | 126 | 50 / 40 / 336 | `KEMET_R60_L320_W110_H200` |
| R02172 | R60DR54705050K | 11 | 47uF | 10 | 63 | 40 | 1 | 126 | 50 / 50 / 112 | `KEMET_R60_L320_W220_H370` |
| R02173 | R60EF4100506AJ | 10 | 1uF | 5 | 100 | 63 | 75 | 15000 | 50 / 6A / 1500 | `KEMET_R60_L130_W50_H110` |
| R02174 | R60EI4220AA30J | 12 | 2.2uF | 5 | 100 | 63 | 3 | 600 | AA / 30 / 1000 | `KEMET_R60_L180_W85_H145` |
| R02175 | R60EW61005000K | 12 | 100uF | 10 | 100 | 63 | 1 | 200 | 50 / 00 / 84 | `KEMET_R60_L415_W200_H400` |
| R02176 | R60GR5330AA00K | 13 | 33uF | 10 | 160 | 90 | 3 | 960 | AA / 00 / 352 | `KEMET_R60_L320_W140_H280` |


## Use and dimensions

- At 1 kHz and 20 ±1 °C for capacitance. Rated temperature 85 °C,
  operating range −55 to 105 °C. Above 85 °C reduce both DC and AC by
  1.25% of rating per K (75% at 105 °C). The 125 °C exception is limited
  to 1,000 h. The 1.6 × VR, 2 s test gives no working margin (p. 4).
- Enforce both pulse limits (k0 in V²/µs). Only for Vpp below VR does
  p. 4 permit scaling slope by VR/Vpp. Check actual frequency, voltage,
  current and heating together. The sinusoidal plots on pp. 6–9 require
  Th ≤40 °C. Use the hotter of ambient and contact for Th (p. 5).
  Do not extrapolate missing curves. No across-line use. The p. 1 AEC
  statement stops at 22.5 mm. Follow pp. 17–18 for wave soldering,
  avoid reflow and cool before a second cycle.
- Drawing p. 3, S = P1 ±0.4. F = 0.60 at 10, 1.00 at 37.5 and 0.80
  otherwise here, each ±0.05. The selected holes leave 0.60 over
  worst wire against 0.55 required. T is width. Below 27.5 subtract
  0.5 for all case minima, otherwise subtract 0.7. Upper deviations
  are H +0.1, T +0.2 (+0.3 at 37.5), L +0.3 except +0.2 at 10 and
  +0.5 for the selected 15 mm case. Models use nominal plan and upper H.

## Footprint audit in mm

| Land | L × W × H table | Upper bounds | P1 | P2 | Hole / pad | A–B gap | Courtyard |
|---|---|---|---|---|---|---|---|
| `KEMET_R60_L265_W110_H200` | 26.5 × 11 × 20 | 26.8 × 11.2 × 20.1 | 22.5 | 0 | 1.45 / 2.45 | 20.05 | 28.8 × 13.2 |
| `KEMET_R60_L320_W110_H200` | 32 × 11 × 20 | 32.3 × 11.2 × 20.1 | 27.5 | 0 | 1.45 / 2.45 | 25.05 | 34.3 × 13.2 |
| `KEMET_R60_L320_W220_H370` | 32 × 22 × 37 | 32.3 × 22.2 × 37.1 | 27.5 | 0 | 1.45 / 2.45 | 25.05 | 34.3 × 24.2 |
| `KEMET_R60_L130_W50_H110` | 13 × 5 × 11 | 13.2 × 5.2 × 11.1 | 10 | 0 | 1.25 / 2.25 | 7.75 | 15.2 × 7.2 |
| `KEMET_R60_L180_W85_H145` | 18 × 8.5 × 14.5 | 18.5 × 8.7 × 14.6 | 15 | 0 | 1.45 / 2.45 | 12.55 | 20.5 × 10.7 |
| `KEMET_R60_L415_W200_H400` | 41.5 × 20 × 40 | 41.8 × 20.3 × 40.1 | 37.5 | 0 | 1.65 / 2.65 | 34.85 | 43.8 × 22.3 |
| `KEMET_R60_L320_W140_H280` | 32 × 14 × 28 | 32.3 × 14.2 × 28.1 | 27.5 | 0 | 1.45 / 2.45 | 25.05 | 34.3 × 16.2 |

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
