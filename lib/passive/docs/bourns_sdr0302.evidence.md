# Bourns SDR0302 power inductors

[Bourns, Inc., SDR0302 Series – SMD Power Inductors](https://www.bourns.com/docs/product-datasheets/sdr0302.pdf),
REV. 11/25 (page 2 footer), three pages, 668,325 bytes. The retrieval
record gives 2026-12-28 10:23:59 UTC and HTTP 200 application/pdf at
the same manufacturer URL. The PDF author and page 3 identify Bourns, Inc.
The supplied original matches SHA-256
`322191373cfe11ac77363846691a5cc5da69271de58fabb4b8ad6663b2900d70`.
No mirror or live stock check was used. LIBRARY.md §2 condition 3 applies.
Before these additions the package already measured 30,886,296 bytes
against the 27,288,503-byte threshold. No redistribution right is assumed.
Only this evidence record accompanies the source.

## Ordering and electrical limits

Page 1, Electrical Specifications, rows counted from SDR0302-1R0ML.
The Bourns Part No. column supplies the complete codes. Page 2 specifies
2,000 pieces per reel. Confirm availability and packing when purchasing.

| Row | Bourns Part No. | L (µH) | Tolerance | Q ref. | Test frequency (MHz) | SRF min (MHz) | RDC max (Ω) | Irms max (A) | Isat typ (A) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 31 | SDR0302-271KL | 270 | ±10% | 45 | 0.796 | 7.0 | 8.60 | 0.150 | 0.170 |
| 10 | SDR0302-4R7ML | 4.7 | ±20% | 18 | 7.96 | 45.0 | 0.15 | 1.200 | 1.350 |

Both inductances are specified at **100 kHz, 0.1 V**. The separate
test frequency accompanies Q. The sheet gives no DC bias, voltage
amplitude convention or DCR test temperature here. Page 1 gives a
40 °C maximum rise at rated Irms and a typical 10% inductance drop at
Isat. Keep the operating temperature including rise within −40 to +125 °C.
Only nominal L is typed by `ChipInductor`. Check both current criteria
and the actual thermal environment separately.

Excluded from the library addition, SDR0302-102KL has 1,000 µH ±10%
and 26.00 Ω maximum RDC on page 1, row 38. The CERN entry R06952 reports
8.6 Ω. Resolve the discrepancy before using that entry.

## Terminals and land construction

Page 2, Electrical Schematic and Typical Part Marking, shows one coil
with two unnumbered ends and no winding dot. Both terminals are required
and passive. A/1 left and B/2 right are local labels. Neither polarity
nor winding start is assigned. The feed arrow describes the tape.

Page 1, Recommended Layout, gives two 3.0 × 1.4 mm lands separated
vertically by 0.8 mm. Use the printed metric callouts. With the origin
at the gap midpoint and +y down, turn the drawing 90° counterclockwise
by mapping (x, y) to (y, −x). The upper land becomes the left one.
Each land is now 1.4 × 3.0 mm at (±1.1, 0) mm, since 0.8/2 + 1.4/2
is 1.1. Pitch is 2.2 mm, inner edges are at ±0.4 and outer edges at
±1.8. The CERN Inductor symbol and IND_BOURNS_SDR0302 footprint
independently agree on the two passive pins, numbering and rectangular
bounds. Geometry comes from the Bourns drawing.

**Review the outer corners with the assembler before fabrication.**
The two corners facing the gap on each pad are square. Only the two
outboard corners are rounded, with no specified radius. CoHDL's
rectangular corner radius applies to all four. The rectangular SMD
envelopes preserve the inner edges, gap and span, adding copper at
four outer corners across the pair. The extra area is unknown. Review
the corresponding mask openings and paste volume too. The footprint
uses normal top copper, mask and paste without local overrides or holes.

## Clearance

Page 1, Product Dimensions, gives 3.0 ±0.3 and 2.8 ±0.3 mm in plan
and 2.5 ±0.3 mm in height (2.8 mm maximum). The 0.9 mm typical feature
belongs to the part drawing. Use the 0.8 mm layout gap for copper.
Reserve the larger maximum body span of 3.3 mm on either axis about
the land midpoint. Adding 0.25 mm per side to the larger of that
span and the 3.6 × 3.0 mm copper envelope gives a 4.1 × 3.8 mm
courtyard. Two symmetric 0.12 mm silk strokes at y = ±1.8 mm clear
copper by 0.24 mm. The reference is centred at (0, −3.1) mm.
There is no pin-one or polarity mark.
