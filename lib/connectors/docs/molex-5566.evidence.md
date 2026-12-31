# Molex Mini-Fit Jr. 5566 vertical, dual row, without pegs

## Selection by order number

Use `connectors::headers::mini_fit_jr`. Each order has one device and one
land. Device names follow the engineering numbers, e.g. `Molex_5566_02A`.
The rightmost columns give nominal millimetres. B is the span between
end columns. For a single column the drawing leaves B blank.

| Order | Engineering number | Part | Land | Upper / lower circuits | A | B |
|---|---|---|---|---|---:|---:|
| 39-28-1023 | 5566-02A | MOLEX_39_28_1023 | FP_Molex_5566_02A | 1 / 2 | 5.4 | — |
| 39-28-1043 | 5566-04A | MOLEX_39_28_1043 | FP_Molex_5566_04A | 1–2 / 3–4 | 9.6 | 4.2 |
| 39-28-1063 | 5566-06A | MOLEX_39_28_1063 | FP_Molex_5566_06A | 1–3 / 4–6 | 13.8 | 8.4 |
| 39-28-1083 | 5566-08A | MOLEX_39_28_1083 | FP_Molex_5566_08A | 1–4 / 5–8 | 18.0 | 12.6 |
| 39-28-1103 | 5566-10A | MOLEX_39_28_1103 | FP_Molex_5566_10A | 1–5 / 6–10 | 22.2 | 16.8 |
| 39-28-1163 | 5566-16A | MOLEX_39_28_1163 | FP_Molex_5566_16A | 1–8 / 9–16 | 34.8 | 29.4 |
| 39-28-1183 | 5566-18A | MOLEX_39_28_1183 | FP_Molex_5566_18A | 1–9 / 10–18 | 39.0 | 33.6 |

SD-5566-002 M8 sheet 2, group 5566-NA, pairs each EDP number above with
its engineering number. Decode against sheet 1, notes 1–4 and legend.
A means no housing drain holes. Blank fields select brass, reflowed
matte tin preplate (0.00090 mm minimum over 0.00050 mm minimum copper
on brass, thickness before reflow, bright appearance), natural nylon
6/6 UL94V-2 and bulk packing. No PB, S, MS, gold, 210, 400, colour or
tray suffix applies. There are no PCB locks, pegs or alignment holes.
The latch retains a 5557 receptacle. The product is keyed, with no fixed
electrical polarity. Assign each passive Pn independently to circuit n.
Sheet 1 notes 6–7 exclude current sharing and live mating or unmating.

## Board and assembly

- Sheet 1 gives the component-side view. With the latch below the rows,
  the circuit-1 rib is on the upper left. Read each row left to right.
  The catalogue p. F-48 labels the corresponding PCB hole explicitly.
  Centre the hole array at the origin with +Y down. For zero-based column
  i of m, x = 4.2 × (i − (m − 1)/2). Rows sit at −2.75 and +2.75.
  Horizontal pitch is 4.20 ±0.10 non-accumulating, row pitch 5.50 ±0.10.
  The mating face uses 4.2 between rows. Do not use it for the tails.
- Recommended PCB holes are Ø1.40 ±0.05, board thickness 1.78 maximum.
  The older F-48 drawing recommends 1.60. Specify the PCB holes as
  finished plated bores and have the fabricator compensate for plating.
  The drawing gives hole size only. The library chooses through copper
  Ø2.60, square 2.60 on circuit 1. Nominal annulus is 0.60, or 0.575
  at maximum bore before registration error. Nominal minimum copper gap is
  2.90 mm for 02A and 1.60 mm for the other six layouts.
  Check fabrication, mask, creepage and solder fill for each use.
- From sheet 1, A ±0.40 by 9.6 ±0.2 housing, first column 2.7 from
  the left wall. The latch-side wall (datum Z) lies 1.85 past the near
  tail row, hence y = +4.60 and the opposite wall at −5.00. Latch
  width 3.4 ±0.2, projection 1.4 ±0.2. Allow for the 0.4 ±0.2 rib on
  either end, including the optional anti-shingling rib. Housing height
  above seat 12.8 ±0.3, tail reach below seat 3.5 ±0.5. At nominal
  1.60 board thickness the tails project 1.4–2.4 below the board.
- Library silk outlines the nominal walls and latch, with a dot above
  circuit 1. The centred (A + 3.6) × 15 courtyard budgets 1.8 per end
  for width variation, ribs and clearance. Half-depth 7.5 allows for the
  latch at nominal +6.0 and clearance. This is an unmated reservation.
  Keep the vertical insertion and extraction path open above the header
  and allow access on the +Y side to release the latch. Obtain the
  selected 5557, wire bend and service travel dimensions before enclosure
  sign-off. No numerical mated clearance follows from this drawing.
- Use a through-hole solder process subject to assembly qualification.
  Tin reflow describes the terminal finish. The older PS-5556-001 A
  section 5.3 item 5 (compilation p. 6) tests a tail dip at 260 ±5 °C
  for 5 ±0.5 s. Neither establishes oven or pin-in-paste compatibility.
  No solder profile or unconditional current rating is assigned.
- Model pending for each row. The available drawing identifies the key
  patterns but lacks dimensions for cavity bevels and formed tail
  cross-sections. Obtain measured geometry before generating a body.
  No external model was available in the reviewed inputs.

## Source trail and revisions

[Manufacturer drawing reference](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/556/5566/039281063_sd.pdf)
was supplied as a locator. No direct download or byte comparison was
performed. Distribution authority for the mirrors is unverified. All
hashes below identify private local copies under `inputs/doc/`. The
drawing title block reserves use to written permission. No redistribution
grant was supplied for any PDF. These are source notes for review only.

| File and actual source | Issue and pages used | SHA-256 |
|---|---|---|
| [molex038.pdf](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/molex/B6/3B/039288060_sd.pdf) | SD-5566-002 M8, EC 818232, released 2025-04-22, sheets 1–5 of 5. PDF p. 6 is a distributor link. | `1e3a847de0fb78d18455c5ef05c8e93b8b3f4d9520be00e3634fddd26fe7e5da` |
| [molex02.pdf](https://www.ic-components.cz/files/e1/0039281023.pdf) and [molex08.pdf](https://www.official.cz/static/_dokumenty/1/2/9/6/1/039290083_sd.pdf) | Identical SD-5566-002 M2, EC 120605, released 2017-08-18, pp. 1–3 of 5 | `6ed36f75640d07dd0dc59aae7745b89a549d9e63d8face78d5761a5072509f80` |
| [ymf-mini.pdf](https://datasheet.octopart.com/39-28-1043-Molex-datasheet-82897966.pdf) | Jameco compilation, 21 pages, retrieved 2026-12-24 UTC. Undated MX01 F-48 p. 2, PS-5556-001 A dated 2001-09-12 pp. 3–7, SD-5566-002 K approved 2005-06-10 pp. 8–9 | `850608c3b457a7ecdf949c1858b84a3a786cd787e0c069568d127b389d3e15af` |
| [ymf-mini-rt.pdf](https://static.rapidonline.com/pdf/22-3810e.pdf) | Rapid A dated 04/07/2003 as printed, pp. 1–2 of 2, retrieved 2026-12-24 UTC. Secondary check for 2 through 10 circuits here. | `2645d40333f4b9812d0260cd0c2b134f8331c57786874ff62722e516089f0e2e` |

The first three filenames follow sources.txt (retrieval dates unknown).
The two compilations have individual source JSON records. Rapid p. 2
rotates the layout half a turn, placing circuit 1 at lower right.
K interchanges the A/B dimension labels relative to M2 and M8, calls
the finish bright tin and shows a 3 mm latch detail where M8 gives
3.1 ±0.2. Use M8 dimensions and plating wording. M2 sheet 3 marks
B drain versions pending obsolescence. M8 sheet 3 records conversion to
no drains and discourages those orders. M8 removes obsolete numbers
under PCN 516558. Sheets 4 and 5 cover colour and tray variations.
All seven sheet 2 A selections, circuit layouts and PCB patterns agree
between M2 and M8. This comparison does not establish stock or lifecycle.
