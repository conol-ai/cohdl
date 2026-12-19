# Panasonic A4S, Y3B and Y5B

[A4S, ACCTB7E 201602-T](https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Electric%20Works%20PDFs/A4S_Series.pdf) (11 pages, SHA-256 `292023186ef0758f1862f8aa2a5f545dc1c14659f4ba84f14f7183f6385503b4`).
[ACBD257, 28 May 2014, with Y3B and Y5B data sheets](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/27/acbd257_05292014_.pdf) (96 pages, SHA-256 `57576c565f7efdd4dba65ab88020d77c3d8966903849239c1cb92bec0bc2db17`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

See [the four manufacturer links](README.md#the-connector-drawings-checked-on-2026-12-17).
These are the specific catalogue orders. ACBD257 is a historical
compilation. Check availability and the required reel suffix with
Panasonic before selecting parts. The 2014 notice on the first
page concerns older A4S socket codes. The A4S geometries here
come from the 2016 catalogue.

## Board views and contact names

All positions in mm, seen from above, positive Y down. The PCB
patterns used here do not prescribe a circuit-number legend.
These names are library conventions. Transfer them to the cable
and mating board explicitly. Do not infer a feeder angle from P1.

| Order | Catalogue pages in the PDF | First signal | Order | Cable or interface |
|---|---|---|---|---|
| AXE560127 | ACCTB7E pp. 2–4, 7 | (−5.80, +1.20) | positive X, two per column | socket |
| AXE660124 | ACCTB7E pp. 2–4, 7 | (+5.80, +0.875) | negative X, two per column | 0.80 stack header |
| AYF333335 | ACCTB47E pp. 84–87, 89 | (−4.80, +1.355) | positive X, 0.30 pitch | Y3B, 33-way FPC |
| AYF534035 | ACCTB1E pp. 76–78, 80 | (+9.75, −1.25) | negative X, 0.50 pitch | Y5B, 40-way FPC/FFC |

### A4S

Use the 60-pin row for each half, 0.40 pitch. Odd pins are on
the lower row. Flip the mating board about Y to reverse X and align
equal contact numbers. Verify orientation mechanically and
electrically. No electrical keying is implied. Page 3 limits the
60 V AC/DC connector to 0.30 A per contact and 5 A total.

The inspection variant on p. 7 explicitly uses the same external
dimensions and mounting pattern as the standard connector. Use
its board view for land dimensions and confirm the stencil guidance
with the assembler for the production order.

Socket signal lands measure 0.23 × 0.50 on 2.40 row centres.
The four 0.90 × 0.92 feet have the outer C0.30 cuts. X is
±(5.80 + 1.45 − 0.45) = ±6.80, Y is ±(1.06 + 0.92)/2.
The metal terminations in the model are at C/2 = ±6.70 on p. 4,
0.10 inboard of the corresponding land centres. Page 4, Y/Z
note, identifies one metal piece per end. Each pair is a single
optional, unused terminal. Keep both pairs floating.
The header has 0.23 × 0.65 lands on 1.75 row centres and
0.45 × 0.53 tabs at x = ±6.60, y = ±0.565. The four header
tabs have no assigned signal. Do not drive them.

**Assembly checks.** Confirm the 0.17 copper gap. Keep all
exposed copper and vias out of the socket's two p. 7 hatched
insulation strips. Review this on the mounting surface. The
pattern leaves a 0.20 central lane. CoHDL has no mounting-layer
insulation rule for this pattern. Use the 0.12 foil guidance and
check registration. The signal apertures are 0.20 × 0.40
(socket) and 0.20 × 0.52 (header). The header signal apertures
are at Y = ±(2.30 + 1.26)/4 = ±0.890 in the foil drawing.
CoHDL centres them on the copper at ±0.875, 0.015 inward.
Check the offset before cutting the foil. The four header tabs are
1:1. The four socket feet need a separate stencil adjustment.
CoHDL preserves the C0.30 copper corner in its default paste.
Before cutting, use p. 7 to reduce each socket foot aperture
to 0.90 × 0.65 with C0.30 retained, outer span 2.90,
inner span 1.60. The full copper shape is not the stencil target.

### Y3B and Y5B

Use the gold flex specification for the selected 50 V AC/DC order
in the linked sheets. Review the contact face and stiffener with
the cable maker. Leave room for an open actuator, separately from
the 3D case shown closed. Positioning of the unmated bodies uses
equal terminal-to-land edge margins, a documented nominal choice.

- **Y3B**, 0.20 A per contact. Apply the odd-count table. The
  17 lower contacts span 9.60 and the 16 upper ones 9.00.
  Outer copper span 3.15, depths 0.44 and 0.34, so y = +1.355
  and −1.405. The 0.23 signal width becomes 0.22 for 0.12 foil.
  Reserve clearance for the 1.84 REF open height.
- **Y5B**, 0.50 A per contact excluding the two holding feet.
  Leave the holding feet floating. The 3.30 outer span and
  0.80 depth on both rows put their centres at ±1.25.
  The extreme signal axes are 19.50 apart. Add 1.00 per side
  for the holding centres. Signals use 0.30 × 0.80 with
  0.25 × 0.31 paste. The 0.40 × 0.80 feet keep 100% paste.
  The centred signal aperture is 0.045 nearer the holding row
  than the p. 80 foil drawing. Confirm the 3.10 stencil span
  and shift apertures as required before cutting. The open
  height is 1.76 REF.

## Manufacturer and source references

- `AXE560127` [Panasonic](https://industry.panasonic.com/global/en/products/control/connector/base-fpc/number/axe560127)
- `AXE560127` [drawing p. 4](https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Electric%20Works%20PDFs/A4S_Series.pdf) SHA-256 `292023186ef0758f1862f8aa2a5f545dc1c14659f4ba84f14f7183f6385503b4`
- `AXE660124` [Panasonic](https://industry.panasonic.com/global/en/products/control/connector/base-fpc/number/axe660124)
- `AXE660124` [drawing p. 4](https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Electric%20Works%20PDFs/A4S_Series.pdf) SHA-256 `292023186ef0758f1862f8aa2a5f545dc1c14659f4ba84f14f7183f6385503b4`
- `AYF333335` [Panasonic](https://na.industrial.panasonic.com/products/connectors/lineup/fpc-ffc-connectors/series/70457/model/71794)
- `AYF333335` [drawing p. 86](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/27/acbd257_05292014_.pdf) SHA-256 `57576c565f7efdd4dba65ab88020d77c3d8966903849239c1cb92bec0bc2db17`
- `AYF534035` [Panasonic](https://na.industrial.panasonic.com/products/connectors/lineup/fpc-ffc-connectors/series/70460/model/71857)
- `AYF534035` [drawing p. 78](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/27/acbd257_05292014_.pdf) SHA-256 `57576c565f7efdd4dba65ab88020d77c3d8966903849239c1cb92bec0bc2db17`
