# Würth Elektronik WR-PHD 2.54 mm pin header evidence

- Manufacturer: Würth Elektronik eiSos GmbH & Co. KG, business unit eiCan
  (printed on every page of both drawings).
- Exact order codes: `61300611121` (6 pins) and `61302011121` (20 pins). The
  family order code printed on the drawings is `6130XX11121`, where `XX` is the
  pin count, and each drawing carries its own exact code in the title block.
- Library coverage: `Header_1x6`, `Header_1x20`, `WURTH_61300611121`,
  `WURTH_61302011121`, `P_WurthPHD_PTH`, `FP_Wurth_PHD_1x06_254` and
  `FP_Wurth_PHD_1x20_254` in `src/headers/wurth_phd_254.cohdl`.
- Manufacturer documents, both local and vendored unmodified:
  - `wurth-phd-61300611121.pdf`, 280,326 bytes, 6 pages, A4, PDF title
    "61300611121 Datasheet WR-PHD Pin Header", created 2021-09-24 11:44:41 UTC.
    SHA-256 `830bc5f4714cb0c3870c136802b621e135f89c63a71f3dba09cbe5312c8b8b2d`.
  - `wurth-phd-61302011121.pdf`, 280,291 bytes, 6 pages, A4, PDF title
    "61302011121 Datasheet WR-PHD Pin Header", created 2021-09-24 11:44:20 UTC.
    SHA-256 `2b9d362776285d52a384cc307a01e9683771d29dd122578843c012a490c72a70`.
- Würth's canonical URLs are
  <https://www.we-online.com/components/products/datasheet/61300611121.pdf>
  and
  <https://www.we-online.com/components/products/datasheet/61302011121.pdf>.
  Both answered HTTP 403 to an automated fetch from the build host on
  2026-11-29, so the two files above were taken from a distributor mirror of the
  same Würth PDFs and hashed as vendored:
  <https://app.mectronic.com/dsheet/61300611121_WURTH-ELEKTRONIK.pdf> and
  <https://app.mectronic.com/dsheet/61302011121_WURTH-ELEKTRONIK.pdf>. The
  mirrored files carry Würth's own title block, order code and revision box
  (`CPo 002.000`, checked 2021-09-24), so they are the manufacturer's document,
  not a distributor redraw.
- Page numbers below are PDF page indices; both drawings have the same layout.

## What page 1 fixes

| Property | 61300611121 | 61302011121 | Where |
|---|---|---|---|
| Pins | 6 | 20 | Article Properties table, p. 1 |
| Pitch | 2.54 ±0.05 mm | 2.54 ±0.05 mm | Dimensions view, p. 1 |
| Post cross-section | 0.64 ±0.15 mm square | 0.64 ±0.15 mm square | Dimensions view, p. 1 |
| Length `L` | 15.24 ±0.35 mm | 50.80 ±0.35 mm | Article Properties table, p. 1 |
| Pin to pin (middle) | 12.7 mm | 48.26 mm | Article Properties table, p. 1 |
| Recommended hole | ø1.0 ±0.15 mm | ø1.0 ±0.15 mm | Recommended Hole Pattern, p. 1 |
| Body depth | 2.54 ±0.15 mm | 2.54 ±0.15 mm | side view, p. 1 |

`L` equals the pin count times 2.54 mm in both drawings, and the pin-to-pin
span equals the pin count minus one, times 2.54 mm. That is what lets one
footprint family serve the whole `6130XX11121` code.

The drawings state a hole diameter but **no copper diameter**. The 1.7 mm land
in `P_WurthPHD_PTH` is therefore the package's own choice, taken from
`P_Castellated` (the Raspberry Pi 2.54 mm `PINHDR_3W_2P54MM` padstack, also a
0.64 mm post in a 1.0 mm hole) so that the two 2.54 mm through-hole lands in
this package agree. It is not presented as a Würth number.

## Ratings, page 2 to 3

Both drawings print the same tables: rated current 3 A, working voltage 250 V
AC, withstanding voltage 1 min 500 V AC, operating temperature -40 to +105 °C,
durability 25 mating cycles, insulator PA6T UL94 V-0 black, contacts of copper
alloy, gold plated, stamped. These are identical for both pin counts and are
not modelled: `PartDef` carries no rating fields.

## How the values were read

```sh
pdftotext -layout wurth-phd-61300611121.pdf -   # tables and dimension callouts
pdftoppm -f 1 -l 1 -r 300 -png wurth-phd-61300611121.pdf p
```

`pdftotext` alone loses the dimension callouts that sit inside the drawing, so
page 1 of each PDF was also rendered at 300 dpi and read from the image. The
order-code decode, the pin-1 position (left end of the top view) and the
2.54 mm body depth come from that image; the numeric table rows come from
`pdftotext`.

## Sourcing status

The JLCPCB catalogue snapshot used by the nightly sweep lists `61302011121` as
`C7031074` with a stock of 2, and does not list `61300611121` at all. Neither is
bound with a `supplier lcsc` clause: one part with two pieces on hand is not
enough to claim a placement source, and a binding needs a frame-board row plus
orientation evidence.
