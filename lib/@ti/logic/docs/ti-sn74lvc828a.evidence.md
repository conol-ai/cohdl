# R12415 · SN74LVC828APW

Texas Instruments SCAS347H, original issue / revision Mar 1994 / Mar 2005.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74LVC828A`, part `BUFFER_SN74LVC828APW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74lvc828a.pdf>
- Local source `inputs/phase2/doc/ti-sn74lvc828a.pdf` (604322 bytes, 19 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:24.624791+00:00.
- SHA-256 `959dddb564d84d5e9a816eb7321e2c192fa4d880c9ba363f9d22d85c903a6905`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 11-Nov-2025, p. 6, exact row
  `SN74LVC828APW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 11-12. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view, p. 1. OE1 and OE2 are active low. Unused Y outputs can be left open.

Function table (p. 2). Driving both enables low gives Y = NOT A. Either high
releases all outputs. Pull enables up to VCC during transitions. Ioff supports
partial power-down (p. 1). Operate at 1.65 to 3.6 V. The 1.5 V row is
retention only. Hold unused inputs at VCC or GND. Inputs accept up to 5.5 V (p. 3).

Recommended supply ceiling 3.6 V (p. 3). Absolute maximum supply 6.5 V (p. 2).
See [rating limits](README.md#pw0024a).
