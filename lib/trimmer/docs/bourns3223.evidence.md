# Bourns 3223W

[3223, 3 mm SMD Trimpot trimming potentiometer](https://www.bourns.com/docs/product-datasheets/3223.pdf),
Rev. 06/24, three pages. Supplied `inputs/phase2/doc/bourns3223.pdf`,
SHA-256 `84c0b269d26e0f4954b253c79bce9ab0142f1f4085ef2643a3cd8822a3cfc72a`.
Private copy, redistribution rights unestablished.
[Capture, circuit, load checks and assembly limits](README.md).

## Electrical and mechanical limits

Page 1 gives sealed multiturn cermet, nominal 11 turns, ±20% standard,
±100 ppm/°C and −65 to +150 °C. Absolute minimum resistance is at most
the greater of 1% and 3 ohms. Contact resistance variation is at most
the greater of 3% and 3 ohms. The rating is 125 mW at 70 °C, zero at
150 °C, 200 V maximum. At 5 V across an unloaded track, 50 and 100 ohms
exceed rated power even at nominal. At 200 ohms the nominal loss equals
125 mW and the tolerance minimum of 160 ohms gives 156.25 mW.

## 3223W Top Adjust, page 1

The numbered face puts the pair on the right. Reflect the recommended
land sketch in X for this view, keeping pin 1 below 3. Dimensions in mm.

| Pad | Role | Centre X, Y | Width × height |
|---|---|---|---|
| 1 | CCW | +1.22, +1.395 | 1.55 × 0.89 |
| 2 | Wiper | −1.22, 0 | 1.27 × 1.27 |
| 3 | CW | +1.22, −1.395 | 1.55 × 0.89 |

Column spacing 2.44, land pitch 2.79. Lead pitch is 2.76, so the end lands
sit 0.015 farther out per side. Straight slot 0.38 wide by 0.30 deep,
tool H-92-1. The 2.31 horizontal screw dimension does not establish
both coordinates. Leave access normal to the populated face.

The profile shows folded-under terminals, 3.43 overall span, 3.18 case
width in the top view and 4.00 length. Use the W profile's **4.34**
seating height with general ±0.25, hence 4.09 to 4.59. The historical
CERN 4.16 lies within this interval but understates nominal and cannot
set clearance. The 3.96 case dimension excludes the seating structure.
The generated model fills the case above flat contacts of reference
thickness 0.13. Their nominal spans inward are 1.00 for the pair and
0.76 for the wiper, with widths 0.56 and 0.98. The 5.40 × 6.00 courtyard
covers centred maximum plan and copper with margin. Reference Y is −4.20.

## Ordering

Page 2, Standard Resistance Table and How To Order. W is top adjust,
-1 is standard IR reflow, E is embossed tape, 500 per 7-inch reel.

| ID | Exact MPN | Code | Ohms | Land |
|---|---|---|---:|---|
| R10587 | 3223W-1-101E | 101 | 100 | FP_Bourns_3223W |
| R10588 | 3223W-1-102E | 102 | 1000 | FP_Bourns_3223W |
| R10589 | 3223W-1-103E | 103 | 10000 | FP_Bourns_3223W |
| R10590 | 3223W-1-104E | 104 | 100000 | FP_Bourns_3223W |
| R10591 | 3223W-1-105E | 105 | 1000000 | FP_Bourns_3223W |
| R10592 | 3223W-1-201E | 201 | 200 | FP_Bourns_3223W |
| R10593 | 3223W-1-202E | 202 | 2000 | FP_Bourns_3223W |
| R10594 | 3223W-1-203E | 203 | 20000 | FP_Bourns_3223W |
| R10595 | 3223W-1-204E | 204 | 200000 | FP_Bourns_3223W |
| R10596 | 3223W-1-205E | 205 | 2000000 | FP_Bourns_3223W |
| R10597 | 3223W-1-500E | 500 | 50 | FP_Bourns_3223W |
| R10598 | 3223W-1-501E | 501 | 500 | FP_Bourns_3223W |
| R10599 | 3223W-1-502E | 502 | 5000 | FP_Bourns_3223W |
| R10600 | 3223W-1-503E | 503 | 50000 | FP_Bourns_3223W |
| R10601 | 3223W-1-504E | 504 | 500000 | FP_Bourns_3223W |
