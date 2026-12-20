# Same Sky UJ31-CH-3-MSMT-TR-67

[Same Sky data sheet](https://www.sameskydevices.com/product/resource/uj31-ch-3-msmt-tr-67.pdf)
revision 1.07, 2024-09-12, six pages. SHA-256
`58043f36e9c2a9ca2e43a83b314e593257cef4d424edc5874a0603b6c4e94d0c`.
Read pages 1–4 and 6 on 2026-12-18. See the
[source manifest](README.md#board-edge-receptacles) for
LIBRARY.md section 2 condition 3. The separate manufacturer
[CAD offering](https://www.sameskydevices.com/product/resource/3dmodel/uj31-ch-3-msmt-tr-67)
requires a terms decision. No model was downloaded or reused.

## Selection and circuit

Use only the mid-mount `-67` part. Page 1 limits the rated input
to 20 V DC. Check the separate current limits for individual
contacts and groups. Page 3 gives the shell and four corner pins
as ground. Wire SHIELD to ground. Join the two D+ pins and the
two D− pins by polarity. Keep CC1, CC2, the SBU contacts and all
SuperSpeed lanes distinct.

## Page 3 top view

In mm, with +X right, +Y toward the mating face, the origin lies
midway between the forward shell slots. The rear SMT row runs
from A1 at −2.75 to A12 at +2.75 on 0.50 pitch. The front of each
0.35 by 0.75 land is at Y = −5.65. The B row runs right to left
with B1 at +2.76 and B12 at −2.76.

| Left to right | X centres | Y | Finished plated opening | Land |
|---|---|---|---|---|
| B12, B1 | ±2.76 | −4.85 | 1.08 × 0.40 | 1.33 × 0.65 |
| B9, B7, B6, B4 | ±1.20, ±0.40 | −4.85 | Ø0.40 | Ø0.65 |
| B11, B10, B8, B5, B3, B2 | ±2.40, ±1.60, ±0.80 | −3.95 | Ø0.40 | Ø0.65 |
| SH1, SH2 | ±6.075 | 0 | 0.50 × 1.50 | 1.00 × 2.00 |
| SH3, SH4 | ±4.50 | −5.60 | 0.50 × 1.10 | 1.00 × 1.60 |

Both end slots are horizontal. All four shield slots are vertical.
At nominal size the narrow rings are 0.125, the smallest A-row
and B-row gaps are 0.15, and the closest B copper is 0.175
from the notch. Page 3 gives ±0.05 PCB tolerance. A 0.05 edge
shift alone leaves only 0.125. Also check plating, slot and pad
registration, mask webs, copper-to-edge capability and the
1:1 paste on the A lands. Review the thin-board soldering process.

## Routed recess and enclosure

Specify a nominal 0.60 PCB and lock the placement to the actual
closed DXF profile. Centre a 9.50 opening on the origin. Cut back
from the forward edge at Y = +1.25 to −3.45. The drawing shows a
relief projecting outward from each wall but gives no radius.
The review coupon uses R0.25 for illustration. The library checks
two small open regions at |X| = 4.79 through 4.83 and
Y = −3.35 through −3.25 to detect a missing relief. It also
checks rear and side support, clearance through the main opening
and stock under the rigid collar. These rectangles cannot confirm
the tool radius, contour tolerance or fit at process limits.
Confirm those dimensions before manufacturing.

The 4.02 ±0.10 overall dimension on page 2 covers the rigid
collar. At maximum height about the +0.30 axis it spans
−1.76 to +2.36. The nominal outer sleeve reaches −1.40.
The model includes the 9.65 body and rear SMT tips. Wings
stop at the tab axes. The contacts and [insert](README.md#type-c-model-dimensions)
are schematic. Check beyond the axes for material and below
the board for solder tails. Leave room for the separate OR-80
seal. Page 4 describes the case interface. Verify compression,
panel thickness, insertion and water ingress separately.
