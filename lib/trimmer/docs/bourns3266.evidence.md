# Bourns 3266P and 3266W

[3266, 1/4 inch Square Trimpot](https://www.bourns.com/data/global/PDFs/3266.pdf),
Rev. 07/24 (July 2024, day unspecified), three pages. Supplied
`inputs/phase2/doc/bourns3266.pdf`, 172868 bytes, SHA-256
`67f55d64639f7ed4f3a321a583c45bfe6fd62a1074eb050fb60a79254d27631e`.
Private copy, redistribution rights unestablished.
[Capture, insertion budget and load checks](README.md#through-hole-multiturn-trimmers).

## Ratings and orders

Page 1 gives sealed multiturn cermet, 12 turns nominal, 10 ohms to
1 megohm, ±10% standard, ±100 ppm/°C and −55 to +125 °C. Track rating
250 mW at 70 °C, zero at 125 °C, 300 V maximum. Contact resistance
variation ≤ max(3%, 3 ohms), absolute minimum resistance ≤ max(1%, 2 ohms).
At 5 V even an unloaded 100 ohm track at −10% dissipates 278 mW.
For 10 ohms at −10% the loss is 2.78 W.

Page 2 Standard Resistance Table and How To Order give the codes below,
style from p. 1, -1 standard product, blank pack for tube and LF for
100% tin plating. The reel and ammo options on p. 2 concern Y and Z.
Page 1 lists 50 per tube.

## Component side, mm

Read p. 1 Product Dimensions with the 1, 2, 3 elevation left to right.
Reflect the underside about its horizontal axis to keep 1 left. Use
the midpoint of the two rows at the wiper X as origin. Pitch in X
and row separation are both 2.54, with ±0.25 explicit on P and the
general ±0.25 where unspecified. Common round leads Ø0.46 ±0.03,
length 4.88 ±0.51. The 0.46 standoff callout is separate.

- P lies down. In the underside view the lone wiper is toward the
  protruding adjuster. It lands at (0, +1.27), with 1 and 3 at
  (−2.54, −1.27) and (+2.54, −1.27). Approach from +Y near 1.
  The depth is 6.78 ±0.51, wiper setback 0.76 ±0.25 and case thickness
  4.50 ±0.38 (upper 4.88). Confirm seating stack and screw reach.
- W stands up. The lone wiper in the lower row of the underside
  lands at (0, −1.27), with 1 and 3 at (−2.54, +1.27) and
  (+2.54, +1.27). Approach from above near 1. Body plan 6.71 ±0.38
  by 4.50 ±0.38, end row 1.02 from the adjacent edge. The
  7.24 ±0.51 dimension runs to the case top (upper 7.75), below
  the adjuster.

The screw diameter 1.78 and slot 0.51 wide by 0.64 deep cannot supply
the missing projection. The 1.02 projection on other styles lacks the
common-dimension mark. Both bodies await this dimension. Neither case
limit is clearance for a tool. Library reservations are 12 × 16 for P
and 12 × 8 for W. In X even a 7.09 wide case with one end terminal
against its edge and 2.29 minimum pitch can reach 4.80 from the wiper.
In Y the P rear can reach 7.29 − 0.51 − 1.27 = 5.51 from the origin.
The +8 boundary leaves room beyond the front face at up to +2.28,
subject to a screw and access check. W's front reaches +2.54 and
its rear can reach −2.84 using the end row as datum.

## Order inventory

| CERN | MPN | Code | Ohms | Land |
|---|---|---|---:|---|
| R10635 | 3266P-1-101LF | 101 | 100 | FP_Bourns_3266P |
| R10636 | 3266P-1-104LF | 104 | 100000 | FP_Bourns_3266P |
| R10637 | 3266W-1-100LF | 100 | 10 | FP_Bourns_3266W |
| R10638 | 3266W-1-101LF | 101 | 100 | FP_Bourns_3266W |
| R10639 | 3266W-1-102LF | 102 | 1000 | FP_Bourns_3266W |
| R10640 | 3266W-1-103LF | 103 | 10000 | FP_Bourns_3266W |
| R10641 | 3266W-1-104LF | 104 | 100000 | FP_Bourns_3266W |
| R10642 | 3266W-1-105LF | 105 | 1000000 | FP_Bourns_3266W |
| R10644 | 3266W-1-201LF | 201 | 200 | FP_Bourns_3266W |
| R10645 | 3266W-1-202LF | 202 | 2000 | FP_Bourns_3266W |
| R10646 | 3266W-1-203LF | 203 | 20000 | FP_Bourns_3266W |
| R10647 | 3266W-1-204LF | 204 | 200000 | FP_Bourns_3266W |
| R10649 | 3266W-1-501LF | 501 | 500 | FP_Bourns_3266W |
| R10650 | 3266W-1-502LF | 502 | 5000 | FP_Bourns_3266W |
| R10651 | 3266W-1-503LF | 503 | 50000 | FP_Bourns_3266W |
| R10652 | 3266W-1-504LF | 504 | 500000 | FP_Bourns_3266W |
