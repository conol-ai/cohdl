# R12414 · SN74LVC827APW

Texas Instruments SCAS306K, original issue / revision Mar 1993 / Dec 2014.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74LVC827A`, part `BUFFER_SN74LVC827APW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74lvc827a.pdf>
- Local source `inputs/phase2/doc/ti-sn74lvc827a.pdf` (712013 bytes, 27 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:21.102498+00:00.
- SHA-256 `3cb300f26ce2223f7f42acabac2b2039e49013f20235eeff1035e6aa350f1760`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 10-Nov-2025, p. 13, exact row
  `SN74LVC827APW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 18-19. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view and pin functions, p. 3. OE1 and OE2 are active low. Unused Y
outputs can be left open.

Table 1 and power guidance (p. 9). Driving both enables low gives Y = A.
Either high releases all outputs. Pull enables up to VCC during transitions.
Ioff supports partial power-down. Operate at 1.65 to 3.6 V. The 1.5 V row is
retention only. Hold unused inputs at VCC or GND. Inputs accept up to 5.5 V (p. 5).

Recommended supply ceiling 3.6 V (p. 5). Absolute maximum supply 6.5 V (p. 4).
See [rating limits](README.md#pw0024a).
