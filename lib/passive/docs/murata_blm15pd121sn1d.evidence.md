# BLM15PD121SN1D evidence record

- Library coverage: exact Murata ferrite bead `BLM15PD121SN1D` and `FP_Murata_BLM15PD_1005Metric`.
- Manufacturer document: Murata reference specification `JENF243A-0018AJ-01`.
- Source: <https://datasheet.lcsc.com/datasheet/pdf/f85b01b3a1a015a5ec4a9f03876e0063.pdf?productCode=C76891> (LCSC C76891 manufacturer document).
- Original PDF SHA-256: `72584e2b0fad42b4fd0fc45b175151fa42acab38f373431d3f726f55317918aa`.
- Facts used: page 3 specifies 120 ohm impedance at 100 MHz, 1.3 A rated current and 0.09 ohm maximum DCR; page 8 gives the BLM15P recommended land for parts rated up to 1.5 A.
- Page 4 gives 1.00 × 0.50 × 0.50 mm, each ±0.05 mm, with 0.25 ± 0.10 mm terminations.
- For the page 8 layout use a = 0.40 mm, b = 1.30 mm and c = 0.50 mm. Each pad is 0.45 × 0.50 mm at x = ±0.425 mm. This changes the inner edges relative to passive 1.3.6.
- Qualification boundary: board-level current derating, DC-bias/temperature performance, impedance effectiveness and target reflow/paste rules remain application and manufacturing responsibilities.

The third-party PDF is not redistributed by this repository. Download it from the source above and verify the recorded SHA-256 before auditing the library model.
