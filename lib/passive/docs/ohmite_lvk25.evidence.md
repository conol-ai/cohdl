# Ohmite LVK25 four-terminal current shunts

## Source and scope

Ohmite, *LVK Series, Four Terminal High Precision Current Sense*,
rev 7/20-1, three PDF pages (printed 12–14). The [LCSC mirror](https://datasheet.lcsc.com/datasheet/pdf/62864922e72d928bf0818c5c7931586e.pdf?productCode=C2479058)
was captured on 2026-12-28 at 09:53:49 UTC. The 557,342-byte file has
SHA-256 `013ef8bf6c2a25188bba1516c866a3bbc19931ef5306bbed7473b2c76d4284ec`.
All three rendered pages carry Ohmite branding and the ohmite.com footer.
The manufacturer field uses the printed name Ohmite. The sheet gives no
longer legal name. The mirror's product query identifies the download only.

No direct manufacturer PDF URL, authorization of the mirror, current revision
or redistribution rights were verified. Retain the evidence only under
LIBRARY.md §2 condition 3. Package files already exceed 27,288,503 bytes.
The maintainer still needs to review mirror provenance before release.
Line references below count the complete Poppler `pdftotext -layout` output
from line 1. Dimensions and column associations were checked on the renders.

## Order and rating checks

Page 12, lines 19–30, and page 14, lines 174–190. LVK + 25 selects
1224. R marks the decimal point in ohms, with three places as in the
printed LVK25R005FER example. D selects ±0.5% and F selects ±1%.
E denotes RoHS compliance and final R selects tape and reel
(1,000 per reel, p. 14, lines 149–155).

The linked Ohmite product pages are the source of the numeric catalog
fields reviewed offline from a 2026-12-28 extract. All four specify 2 W.
The last column is calculated for D001. Geometry and terminal finish
come from the series sheet.

| CERN ID | Ohmite order | Resistance | Tolerance | TCR (ppm/°C) | D001 screen (mV) |
|---|---|---:|---:|---:|---:|
| R10858 | [LVK25R003FER](https://www.ohmite.com/catalog/lvk-series/LVK25R003FER/) | 0.003 Ω | 1% | 200 | 77 |
| R10859 | [LVK25R005DER](https://www.ohmite.com/catalog/lvk-series/LVK25R005DER/) | 0.005 Ω | 0.5% | 100 | 100 |
| R10860 | [LVK25R005FER](https://www.ohmite.com/catalog/lvk-series/LVK25R005FER/) | 0.005 Ω | 1% | 100 | 100 |
| R10861 | [LVK25R010FER](https://www.ohmite.com/catalog/lvk-series/LVK25R010FER/) | 0.010 Ω | 1% | 100 | 141 |

The LVK25 summary on p. 12 lists only 1% and 0.25%. The general
characteristics on that page include 0.5% without identifying orders.
For R10859, the LVK25 column under 0.5% on p. 14 explicitly includes
0.005 Ω. That combination and the D code agree with the exact Ohmite
catalog entry and CERN row 1. This resolves the omission for this order
alone. The 1% column also includes 0.005 Ω and matches R10860 (row 3).
The two grades share a land but require separate devices and primary
orders. No alternate, supplier or stock claim.

The TCR bands for these orders are 0.002–0.004 Ω and 0.005–0.010 Ω.
Both 5 mΩ grades fall at the lower boundary of the 100 ppm/°C band.
Ohmite prints magnitudes. CERN records the same magnitudes with ± signs.
Page 12 specifies 100% matte tin terminals and an epoxy resin coating.
Page 13 gives the lead-free Sn-Ag-Cu reflow profile.

Page 12, lines 32–54 and derating plot. Rated 2 W at 70 °C ambient,
operating range −40 to +125 °C. Derate linearly from 100% at 70 °C
to zero at 125 °C. The 150 W and 200 A entries are overload limits.
Apply the smaller of sqrt(150 W / R) and 200 A for at most 10 ms
with at least 60 s between pulses. Check PCB heating separately.

Following the passive WSL convention, floor sqrt(2000 × nominal mΩ)
to whole mV for voltage_rating. The sheet gives no independent working
voltage ceiling. D001 compares individual annotated nets, so common
mode can trip it. Verify differential drop, resistance extremes and
derated power separately. No differential or Kelvin routing check is implied.

## Top view and connections

Pages 12–13, lines 3–12 and 105–134. Read the LVK25 body with the
short L axis horizontal and the split electrodes on the left and right.
The LVK25 note puts current along the short axis. The schematic pairs
one V and one I at each end. Select the illustrated V above I orientation.
Turn this body view 90° counterclockwise into the board view, x right,
y down, origin at body centre. The right end becomes the upper row,
and the upper contacts become the left column. This preserves the
short current path. Applying the horizontal family's V-over-I labels
directly to the wide land drawing would send current along the long axis.

| Ohmite body view | Board position (mm) | Pin and pad | Connection |
|---|---|---|---|
| lower right | (+2.15, −1.80) | I1 | current, end 1 |
| upper right | (−2.15, −1.80) | V1 | sense, end 1 |
| lower left | (+2.15, +1.80) | I2 | current, end 2 |
| upper left | (−2.15, +1.80) | V2 | sense, end 2 |

The sheet permits 180° component rotation. It assigns neither end
numbers nor a fixed ground or polarity. The indices match the CERN
symbol (lines 696–767) and footprint (lines 533–556). For positive
current entering I1 and leaving I2, measure V1 minus V2. In a low-side
connection returning via I2, take the low sense lead independently from
V2. Never merge those pads or their traces. Reversing just the voltage
leads reverses the measurement. All four pins are required and passive.
KelvinResistor supplies the R prefix without the two-pin A/B contract.

## Dimensions and board details

Page 13, LVK25 row, millimetres. L = 3.2, W = 6.4, t = 0.5,
electrode a = 0.4 and b = 2.7, each ±0.2. In board axes the maximum
body is 6.6 × 3.4 × 0.7. CERN height is the upper limit.
For the land pattern use g × d = 3.30 × 1.40 with gaps f = 1.00
and e = 2.20. Half pitches are (g + f)/2 = 2.15 and (d + e)/2 = 1.80.
The positive quadrant copper spans x = 0.50…3.80 and y = 1.10…2.50.
The corresponding nominal electrode spans x = 0.50…3.20 and
y = 1.20…1.60. Even at minimum W and maximum b the split leaves
6.2 − 2 × 2.9 = 0.4 between electrodes. Verify placement and solder
margins in production. The other quadrants follow by symmetry.

Four rectangular SMD lands use matching paste and mask openings.
CERN's 1.40 × 3.30 lands at 90° give the same copper. The 7.60 × 5.00
copper envelope covers the maximum body. Add 0.25 on each edge for
an 8.10 × 5.50 courtyard. A board identification dot at (3.70, −0.55)
indicates I1 without assigning component polarity. Including half the
0.10 stroke, the 0.20 radius leaves 0.30 to copper and 0.15 to the
maximum body. Place the reference at (0, −3.75). Check stencil,
clearances, thermal design and assembly orientation before fabrication.

CERN cross-checks only, SHA-256 in the order used for this review.

| Input | SHA-256 |
|---|---|
| d.tsv, lines 2–5 | `e93c0dc7ca418352d80b39d161179d6c0a297dc64791ad35c52dc7a449481282` |
| d.json, rows 2326, 1, 3, 2135 | `2b7ca02cc30a8fda2894911d2b3a81b19002a1514fba1c51ba2f4e9baac9327c` |
| Resistors.kicad_sym | `e929ffaaeb071731541f2498fadd3ea9a9e2cc93467103e1531faa1c3b88fdde` |
| RES_OHMITE_LVK25.kicad_mod | `1a2a2355d25bf2064ac22d6ffd99f3f828f5720ec5bbc103f5227b6be21e133e` |
