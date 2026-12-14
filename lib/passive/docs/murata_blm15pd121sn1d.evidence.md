# BLM15PD121SN1D evidence record

- Library coverage: exact Murata ferrite bead `BLM15PD121SN1D` and `FP_Murata_BLM15PD_1005Metric`.
- Manufacturer document: Murata reference specification `JENF243A-0018AJ-01`.
- Source: <https://datasheet.lcsc.com/datasheet/pdf/f85b01b3a1a015a5ec4a9f03876e0063.pdf?productCode=C76891> (LCSC C76891 manufacturer document).
- Original PDF SHA-256: `72584e2b0fad42b4fd0fc45b175151fa42acab38f373431d3f726f55317918aa`.
- Facts used: page 3 specifies 120 ohm impedance at 100 MHz, 1.3 A rated current and 0.09 ohm maximum DCR; page 8 gives the BLM15P recommended land for parts rated up to 1.5 A.
- **Land under review.** Page 8 gives a = 0.40 mm inner gap, b = 1.20–1.40 mm outer span and c = 0.50 mm width. The existing 0.50 x 0.50 mm lands at x = ±0.40 mm have b = 1.30 mm but a = 0.30 mm. At b = 1.30 mm the recommended gap would require (b − a) / 2 = 0.45 mm of copper per side along X. The 0.30 mm gap lacks independent qualification. Review the gap as well as the span before fabrication.
- Qualification boundary: board-level current derating, DC-bias/temperature performance, impedance effectiveness and target reflow/paste rules remain application and manufacturing responsibilities.

The third-party PDF is not redistributed by this repository. Download it from the source above and verify the recorded SHA-256 before auditing the library model.
