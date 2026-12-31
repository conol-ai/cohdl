# Everclear Mini-SAS 26-position receptacle

[1761987, C1, 2021-08-03](https://www.westfloridacomponents.com/mm5/graphics/U07/1761987-9-drawing.pdf) (2 pages, SHA-256 `0291aeeee24cb3be49c74f11d5f0a274ced929a161e1c0fd380fa0ba672d0795`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

## Ordering code and contact frame

For `1761987-7` use the tape-and-reel row above the tube variants
on sheet 1, finish note 3. The distributor's file name ends in
`1761987-9-drawing`. The title block and order table cover several
widths. Use the 26-position row (A = 13.40, B = 11.80, C = 6,
D = 26, E = 12), not the 38-position width of the -9. Dimensions
are in mm.

Sheet 2 is the component side. The midpoint of the two non-plated
holes is the origin. Diameter is 1.55 ±0.04. The board edge runs
along X at Y = +16.8 relative to this line. Set the additional
lateral datum for the actual chassis. Use 13 capsule lands per row
at 0.80 pitch and preserve the half-pitch shift.

| Row | First X | Last X | Y | Derivation |
|---|---:|---:|---:|---|
| A | −4.60 | +5.00 | −5.18 | Right peg X minus 1.00 at A13 |
| B | −5.00 | +4.60 | −7.69 | Right peg X minus 1.40 at B13, 2.51 behind row A |

Width is 0.35 ±0.03. End-to-end pad length is 1.80 ±0.03.
Use round ends as drawn on sheet 2. The underside on sheet 1 has
its A1 terminal to the right of B1 in X, in agreement with this
offset. The shell and chassis cutout require separate design.
Assign grounds, differential signals, sideband functions and unused
contacts against the interface specification for the intended port.
This is a contact-level device without a cable-role assumption.

## Manufacturer and source references

- `1761987-7` [TE Connectivity](https://www.te.com/en/product-1761987-7.html)
- `1761987-7` [drawing p. 2](https://www.westfloridacomponents.com/mm5/graphics/U07/1761987-9-drawing.pdf) SHA-256 `0291aeeee24cb3be49c74f11d5f0a274ced929a161e1c0fd380fa0ba672d0795`
