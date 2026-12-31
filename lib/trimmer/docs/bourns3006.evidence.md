# Bourns 3006P

[3006 Trimpot](https://bourns.com/docs/Product-Datasheets/3006.pdf),
Rev. 11/26 (November 2026, day unspecified), 3 pages.
Supplied privately as `inputs/phase2/doc/bourns3006.pdf`, 445431 bytes,
SHA-256 `d7f42e479e6f77505c3913004deae4b265e6f4c945c97207da5f739a40c41793`.
Redistribution rights unestablished. See [capture and board process](README.md#long-side-adjust-trimmers).

## Order and operation

Page 1 specifies sealed multiturn cermet, 15 turns nominal, ±10%
standard track, ±100 ppm/°C, −55 to +125 °C. The 400 V limit and
750 mW at 70 °C (zero at 125 °C) apply together. Contact resistance
variation ≤ max(1%, 1 ohm), absolute minimum resistance ≤ max(1%, 2 ohms).
Clockwise adjustment as viewed into the screw moves 2 toward 3.
Wiper idles at the stops.

Page 1 How To Order gives P, -1 standard (no transparent housing),
three digits from page 2 Standard Resistance Table, no Z panel option,
LF 100% tin. Standard tube of 25. Page 3 is the disclaimer.
All orders below use `FP_Bourns_3006P`.

## Component side in mm

Page 1 Common Dimensions numbers 1, 2, 3 left to right with the screw
on the right. The P view shows the lead exits from underneath. Keep
X right and reverse paper Y to view from above (+Y down). With the
case centred, 3 is at X = 19.05/2 − 3.30 = 6.225. Subtract 12.70
for 1 and 5.08 for 2. Looking into the screw from +X, the right
edge of the end view is the −Y edge. The pair is 1.40 in from it,
so Y = −4.83/2 + 1.40 = −1.015 and the wiper is 2.54 farther in.

| Pin | Contact | X | Y |
|---|---|---:|---:|
| 1 | CCW | −6.475 | −1.015 |
| 2 | Wiper | 1.145 | 1.525 |
| 3 | CW | 6.225 | −1.015 |

Leads Ø0.51 ±0.03, length 5.33 ±0.89. General tolerance ±0.25.
Case 19.05 × 4.83 × 6.35. Screw extends 1.52, Ø2.36,
axis 4.70 ±0.38 above the seat, slot 0.64 wide × 0.79 deep.
Total nominal length 20.57 with two ±0.25 terms. With 3 registered,
outer X bounds are 6.225 + 3.05 − 19.30 = −10.025 to
6.225 + 3.55 + 1.77 = 11.545. Y bounds are −1.015 − 1.65 = −2.665
to −1.015 − 1.15 + 5.08 = 2.915. Reserve 24.5 × 8.5.

The generated envelope uses nominal plan, 6.60 maximum seated height,
0.76 end feet with the 0.38 minimum gap, square bounds on the above-board
lead stubs and a faceted screw on the end-view centreline. It omits slot
detail, tails below board and insertion float. Check actual tail and
tool clearances separately. No panel hardware is included.

## Order inventory

| CERN | MPN | Code | Ohms |
|---|---|---|---:|
| R10571 | 3006P-1-101LF | 101 | 100 |
| R10572 | 3006P-1-105LF | 105 | 1000000 |
| R10573 | 3006P-1-202LF | 202 | 2000 |
| R10574 | 3006P-1-500LF | 500 | 50 |
| R10575 | 3006P-1-503LF | 503 | 50000 |
