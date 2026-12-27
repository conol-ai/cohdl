# Molex Mini-Fit Jr. vertical without pegs

Orders in connectors::headers::molex_5566_a, SD-5566-002 M8 sheets 1–2.

| Order | Engineering number | Device and land stem | Upper / lower | A mm | B mm |
|---|---|---|---|---:|---:|
| 39-28-1123 | 5566-12A | Molex_5566_12A | 1–6 / 7–12 | 26.4 | 21.0 |
| 39-28-1203 | 5566-20A | Molex_5566_20A | 1–10 / 11–20 | 43.2 | 37.8 |
| 39-28-1223 | 5566-22A | Molex_5566_22A | 1–11 / 12–22 | 47.4 | 42.0 |

Prefix the device with FP_ for the footprint. Part symbols use MOLEX_
and the unchanged order digits separated by underscores.

## Order and board interface

M8 sheet 2 group 5566-NA gives the three EDP to engineering number
pairs. M2 sheets 1–2 agree. A has no housing drain holes. M2's
optional drains are features of the B housing. M8 sheet 3 reports
the change to no drains for B orders. Neither issue shows a PCB
centre hole. This is the drawing **without pegs**. Only the listed
circuit holes belong on the board.

Read M8 sheet 1 circuit layouts and recommended holes from the
component side, circuit 1 rib upper left, latch toward +Y. Count
left to right in each row. Each required passive Pn is circuit n.
Mark unused circuits nc. Centre the array, first x = −B/2, then
4.20 ±0.10 mm non-accumulating steps. Rows at ±2.75 derive from
5.50 ±0.10 between tails. The 4.2 mating row pitch does not apply
to the board. M8 specifies Ø1.40 ±0.05 holes and 1.78 maximum
board thickness. F-48 confirms all three widths, spans, order
numbers, circuit 1 and 1.60 recommended board. Rapid p. 2 shows
only the 12 here, turned 180°. Do not extrapolate it to 20 or 22.

Library process choices follow the other A orders. Specify the
hole after plating, 2.60 copper (square on 1, round elsewhere),
1.60 nominal gap and 0.575 annulus at maximum bore before
registration. Verify mask, creepage, array fit and fill. M8 gives
3.5 ±0.5 tails, so projection through 1.60 is 1.4–2.4. Height
above seat 12.8 ±0.3. The 9.6 ±0.2 deep body has its latch wall
1.85 beyond the lower row. Silk follows y = −5.0 to +4.6, A ±0.4
at nominal width, 3.4 ±0.2 wide latch projecting 1.4 ±0.2.
The dot identifies circuit 1. Courtyard (A + 3.6) × 15 includes
end rib allowance (0.4 ±0.2 per end, optional anti-shingling rib)
and latch margin. Allow extra +Y latch access, overhead travel for
the selected 5557 and wire bend clearance. Confirm the actual
assembly before setting enclosure limits.

## Materials and limits

M8 sheet 1 notes 1–7 and blank options select natural nylon 6/6
UL94V-2, brass and bulk pack. Reflowed matte tin preplate, bright
appearance, 0.00090 mm minimum over 0.00050 mm minimum copper on
brass, specified before reflow. This describes terminal finishing.
The older PS-5556-001 A §5.3 item 5 tests tail immersion at
260 ±5 °C for 5 ±0.5 s. Neither qualifies a PCB solder profile.
Obtain the current product specification and thermal limits before
assembly. The old F-48 reference PS-5556-0001 differs from the
M8 identifier PS-5556-001. No unconditional ratings are asserted.
D001 cannot validate voltage. No current sharing or live mating or
unmating. Check load, wire gauge, mate and thermal derating together.

No external model supplied. M8 shows the individual key patterns
but omits cavity bevel dimensions and formed terminal sections.
Each body awaits verified sections or measurements.

## Private evidence

The [source register](molex-5566.evidence.md#source-trail-and-revisions)
gives the manufacturer family locator, actual third-party URLs, dates,
issues and SHA-256 for these same five inputs under inputs/doc/.
Use molex038.pdf M8 sheets 1–3 of five (six PDF pages), molex02.pdf
and identical molex08.pdf M2 sheets 1–2 of five, ymf-mini.pdf
pp. 2 and 6 of 21 and ymf-mini-rt.pdf p. 2 of two. The first
three follow sources.txt and the latter two their .pdf.source.json
records. The hashes were rechecked locally. Mirror authority and
current issue remain unverified. The title block reserves use to
written permission and no redistribution grant was provided.

### Local files and drawing checks

R04495 (39-28-1123), R04498 (39-28-1203) and R04499 (39-28-1223)
use SD-5566-002. The manufacturer family locator in the
[earlier register](molex-5566.evidence.md#source-trail-and-revisions)
is for another order. It does not authenticate these copies.
Mirror filenames identify downloads, not applicability. The two
drawing issues agree in the 5566-NA table on sheet 2. Read the
first four files for all three orders. The last supports only 12A.

| Private source under inputs/doc/ | Applicable orders and pages | Local SHA-256 |
|---|---|---|
| [molex038.pdf](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/molex/B6/3B/039288060_sd.pdf) | 39-28-1123, 39-28-1203, 39-28-1223. SD-5566-002 M8, EC 818232, 2025-04-22. Sheets 1–3 of 5, PDF pp. 1–3 of 6. Layout, legend, order pairs and B changes. | `1e3a847de0fb78d18455c5ef05c8e93b8b3f4d9520be00e3634fddd26fe7e5da` |
| [molex02.pdf](https://www.ic-components.cz/files/e1/0039281023.pdf) | 39-28-1123, 39-28-1203, 39-28-1223. SD-5566-002 M2, EC 120605, 2017-08-18. Sheets 1–2 of 5, layout and orders. | `6ed36f75640d07dd0dc59aae7745b89a549d9e63d8face78d5761a5072509f80` |
| [molex08.pdf](https://www.official.cz/static/_dokumenty/1/2/9/6/1/039290083_sd.pdf) | 39-28-1123, 39-28-1203, 39-28-1223. Same SD-5566-002 M2, sheets 1–2 of 5. Byte duplicate. | `6ed36f75640d07dd0dc59aae7745b89a549d9e63d8face78d5761a5072509f80` |
| [ymf-mini.pdf](https://datasheet.octopart.com/39-28-1043-Molex-datasheet-82897966.pdf) | 39-28-1123, 39-28-1203, 39-28-1223. Jameco compilation, MX01 F-48 undated, p. 2 of 21 for orders and PCB. PS-5556-001 A, 2001-09-12, p. 6 for dip test only. | `850608c3b457a7ecdf949c1858b84a3a786cd787e0c069568d127b389d3e15af` |
| [ymf-mini-rt.pdf](https://static.rapidonline.com/pdf/22-3810e.pdf) | 39-28-1123 only. Rapid A, 04/07/2003 as printed, p. 2 of 2, DSM5/WORD/RJB, 5566 dual row, layout rotated 180°. | `2645d40333f4b9812d0260cd0c2b134f8331c57786874ff62722e516089f0e2e` |
