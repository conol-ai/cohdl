# Bourns 3224G, J, W and X

[3224, 4 mm SMD Trimpot trimming potentiometer](https://bourns.com/docs/product-datasheets/3224.pdf),
Rev. 10/26, three pages. Supplied `inputs/phase2/doc/bourns3224.pdf`,
SHA-256 `db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931`.
Private copy, redistribution rights unestablished.
[Capture, circuit, load checks and assembly limits](README.md).

## Electrical and mechanical limits

Page 1 gives sealed multiturn cermet, nominal 12 turns, ±10% standard,
±100 ppm/°C and −65 to +150 °C. Absolute minimum resistance is at most
the greater of 1% and 2 ohms. Contact resistance variation is at most
the greater of 1% and 3 ohms. Power is 250 mW at 85 °C, zero at 150 °C,
300 V maximum. At 5 V across the unloaded track, nominal 10, 20 and
50 ohms dissipate 2.5, 1.25 and 0.5 W respectively. At 100 ohms the
nominal loss equals 250 mW and the 90 ohm tolerance limit gives 277.78 mW.

## Product Dimensions, page 1

Each land uses its own style sketch. Read the numbered top views for
polarity. G and J have the pair on the right. W and X have it on the
left, so reverse X from W's unnumbered land sketch. Pin 1 is the upper
member of the pair on all four. Columns and pitch are centre spacings.
All dimensions below are mm. Use the printed metric callouts, including
X's typical 1.9 width and W's 1.6 at all three positions.

| Style | Columns / pitch | 1 CCW centre | 2 Wiper centre | 3 CW centre | 1,3 size | 2 size |
|---|---|---|---|---|---|---|
| G | 5.2 / 2.3 | +2.6, −1.15 | −2.6, 0 | +2.6, +1.15 | 1.3 × 1.3 | 1.3 × 2.0 |
| J | 4.0 / 2.3 | +2, −1.15 | −2, 0 | +2, +1.15 | 2.0 × 1.3 | 2.0 × 2.0 |
| W | 2.9 / 2.5 | −1.45, −1.25 | +1.45, 0 | −1.45, +1.25 | 1.6 × 1.3 | 1.6 × 2.0 |
| X | 5.1 / 2.5 | −2.55, −1.25 | +2.55, 0 | −2.55, +1.25 | 1.9 × 1.3 | 1.9 × 2.0 |

Straight slot 0.6 wide by 0.5 deep, tool H-91. Only the G, J and W
drawings specify a 1.5 mm head diameter. Do not apply this dimension
to X, whose head diameter is unverified.
G and J need side access at the wiper end (−X in this frame). In their
end views the board is at left. Screw centres are 2.7 and 2.6 above the
seat respectively, 1.2 toward pin 3 from centre. W and X need access
normal to the populated face. W shows 2.6 from the left lead limit and
1.2 below centre. X shows the 1.2 offset but lacks a complete axis datum.
Allow for tolerances and the driver shaft before placing neighbours.

| Style | Adjustment / lead form | Case width | Overall span × length × seated height | Height max | Library courtyard |
|---|---|---:|---|---:|---|
| G | Side / gull-wing | 4.6 | 6.0 × 4.8 × 3.9 | 4.2 | 7.6 × 7.2 |
| J | Side / J-hook | 4.6 | 5.0 × 4.8 × 3.71 | 4.01 | 7.0 × 7.2 |
| W | Top / J-hook | 3.5 | 3.9 × 4.8 × 5.3 | 5.6 | 5.8 × 7.2 |
| X | Top / gull-wing | 3.5 | 5.7 × 4.8 × 5.3 | 5.6 | 8.0 × 7.2 |

General tolerance ±0.30. The courtyards cover centred maximum plan and
copper with margin. Reference Y is −4.8. The W and X 5.1 case lengths
along the vertical axis exclude the foot. Use 5.3 seated.

Model construction uses flat feet at z = 0. Widths across the pair leads
are 0.9 each on G/J and 0.8 each on W/X. Wiper width is 1.3. G uses
0.13 thickness and 0.5 typical toes. J uses 0.2 thickness and 1.0 end
and 1.14 wiper projections. W and X use 0.2 thickness and the 1.0
profile projection at **all three** leads. For G and X the simplified
gull-wing bends bridge the remaining 0.2 and 0.1 gaps respectively.
These filled model links overlap each adjoining plan by 0.1 and are
one lead thickness tall, a modelling choice only. No solder aperture
or lead tolerance follows from these solids.

## Ordering

Page 2, Standard Resistance Table and How To Order. The first letter is
style. -1 is standard IR reflow. Neither -2 wave solderable with treated
stainless steel shaft nor -FW5 shaft extension applies. Final E is embossed
tape on 7-inch reels, 500 pieces for J/G, 250 for W and 200 for X. A G
after the resistance code would instead select 13-inch packing.

| ID | Exact MPN | Code | Ohms | Land |
|---|---|---|---:|---|
| R10602 | 3224G-1-102E | 102 | 1000 | FP_Bourns_3224G |
| R10603 | 3224G-1-103E | 103 | 10000 | FP_Bourns_3224G |
| R10604 | 3224G-1-104E | 104 | 100000 | FP_Bourns_3224G |
| R10605 | 3224G-1-202E | 202 | 2000 | FP_Bourns_3224G |
| R10606 | 3224G-1-203E | 203 | 20000 | FP_Bourns_3224G |
| R10607 | 3224G-1-204E | 204 | 200000 | FP_Bourns_3224G |
| R10608 | 3224G-1-502E | 502 | 5000 | FP_Bourns_3224G |
| R10609 | 3224G-1-503E | 503 | 50000 | FP_Bourns_3224G |
| R10610 | 3224J-1-100E | 100 | 10 | FP_Bourns_3224J |
| R10611 | 3224J-1-104E | 104 | 100000 | FP_Bourns_3224J |
| R10612 | 3224W-1-101E | 101 | 100 | FP_Bourns_3224W |
| R10613 | 3224W-1-102E | 102 | 1000 | FP_Bourns_3224W |
| R10614 | 3224W-1-103E | 103 | 10000 | FP_Bourns_3224W |
| R10615 | 3224W-1-104E | 104 | 100000 | FP_Bourns_3224W |
| R10616 | 3224W-1-105E | 105 | 1000000 | FP_Bourns_3224W |
| R10617 | 3224W-1-201E | 201 | 200 | FP_Bourns_3224W |
| R10618 | 3224W-1-202E | 202 | 2000 | FP_Bourns_3224W |
| R10619 | 3224W-1-203E | 203 | 20000 | FP_Bourns_3224W |
| R10620 | 3224W-1-500E | 500 | 50 | FP_Bourns_3224W |
| R10621 | 3224W-1-501E | 501 | 500 | FP_Bourns_3224W |
| R10622 | 3224W-1-502E | 502 | 5000 | FP_Bourns_3224W |
| R10623 | 3224W-1-503E | 503 | 50000 | FP_Bourns_3224W |
| R10624 | 3224X-1-101E | 101 | 100 | FP_Bourns_3224X |
| R10625 | 3224X-1-102E | 102 | 1000 | FP_Bourns_3224X |
| R10626 | 3224X-1-103E | 103 | 10000 | FP_Bourns_3224X |
| R10627 | 3224X-1-104E | 104 | 100000 | FP_Bourns_3224X |
| R10628 | 3224X-1-200E | 200 | 20 | FP_Bourns_3224X |
| R10629 | 3224X-1-201E | 201 | 200 | FP_Bourns_3224X |
| R10630 | 3224X-1-202E | 202 | 2000 | FP_Bourns_3224X |
| R10631 | 3224X-1-203E | 203 | 20000 | FP_Bourns_3224X |
| R10632 | 3224X-1-501E | 501 | 500 | FP_Bourns_3224X |
| R10633 | 3224X-1-502E | 502 | 5000 | FP_Bourns_3224X |
| R10634 | 3224X-1-503E | 503 | 50000 | FP_Bourns_3224X |
