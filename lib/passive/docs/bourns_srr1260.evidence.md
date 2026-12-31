# Bourns SRR1260 shielded SMD power inductors

The [Bourns series datasheet](https://www.bourns.com/docs/Product-Datasheets/SRR1260.pdf)
came directly from the manufacturer domain on 2026-12-28 at 10:23:42 UTC
(HTTP 200, application/pdf, 716,143 bytes, four pages). The PDF author
and the legal notice on p. 4 identify Bourns, Inc. Page 3 bears REV. 03/26.
SHA-256 is `63df6a6f7b86505210bf5ceb5a374ddbccfabf002331b3cc95877dc1b38b1e5f`.
The source is an official copy. No distributor mirror or vendor CAD was
used. LIBRARY.md §2 condition 3 keeps the PDF outside the package.
Before adding these declarations the package already held 30,886,296
bytes against a threshold of 27,288,503 bytes. This size decision makes
no assertion about redistribution rights.

## Orders and ratings

Page 1, Electrical Specifications, lists each complete Bourns part number.
Line numbers below count from 1 in the whole PDF's `pdftotext -layout`
output, including blank lines. Read the column headings on the rendered
page (lines 19–25). The RDC unit is mΩ despite a text extraction error.

| Order code | Line | Nominal L and tolerance | L test | Max DCR (mΩ) | Max Irms (A) | Typical Isat (A) | Typical Q | Table test frequency (MHz) | Typical SRF (MHz) |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| SRR1260-1R5Y | 29 | 1.5 µH ±30% | 100 kHz, 0.1 V | 9.5 | 8.80 | 9.00 | 24 | 7.96 | 86.00 |
| SRR1260-221K | 67 | 220 µH ±10% | 1 kHz, 0.1 V | 380.0 | 1.38 | 1.30 | 22 | 0.796 | 4.20 |
| SRR1260-2R2Y | 30 | 2.2 µH ±30% | 100 kHz, 0.1 V | 10.5 | 8.20 | 8.50 | 22 | 7.96 | 70.00 |

General Specifications (p. 1, lines 32–44) gives the L test explicitly
for the 1R0Y through 8R2Y and 100M through 102K groups. The separate
MHz column beside Q serves a different purpose. The sheet does not
specify an RMS convention for the 0.1 V stimulus or a DC bias here.

At rated Irms the typical temperature rise is 40 °C. The operating range
of −40 to +125 °C includes self-heating. At Isat the typical inductance
drop is 25%. For SRR1260-221K that point occurs 0.08 A below the thermal
rating. Check the current waveform, acceptable L loss and temperature
in the application independently. Only nominal L enters the
`ChipInductor` type. The remaining data describe the individual order
and do not impose circuit checks.

Page 1 (lines 49–53) specifies tin terminals and p. 3 (line 227) shows
600 pieces per reel. Use the listed codes unchanged. Confirm availability,
packing and assembly orientation separately. The tape feed drawing gives
no winding reference. Page 4 (lines 245–257) calls for verification of
current specifications and in-application performance.

## Terminals and recommended copper

Page 2, Electrical Schematic (line 114), shows one winding with two
unlabelled ends. There is no polarity, dot or start designation. All three
orders use `passive::FP_BOURNS_SRR1260`. In the top view with +y down,
the required passive pin A maps to left pad 1 and B to right pad 2 by
library convention. The CERN Inductor symbol and SRR1260 land agree with
this numbering. The dimensions come from the manufacturer's drawing.

Read the metric REF arrows in Recommended Layout (p. 2, lines 122–140).
Each rectangular SMD land measures 2.9 × 5.4 mm. The 6.8 mm dimension
runs between the facing edges. Centre pitch is 6.8 + 2.9 = 9.7 mm.
With the origin midway between lands, centres are (−4.85, 0) and
(+4.85, 0) mm. The inner edges lie at x = ±3.4 mm, outer edges at
±6.3 mm and transverse edges at y = ±2.7 mm. Total span is 12.6 mm.
Mask and paste follow board defaults and need assembly review.

## Envelope and artwork

Product Dimensions (p. 1, lines 55–81) gives 12.5 ±0.3 mm on both axes
and 6.0 ±0.5 mm overall height. Reserve 12.8 × 12.8 × 6.5 mm maximum.
The underside view has its terminal pair vertical. Turn the pair a
quarter turn to compare it with the horizontal land pair. The terminal
width is 5.0 ±0.3 mm, leaving 0.05 mm per side at maximum width if
centred. The 7.0 mm typical terminal gap gives 0.10 mm nominal inward
copper extension per end. Neither comparison guarantees assembly margin
under placement variation.

The centred 13.4 mm square courtyard adds 0.30 mm per side to the
maximum body and clears the outer copper ends by 0.40 mm. Two symmetric
0.12 mm silk lines run from x = −5.5 to +5.5 mm at y = ±6.5 mm.
Their inner edges clear the maximum body by 0.04 mm and copper by
3.74 mm. There is no pin or winding mark. The reference centre at
(0, −7.7) mm lies 1.0 mm beyond the courtyard.
