# Analog Devices REF19x in R-8

The [ADI family datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/REF19xSeries.pdf) covers REF191ES, REF192FSZ, REF195FSZ, REF196GSZ and REF198FSZ.
See the [source manifest](README.md) for the private reading copies.
The combined PDF addition exceeds LIBRARY.md §2 condition 4 (50×).
Distribution and archive review remain open.

- [Rev. L](https://datasheet.octopart.com/REF195GSZ-Analog-Devices-datasheet-102640990.pdf), September 2011, 29 pages including the distributor appendix, SHA-256 `96ffdecc7742fedc4929962ba56fc774ae48b0e34dad738052dada90436b5676`.
- [Rev. J](https://media.digikey.com/pdf/Data%20Sheets/Analog%20Devices%20PDFs/REF19x.pdf), March 2008, 28 pages, SHA-256 `d9b6e23e6fe29503b6d8a23ba2cff29d11e023172a75184972fb4ef5dd713472`.

## Exact selection

Rev. L pp. 27-28 specify S-suffix SOIC_N (R-8), −40 to +85 °C for
each row below. Z denotes RoHS compliance (p. 28). Preserve REF191ES
as printed without inferring compliance. Rev. J p. 27 lists both
REF193GS and REF193GSZ. Rev. L p. 27 retains only REF193GSZ and
REF193GSZ-REEL in that family. Hold REF193GS pending exact confirmation.
No stock, discontinuation or interchangeability conclusion follows.

## Grade limits

Rev. L p. 1 Table 1 gives nominal output. The first electrical table
in each row gives initial limits at 25 °C, IOUT = 0 mA, at the stated
VS. The second gives temperature coefficient (typical / maximum in
ppm/°C) at no load over −40 to +85 °C at its own VS. The last column
is the no-load line-regulation test range over that temperature interval.
All voltages are in V.

| Part | Pages, tables | Nominal | Initial range @ VS | TC typ / max @ VS | Line test VS |
|---|---|---:|---|---|---|
| REF191ES | 4-5, 2-3 | 2.048 | 2.046–2.050 @ 3.3 | 2 / 5 @ 3.3 | 3.0–15 |
| REF192FSZ | 6-7, 5-6 | 2.500 | 2.495–2.505 @ 3.3 | 5 / 10 @ 3.3 | 3.0–15 |
| REF195FSZ | 11, 14-15 | 5.000 | 4.995–5.005 @ 5.10 | 5 / 10 @ 5.15 | 5.15–15 |
| REF196GSZ | 12-13, 17-18 | 3.300 | 3.290–3.310 @ 3.5 | 10 / 25 @ 3.5 | 3.50–15 |
| REF198FSZ | 14, 20-21 | 4.096 | 4.091–4.101 @ 5.0 | 5 / 10 @ 5.0 | 4.5–15 |

G-grade TC is guaranteed by characterization (Table 18 note 3).
Initial accuracy excludes solder shift (p. 21). Budget line, load,
temperature, assembly and aging separately. The REF195 line test
starts at 5.10 V at 25 °C. At 25 mA the full-temperature dropout rows
use VS of 3.6, 4.0, 6.3, 4.3 and 5.4 V respectively in table order.
Check headroom and dissipation (p. 20) at actual load. Rev. J pp. 4-5
used 3.15 V for REF191 at 2 mA. Rev. L pp. 3-5 give 3.0 V.
The 15 V rating follows the upper line test limit and p. 20.
The +18 V stress limit on p. 16 grants no operating margin.
Performance to +125 °C is typical only (p. 1).

## Pins and bypassing

Rev. L Fig. 1 (p. 1), Fig. 21 and Sleep Mode Operation (p. 20),
consistent with Rev. J pp. 1 and 20, give the following top view.

| Pad | Name | Board action |
|---|---|---|
| 1, 5 | TP1, TP5 | Factory trim points. Leave each isolated, including from each other. |
| 2 | VS | Supply input. |
| 3 | SLEEP | Active-low logic input. Low disables the output, which goes high impedance. |
| 4 | GND | Supply return and reference point. |
| 6 | OUTPUT | Reference driver. Check any external drive during sleep. |
| 7, 8 | NC7, NC8 | Keep each open. |

CoHDL allows omission of optional pins. It cannot enforce the wiring
ban on 1, 5, 7 and 8. Mark them `nc` and inspect the final nets.
SLEEP has an internal current pull-up to VS. A released open-drain or
open-collector driver can leave the pin externally open and high. ADI
recommends a direct tie to VS if unused. Observe VIL ≤ 0.8 V and
VIH ≥ 2.4 V under Tables 3, 6, 15, 18 and 21. The static output role
cannot simulate shutdown or authorize paralleled outputs.

Note 1 in each of those tables requires 1 µF from pin 6 to pin 4.
Fig. 21 shows tantalum. Parallel 0.1 µF ceramic for load transients.
For line transients ADI recommends 10 µF electrolytic in parallel
with 0.1 µF ceramic from pin 2 to pin 4. Verify effective capacitance.

## Land and envelope

Rev. L p. 26 Fig. 36 gives an MS-012-AA outline. All dimensions below
are mm. Turn Fig. 1 counterclockwise 90° to match Fig. 36. With x right
and y down, 1 through 4 run left to right at y = +2.475 and 5 through
8 return at y = −2.475. Pin 1 is (−1.905, +2.475). The pitch is 1.27
and the x positions are ±1.905 and ±0.635. The triangle sits left of 1.
No reflection, exposed pad or additional terminal is needed.

`soic::KICAD_SOIC_8_3_9X4_9MM_P1_27MM` uses the
[KiCad SOIC-8 land](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/819223b66f96508feaeaa305301b5e6bb5c1038b/Package_SO.pretty/SOIC-8_3.9x4.9mm_P1.27mm.kicad_mod)
(source SHA-256 `074ecb2092b24fa4b4b9cdd7c926fc587b0d7d6d21e7341e57935fd42d36894f`,
KiCad contributors, CC-BY-SA-4.0 with library exception). This is a
library process choice. ADI gives no PCB pattern here. SMD roundrects
1.95 × 0.60, radius 0.15, rotated 90°, have 0.67 pitch gap and
span 1.50–3.45 radially. Lead width 0.31–0.51 fits the straight pad
width across the tip range 2.90–3.10. Even the inward bound
2.90 − 1.27 = 1.63 lies over the land on the lead centreline.
The 5.4 × 7.4 courtyard clears the copper by 0.495 and 0.25 per
axis. Reference text is at (−3.4, 0). Check placement tolerance,
fillets, copper-following mask and paste with the assembler.

The shared generated body is 4.90 × 3.90, span 6.00, height 1.75.
Fig. 36 permits 4.80–5.00 × 3.80–4.00, span 5.80–6.20 and height
1.35–1.75. Plan dimensions match midpoints and height uses the upper
limit. Reserve the full tolerance envelope plus assembly clearance.
The shared model represents the clearance envelope. Its straight
0.23 mm leads lie within the ADI 0.17–0.25 mm range. They extend
0.055 mm above the bottom of the moulding for face contact, with
no attempt to reproduce the bends. In soic 0.4.6, the 0.165 mm
lead stopped 0.010 mm short. No copper or pin assignments changed.
