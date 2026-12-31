# Bourns 4800P evidence

The source is a supplied cache copy of *4800P Series – Thick Film Surface
Mounted Medium Body*, Rev. 04/24 on page 2, four pages. The official URL
and reported final URL are <https://www.bourns.com/docs/Product-Datasheets/4800P.pdf>.
No live retrieval or independent authentication was performed.

The voltage review used `inputs/netguard/doc/bourns4800p.pdf` and
`inputs/netguard/doc/bourns4800p.pdf.source.json`. Both local hashes
match the records below.

- Local input `inputs/doc/bourns4800p.pdf`, 524484 bytes, PDF 1.6.
- SHA-256 `29c1f6d68c0959dfaa567906c2dfd3660bccacbb95142c191ae3dcf961864975` matches the cache receipt.
- Receipt `inputs/doc/bourns4800p.pdf.source.json`, SHA-256 `f1fd89e4252ad94e5f95ba7d2771dc98805813e45a6d29f57881b9f3e481fa0d`, records HTTP 200 at 2026-12-24T11:53:12.275387Z. Project intake 2026-12-26 UTC.
- Page 4 contains a legal disclaimer. No redistribution grant was established. The [shipping exception](README.md) keeps the PDF out of this package.

## Electrical and ordering checks

Page 1, How to Order, and page 3, Surface Mount Ordering Guide, give
48 (SOM), 16 leads, P, tape and reel codes 1 and 2. The tube codes
are different. In each [listed MPN](../README.md), the first two code
digits times ten to the third digit give ohms. Every pair of code and
value appears in the page 2 popular values table for circuits 1, 4 and 2.
The table and ordering rules establish the part descriptions, without
claiming stock or current orderability.

Page 2 shows the 4816P directly. Circuit 1 connects 1–16, 2–15, 3–14,
4–13, 5–12, 6–11, 7–10 and 8–9 through separate resistors. Circuit 4
uses adjacent pairs and has no entries here. Circuit 2 has one direct
wire from 16 to the bus. Pins 1 through 15 each reach it through their
own resistor, including the vertical branch below the junction at 16.
The dot on the case identifies pin 1 for both.

All listed values are in the 50 ohm to 2.2 megohm band with blank
tolerance (±2%). LF is the RoHS termination option here. The F in LF
does not select ±1%. The blank termination of 4816P-1-221 is tin/lead
plated. Page 2 rates an element at 160 mW (1) or 80 mW (2) at 70 °C.
Page 1 gives the 4816P package limit of 1.28 W at 70 °C and 50 V maximum
operating voltage. The dielectric withstand figure of 200 VRMS is a
test rating. Both power curves fall to zero at 125 °C.

For the [inventory](../README.md#4816p-inventory), derive the grounded
branch check in mV by taking the integer square root of nominal ohms
times 160000 µW (1) or 80000 µW (2), capped at 50000 mV. This library
calculation reaches the ceiling at 15625 or 31250 ohms respectively.
At full element ratings, eight isolated branches total 1.28 W and
fifteen bussed branches total 1.20 W. The remaining 80 mW in circuit 2
does not increase any branch rating. With all fifteen 100 ohm branches
at 2828 mV relative to pin 16 in the same direction, nominal return
current is 15 × 28.28 mA = 424.2 mA. Verify common lead capability and
thermal margins separately before using such a load.

## Recommended land and coordinates

Page 1 uses metric dimensions. The top marking view has pin 1 at
lower left along the horizontal bank. Turn the view clockwise 90°
to match the printed land, with pin 1 upper left and board +y down.
The family graphic numbers ten pads per bank for 20 pins. Use the
SOM-16 dimension and eight per bank, recentered. Looking through the
board after a bottom flip about y, 1 is upper right, 16 upper left,
8 lower right and 9 lower left at zero rotation. Looking directly at
that component face restores the printed order.

- Rectangles 2.00 by 0.63 mm on 1.27 mm pitch. Outside and inside
  x spans 8.90 and 4.90 give centres ±3.45 mm. The y centres on the
  left are (i − 4.5) × 1.27 for i = 1…8. Pad 17 − i is opposite.
- The SOM-16 ordinate reads 9.53 mm (.375 in). Seven pitches plus
  the printed pad width give 9.52 mm. This is consistent with rounding
  the inch dimensions (.025 in = .635 mm, .375 in = 9.525 mm).
  Preserve the individual metric callouts. The 0.01 mm difference is
  in the total span, with no pitch stretch.
- Product Dimensions gives 7.62 ±0.25 mm tip span, 0.432 ±0.076 mm
  lead width and 0.611 ±0.101 mm foot. At nominal dimensions the foot
  spans x magnitudes 3.199…3.810 within 2.45…4.45. Nominal lateral
  copper allowance is 0.099 mm per edge. Pitch tolerance ±0.076 mm
  is specified at emergence from the case. These comparisons do not
  qualify accumulated tolerances or placement accuracy.

## Library and process choices

SMD only, no holes. A 0.05 mm mask expansion per side leaves a 0.54 mm
web. Use the default full copper paste aperture (2.00 × 0.63 mm).
Confirm stencil thickness, mask registration, paste transfer and
termination compatibility with the assembler. The manufacturer gives
no stencil specification in the land diagram. The 9.6 × 12 mm courtyard
clears copper by at least 0.35 mm and covers the maximum lead span
7.87 mm and maximum length 11.30 mm with at least 0.35 mm per side.
End strokes, the dot above pad 1 and the reference at y = −7.1 mm are
library artwork. See the [model record](../models/BOURNS_4816P_SOM16.step.md)
for the seated envelope.
