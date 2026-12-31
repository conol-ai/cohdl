# Texas Instruments SN65LVDS1D and SN65LVDS2D

SN65LVDS1D and SN65LVDS2D | <https://www.ti.com/lit/ds/symlink/sn65lvds1.pdf>
SLLS373M (March 2024), 44 pages, addendum 2026-12-22. Supplied file
`inputs/phase3/doc/ti-sn65lvds1.pdf` with adjacent
`ti-sn65lvds1.pdf.source.json` dated 2026-12-24.
Measured SHA-256 `9d045ddafb5f3e5e28b5ba46f2d8c00b6911fd04cc7b0a2110bee27236aa9aca` matches the supplied digest.
The URL is from that metadata. No independent download or authentication.
TI restricts reproduction and display on PDF p. 44. Redistribution
rights are unestablished (LIBRARY.md section 2, condition 1).
No binary or upstream CAD is included. Page numbers below count PDF pages.

## R01712 and R01715

The order table on p. 33 and tube data on p. 37 specify D, SOIC-8
(75 per tube). The two circuits have different power and signal pads.
Use the D top views and D columns on pp. 3–4. Check polarity with
the function tables on p. 18.

| Order | Pads 1 through 8 | Function |
|---|---|---|
| SN65LVDS1D | VCC D NC GND NC NC Y Z | High D produces high Y and low Z |
| SN65LVDS2D | B A NC NC GND NC R VCC | A minus B ≥100 mV gives high R, ≤−100 mV gives low R |

Table 5-2 uses the word “output” in the A/B descriptions. Its I/O
column, receiver symbol, operating limits and truth table establish
both as inputs. Only the LVDT option includes the 110 ohm resistor.
Provide line termination as appropriate. The three passive NC pads on
each order must stay open. All signal and supply pins require a net
or explicit disposition. Page 4 gives 2.4–3.6 V supply (4 V stress
limit), differential input magnitude 0.1–0.6 V and receiver input
range 0 to VCC minus 0.8 V. Check these limits separately from D001.

## Shared land

Pages 41–43 show D0008A, 4214825/C (February 2019). Turn the top
view counterclockwise 90 degrees, mapping (right, down) to (down,
−right). In `soic::TI_D0008A_4214825C` the first four pads run right
from (−1.905, 2.7051) mm, the rest return above. Controlling inches
times 25.4 give pitch 1.27, row span 5.4102, lands 1.5494 by 0.6096
and radius 0.0508 mm. No EP or holes. Maximum height 0.069 inch
(1.7526 mm). Shared geometry and process defaults remain unchanged.
Review mask and stencil against pp. 42–43 before fabrication.
The shared generator records unknown individual heights for both orders.
