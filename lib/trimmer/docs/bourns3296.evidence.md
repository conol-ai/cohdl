# Bourns 3296P, W, X, Y and Z

[3296, 3/8 inch Square Trimpot](https://www.bourns.com/PDFs/3296.pdf),
Rev. 02/26 (February 2026, day unspecified), three pages. Supplied
`inputs/phase2/doc/bourns3296.pdf`, 577873 bytes, SHA-256
`bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7`.
Private copy, redistribution rights unestablished.
[Capture, insertion budget and load checks](README.md#through-hole-multiturn-trimmers).

## Ratings and orders

Page 1 gives sealed multiturn cermet, 25 turns nominal, 10 ohms to
2 megohms, ±10% standard, ±100 ppm/°C and −55 to +125 °C. Track rating
500 mW at 70 °C, zero at 125 °C, 300 V maximum. Contact resistance
variation ≤ max(1%, 3 ohms), absolute minimum resistance ≤ max(1%, 2 ohms).
At 5 V the 10 ohm order at −10% would dissipate 2.78 W unloaded.

Page 1 Standard Resistance Table and How To Order give the codes below,
-1 standard product, blank pack for tube (50 pieces), LF for 100% tin.
Page 2 confirms side X and top W. Its taped product drawings and
lead tolerances do not define these tube orders.

## Component side, mm

Page 1 pin-end views have 1 below 3. Turn them over and orient 1 left.
A displacement right on paper becomes −Y, down becomes −X. Use wiper
X and the midpoint between rows as origin (on the row for W and X).
Pitch and any row separation are 2.54, general tolerance ±0.25.
Common round leads Ø0.51 ±0.03, length 6.40 ±1.32.

| Style | 1 (CCW) | 2 (wiper) | 3 (CW) | Driver approach | Reservation |
|---|---|---|---|---|---|
| P | −2.54, −1.27 | 0, +1.27 | +2.54, −1.27 | Side from +Y near 1 | 18 × 18 |
| W | −2.54, 0 | 0, 0 | +2.54, 0 | Top near 1 | 18 × 8 |
| X | −2.54, 0 | 0, 0 | +2.54, 0 | Side from +X near 3 | 21 × 8 |
| Y | −2.54, +1.27 | 0, −1.27 | +2.54, +1.27 | Top near 1 | 18 × 8 |
| Z | −2.54, +1.27 | 0, −1.27 | +2.54, +1.27 | Side from +X near 3 | 21 × 8 |

Common dimensions give 9.53 across the ends, 10.03 along the tall
case including feet, thickness 4.83 ±0.13 and screw projection 1.52.
Allow up to 10.28 upright before the screw, 12.05 including the top
screw on W/Y. For P the case thickness reaches 4.96. Check actual
seating, hardware and driver clearance separately.

P's end row is 5.23 from the rear, toward the right of its drawing.
Using the end row at −1.27, the rear can reach −6.75 and the screw
can reach +5.80 (−1.27 + 10.28 − 4.98 + 1.77). W/X put the line
2.41 from the adjacent face (maximum opposite reach 4.96 − 2.16 =
2.80). Y/Z put the ends 1.14 from the adjacent face (maximum reach
+2.66, opposite reach 4.96 − 0.89 − 1.27 = 2.80).

Along X no witness fixes an end pin to the case edge. The apparent
centering is insufficient to place a solid. Bound either side using
the opposite end inside the case, giving 9.78 − 2.29 = 7.49 from
the wiper. Add up to 1.77 on the screw side of X/Z. The reservations
allow for both extremes. All five models await registration along X.

## Order inventory

| CERN | MPN | Code | Ohms | Land |
|---|---|---|---:|---|
| R10659 | 3296P-1-203LF | 203 | 20000 | FP_Bourns_3296P |
| R10660 | 3296W-1-103LF | 103 | 10000 | FP_Bourns_3296W |
| R10661 | 3296X-1-503LF | 503 | 50000 | FP_Bourns_3296X |
| R10662 | 3296Y-1-100LF | 100 | 10 | FP_Bourns_3296Y |
| R10663 | 3296Y-1-101LF | 101 | 100 | FP_Bourns_3296Y |
| R10664 | 3296Y-1-102LF | 102 | 1000 | FP_Bourns_3296Y |
| R10665 | 3296Y-1-103LF | 103 | 10000 | FP_Bourns_3296Y |
| R10666 | 3296Y-1-104LF | 104 | 100000 | FP_Bourns_3296Y |
| R10667 | 3296Y-1-105LF | 105 | 1000000 | FP_Bourns_3296Y |
| R10668 | 3296Y-1-201LF | 201 | 200 | FP_Bourns_3296Y |
| R10669 | 3296Y-1-202LF | 202 | 2000 | FP_Bourns_3296Y |
| R10670 | 3296Y-1-203LF | 203 | 20000 | FP_Bourns_3296Y |
| R10671 | 3296Y-1-204LF | 204 | 200000 | FP_Bourns_3296Y |
| R10673 | 3296Y-1-501LF | 501 | 500 | FP_Bourns_3296Y |
| R10674 | 3296Y-1-502LF | 502 | 5000 | FP_Bourns_3296Y |
| R10675 | 3296Y-1-503LF | 503 | 50000 | FP_Bourns_3296Y |
| R10676 | 3296Y-1-504LF | 504 | 500000 | FP_Bourns_3296Y |
| R10677 | 3296Z-1-101LF | 101 | 100 | FP_Bourns_3296Z |
| R10678 | 3296Z-1-102LF | 102 | 1000 | FP_Bourns_3296Z |
| R10679 | 3296Z-1-103LF | 103 | 10000 | FP_Bourns_3296Z |
| R10680 | 3296Z-1-104LF | 104 | 100000 | FP_Bourns_3296Z |
| R10681 | 3296Z-1-105LF | 105 | 1000000 | FP_Bourns_3296Z |
| R10682 | 3296Z-1-201LF | 201 | 200 | FP_Bourns_3296Z |
| R10683 | 3296Z-1-202LF | 202 | 2000 | FP_Bourns_3296Z |
| R10684 | 3296Z-1-203LF | 203 | 20000 | FP_Bourns_3296Z |
| R10685 | 3296Z-1-204LF | 204 | 200000 | FP_Bourns_3296Z |
| R10686 | 3296Z-1-501LF | 501 | 500 | FP_Bourns_3296Z |
| R10687 | 3296Z-1-502LF | 502 | 5000 | FP_Bourns_3296Z |
| R10688 | 3296Z-1-503LF | 503 | 50000 | FP_Bourns_3296Z |
| R10689 | 3296Z-1-504LF | 504 | 500000 | FP_Bourns_3296Z |
