# Bourns 3059Y

[3059 Trimpot](https://www.bourns.com/data/global/pdfs/3059.pdf),
Rev. 07/25 (July 2025, day unspecified), 2 pages.
Supplied privately as `inputs/phase2/doc/bourns3059.pdf`, 364340 bytes,
SHA-256 `82266de20cd40cbb4315d15a8e1edd687fd06893c35e48e604c9f53198b241f7`.
Redistribution rights unestablished. See [capture and board process](README.md#long-side-adjust-trimmers).

## Order and operation

Page 1 specifies sealed multiturn cermet, effective travel 22 turns
nominal, ±100 ppm/°C, −55 to +150 °C. The 400 V limit and 1 W at
70 °C (zero at 150 °C) apply together. Contact resistance variation
≤ max(1%, 1 ohm), absolute minimum resistance ≤ max(1%, 2 ohms).
Clockwise adjustment from the screw end moves 2 toward 3. Wiper
idles at the stops.

Use **±10%** for every order below. The legacy ±1% description has
no selection evidence. A statement that tighter tolerances are available
does not establish one for these numbers. Do not substitute for an
application requiring ±1%. Historical SchLib and PcbLib checksums were
reported inconsistent in batch 023. Neither library supplies dimensions
or ratings here.

Page 1 Standard Resistance Table and How To Order give Y, -1 standard,
the three digits below, no panel suffix M and LF 100% tin. Standard
tube of 10. Code 254 is listed even though it is outside the bold group.
Page 2 is the disclaimer. All orders use `FP_Bourns_3059Y`.

## Component side in mm

Page 1 Y elevation numbers 1 to 3 left to right, screw at right.
Use the written dimensions, since spacing in the illustration is
schematic. Relative to case mid-length, X3 = 31.75/2 − 6.60 = 9.275.
Subtract 17.78 for 1 and 7.62 for 2. The underside shows the end
pair below the wiper. Keep X right and reverse paper Y for component
side (+Y down). Centre the 2.54 row spacing on the land origin.

| Pin | Contact | X | Y |
|---|---|---:|---:|
| 1 | CCW | −8.505 | −1.27 |
| 2 | Wiper | 1.655 | 1.27 |
| 3 | CW | 9.275 | −1.27 |

Y leads Ø0.71 ±0.03, length 12.70 ±0.79. Common Dimensions give
31.75 × 4.83 × (8.00 ±0.38), screw extension 1.47 ±0.56,
Ø2.92 ±0.38, slot 0.64 wide × 0.79 deep. General tolerance ±0.25.
The two Ø2.36 openings through the case are lateral mounting holes.
Keep them out of the PCB drill file. Verify side support, seat and
hardware separately.

With 3 registered, X bounds including screw are 9.275 + 6.35 − 32 =
−16.375 to 9.275 + 6.85 + 2.03 = 18.155. The Y end view repeats
row spacing without a sidewall datum. Both rows lie within the case,
so the far wall can reach at most 5.08 − (2.54 − 0.25) + 1.27 =
4.06 from the row midpoint on either side, allowing either row to
register. Reserve 38 × 10.5. Allow up to 8.38 case height before
assembly standoff. Obtain the transverse offset to the case before
placing a solid. Do not infer centring from the illustration.

## Order inventory

| CERN | MPN | Code | Ohms |
|---|---|---|---:|
| R10576 | 3059Y-1-101LF | 101 | 100 |
| R10577 | 3059Y-1-102LF | 102 | 1000 |
| R10578 | 3059Y-1-103LF | 103 | 10000 |
| R10579 | 3059Y-1-104LF | 104 | 100000 |
| R10580 | 3059Y-1-201LF | 201 | 200 |
| R10581 | 3059Y-1-202LF | 202 | 2000 |
| R10582 | 3059Y-1-203LF | 203 | 20000 |
| R10583 | 3059Y-1-204LF | 204 | 200000 |
| R10584 | 3059Y-1-254LF | 254 | 250000 |
| R10585 | 3059Y-1-501LF | 501 | 500 |
| R10586 | 3059Y-1-502LF | 502 | 5000 |
