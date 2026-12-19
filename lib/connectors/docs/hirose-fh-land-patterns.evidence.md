# Hirose FH, five separate board interfaces

- [FH26, May 2017 (June 2024 imprint)](https://datasheet.lcsc.com/datasheet/pdf/1fe7c6f6c5a4baa67db3e7f4562a3218.pdf?productCode=C3170146) (18 pages, SHA-256 `39b8cab2c1fc4328c6443bb486f34db34ef8e319f44ec5232a1378e8aeda416d`).
- [FH34, August 2023](https://datasheet.lcsc.com/datasheet/pdf/cc5093fb22bd0acee55360f91c00b2ac.pdf?productCode=C598032) (19 pages, SHA-256 `77467dcbaad8840260bec247ed86fe0b7840f2a4fd6a9fd50ac411ae6860f490`).
- [FH43B, March 2014 (August 2019 imprint)](https://atta.szlcsc.com/upload/public/pdf/source/20190903/C424666_10841CE89042FB0A4B78DF080F7F40DC.pdf) (12 pages, SHA-256 `050a6627ae588bd5deae2f32b060b185a940d4f6d380b9068f00eb714e2c0389`).
- [FH48, November 2013 (June 2024 imprint)](https://datasheet.lcsc.com/datasheet/pdf/017a9d5644342b90a74f76781c1fecf4.pdf?productCode=C5366087) (8 pages, SHA-256 `d2fdf3edc0daba5b8f9b6d0bf2a2496a46c0f8418d86a947423083a308d3f776`).
- [FH58/FH58M, April 2022](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7138/26_PdfFile_269812.pdf) (12 pages, SHA-256 `d1a4558dd395ce45986f20a7e627ecfa0706aba2ca8c1e7e080035bc96a8be25`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

The individual CL product links and the hashes for each copy are
in [the parts table](README.md#the-connector-drawings-checked-on-2026-12-17).
Some distributor links name the particular reel that hosted a series
catalogue. Select the row by part number and suffix inside the PDF.
Do not use that hosting reel as a parts cross-reference.

## Contact side and land positions

Millimetres, looking at the board from above, positive Y down. The
four horizontal sockets accept the cable from +Y. The fifth accepts
a vertical cable. The closed case is modelled. Leave access for
the cable, stiffener, open actuator and rework outside its courtyard.

- **FH26W-31S-0.3SHW(60)**, CL0580-2408-0-60, pp. 4–9, 14.
  The 5,000-piece option takes a 0.20 ±0.03 gold flex with contacts
  down. The mark at lower left identifies position 1. Odd contacts
  extend from −4.5 to 4.5 at y = 1.40. Even contacts extend from
  −4.2 to 4.2 at y = −1.475. Lands are 0.30 by 0.80 and 0.65
  respectively. The 0.40 × 0.95 anchors start 0.50 outboard of the
  extreme signal axes, so x = ±5.20, y = 1.125.
- **FH34SRJ-40S-0.5SH(50)**, CL0580-1260-6-50, pp. 1, 4–6, 8–9.
  The standard reel takes an untabbed 0.30 ±0.03 gold flex, top or
  bottom contact. Pad 1 is at (9.75, −1.25). Move left by 0.50 for
  each next signal. E = 21.1, F = 21.9, so each 0.80-deep clip is
  0.40 wide at (±10.75, 1.25). The 0.30-wide signal lands are
  0.80 deep. Check the actuator sweep in addition to the 1.00
  nominal closed height.
- **FH43B-71S-0.2SHW(10)**, CL0580-2807-6-10, pp. 2–5.
  Bottom contact, 0.20 ±0.02 gold flex. Pad 1 at (−7.0, 1.15),
  pad 2 at (−6.8, −1.26). Step right by 0.40 within each row.
  Use the later 0.87 front signal and 0.90 bracket depths in the
  cited p. 4. The 0.65 rear depth and 1.65 inner gap give 3.17
  overall. The bracket centre is 0.485 + 0.20 beyond the outer
  contact and 1.60 + 0.45 from the inner rear edge. Check the
  0.20 nominal copper gap and the fabrication tolerances.
- **FH48-40S-0.5SV**, CL0580-3100-0-00, pp. 1–5.
  Vertical. Pin 1 at the polarity triangle on the right, y = 1.785,
  numbering toward the left. B = 17.50 selects eight ground
  terminals at y = −2.00, inset 1.00 from the end signal axes.
  All eight meet the same ground plate on the specified shielded FFC.
  They share a board net. This makes no claim that the empty socket
  shorts them. Check for 0.30 ±0.05 cable end and 0.50 ±0.05
  shield plate. Reserve the 6.47 open sweep in the side view.
- **FH58M-7S-0.25SHW**, CL0580-3811-0-00, pp. 2–3, 5.
  Unsuffixed regular reel, standard actuator. Use the 0.25 table,
  not the 0.20 pattern on the same page. A 0.20 ±0.02 gold FPC can
  contact either side. Pad 1 at (0.75, 1.25), pad 2 at (0.50, −1.25).
  Proceed left by 0.50 per row. The two clips share the front row
  at ±1.26. End clearance between 0.25 signal and 0.27 fitting
  edges is 0.25.

The 30 V (FH26, FH43 and FH58) and 50 V (FH34 and FH48) fields use
the rated voltages, never withstand values. Respect the AC/DC
conditions of the relevant sheet. Check the 70 percent all-contacts
derating on FH26, FH34, FH43 and FH48. The MP lands have no assigned
electrical function. Keep them clear of unrelated nets.

## Stencil release checks

The land code uses the aperture sizes below. CoHDL centres a rectangular
aperture on its land. These are provisional stencil positions. A
board fabricator must compare the registration against the original
PCB and stencil drawings, then apply any offsets before cutting.
In particular a centred aperture cannot reproduce an asymmetrically
trimmed end.

| Family | Foil | Front or only signal | Rear signal | Fittings or shield |
|---|---:|---|---|---|
| FH26W | 0.10 | 0.23 × 0.65 | 0.23 × 0.55 | 0.30 × 0.70 |
| FH34SRJ | 0.10 | 0.25 × 0.65 | — | 0.40 × 0.80 |
| FH43B | 0.10 | 0.18 × 0.68 | 0.18 × 0.55 | 0.30 × 0.68 |
| FH48 | 0.12 | 0.28 × 1.21 | — | 0.28 × 0.90 |
| FH58M | 0.10 | 0.23 × 0.52 | 0.23 × 0.56 | 0.25 × 0.51 |

The comparisons below use the mounting-side view. Compare the
centres on the local land before mirroring or rotating it.

- **FH34SRJ, p. 8.** Using the unchanged fittings as the datum
  and the same 3.30 outer span places the signal apertures at
  Y = −1.325, 0.075 behind the copper centres.
- **FH43B, p. 4.** Both patterns span 3.17. The outer ends give
  Y = +1.245 on odd apertures and −1.310 on even apertures. The
  fitting inner edge lies 0.585 beyond the end signal axis.
  Relative to the rear outside edge use 0.55 + 1.92 + 0.34
  for the fitting aperture centres at (±7.735, +1.225).
- **FH58M, p. 5, lower pair.** The stencil inner gap is 2.37
  against 1.85 on the PCB. With a common midpoint each inner edge
  moves outward by 0.26. This reading gives Y = +1.445 on odd
  signals, −1.465 on even signals and +1.440 on the fittings.
  It projects 0.13, 0.17 and 0.12 past the respective copper
  ends. Verify this interpretation and the paste overprint with
  Hirose and the assembler before specifying apertures.

Retain the manufacturer's solder-volume and process review. The
centred apertures and these comparisons are for review only.

## Manufacturer and source references

- `FH26W-31S-0.3SHW(60)` [Hirose Electric](https://www.hirose.com/en/product/p/CL0580-2408-0-60)
- `FH26W-31S-0.3SHW(60)` [drawing p. 6](https://datasheet.lcsc.com/datasheet/pdf/1fe7c6f6c5a4baa67db3e7f4562a3218.pdf?productCode=C3170146) SHA-256 `39b8cab2c1fc4328c6443bb486f34db34ef8e319f44ec5232a1378e8aeda416d`
- `FH34SRJ-40S-0.5SH(50)` [Hirose Electric](https://www.hirose.com/en/product/p/CL0580-1260-6-50)
- `FH34SRJ-40S-0.5SH(50)` [drawing p. 6](https://datasheet.lcsc.com/datasheet/pdf/cc5093fb22bd0acee55360f91c00b2ac.pdf?productCode=C598032) SHA-256 `77467dcbaad8840260bec247ed86fe0b7840f2a4fd6a9fd50ac411ae6860f490`
- `FH43B-71S-0.2SHW(10)` [Hirose Electric](https://www.hirose.com/en/product/p/CL0580-2807-6-10)
- `FH43B-71S-0.2SHW(10)` [drawing p. 3](https://atta.szlcsc.com/upload/public/pdf/source/20190903/C424666_10841CE89042FB0A4B78DF080F7F40DC.pdf) SHA-256 `050a6627ae588bd5deae2f32b060b185a940d4f6d380b9068f00eb714e2c0389`
- `FH48-40S-0.5SV` [Hirose Electric](https://www.hirose.com/en/product/p/CL0580-3100-0-00)
- `FH48-40S-0.5SV` [drawing p. 3](https://datasheet.lcsc.com/datasheet/pdf/017a9d5644342b90a74f76781c1fecf4.pdf?productCode=C5366087) SHA-256 `d2fdf3edc0daba5b8f9b6d0bf2a2496a46c0f8418d86a947423083a308d3f776`
- `FH58M-7S-0.25SHW` [Hirose Electric](https://www.hirose.com/en/product/p/CL0580-3811-0-00)
- `FH58M-7S-0.25SHW` [drawing p. 3](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7138/26_PdfFile_269812.pdf) SHA-256 `d1a4558dd395ce45986f20a7e627ecfa0706aba2ca8c1e7e080035bc96a8be25`
