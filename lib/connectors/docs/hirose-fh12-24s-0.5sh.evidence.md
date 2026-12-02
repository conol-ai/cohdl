# Hirose FH12-24S-0.5SH(55) evidence

- Manufacturer: Hirose Electric Co., Ltd.
- Exact order code: `FH12-24S-0.5SH(55)`, CL `586-0521-0-55`.
- Manufacturer document: Hirose FH12 Series catalogue, 0.5 mm and 1 mm pitch FPC/FFC connectors, printed Nov. 1, 2016 (20 pages), from Hirose's product page <https://www.hirose.com/product/p/CL0586-0576-2-55> (obtained via LCSC C202112), SHA-256 `9f056f58ff000739633cc3cb7697ba185967083dcf1429b7ab10783b3f55bac5`; not vendored: Hirose's terms are unreadable to us and no permission to redistribute was found, so the file is not shipped (download it and verify the SHA-256).
  Page 4 is the 0.5 mm bottom-contact product drawing and ordering table.
  Page 11, "Land / Metal Mask dimensions", 0.5 mm pitch bottom contact type,
  is the recommended land pattern; for 24 contacts its table gives
  B = 17.1 mm (outer hold-down span) and C = 13.5 mm (inner hold-down span).
- Geometry cross-check: KiCad's manufacturer-specific
  `Connector_FFC-FPC.pretty/Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal.kicad_mod`
  (KiCad 10.0.7 library), sha256 `cb74368b5abe8f3aec49ab37ab6c6d02f1f23fa0101aab3c22a64e5bc5d532e2`.
- Footprint origin: the midpoint between the two hold-down centres, as in
  KiCad. Contacts lie towards -y.

## Recommended lands and implementation

All dimensions and coordinates are in millimetres. Contact x follows
`0.5 * (n - 12.5)` for contacts 1 through 24. Page 11 gives the
contact land 0.3 x 1.3, the hold-down land 2.2 high and (B - C) / 2 = 1.8
wide, and 1.5 between the hold-down and contact lands, so the two land rows
are 0.65 + 1.5 + 1.1 = 3.25 apart.

| Pad(s) | Page 11 / KiCad | Implementation | Maximum deviation |
| --- | --- | --- | --- |
| 1-24 | 0.30 x 1.30, y = -1.85, 0.50 pitch | 0.30 x 1.30, y = -1.85, 0.50 pitch | 0.00 |
| MP left | 1.80 x 2.20 at (-(B + C) / 4, 1.40) = (-7.65, 1.40) | 1.80 x 2.20 at (-7.65, 1.40) | 0.00 |
| MP right | 1.80 x 2.20 at (7.65, 1.40) | 1.80 x 2.20 at (7.65, 1.40) | 0.00 |

The two mechanical hold-down lands share the passive `MP` device pin. The
courtyard is KiCad's, x +/-9.05 and y -3.00 to 4.90, which contains the
connector body and actuator; it is 18.1 x 7.9 centred at (0, 0.95).
