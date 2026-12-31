# R12112 · SN74ABT827PW

Texas Instruments SCBS159E, original issue / revision Jan 1991 / Apr 2005.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74ABT827`, part `BUFFER_SN74ABT827PW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74abt827.pdf>
- Local source `inputs/phase2/doc/ti-sn74abt827.pdf` (567176 bytes, 19 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:04.995134+00:00.
- SHA-256 `22efb9a53b3f7213d05b41beae70d1f0ff26458897379ce9a1423504313dbcee`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 18-Sep-2026, p. 6, exact row
  `SN74ABT827PW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 12-13. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view, p. 1. OE1 and OE2 are active low. Unused Y outputs can be left open.

The p. 1 function table gives Y = A with both enables low. Either high
releases all outputs. VCC 4.5 to 5.5 V (p. 3, SN74 column). Hold unused inputs
high or low. Page 3 lists 200 us/V in the MIN column for power-up
ramp time per volt (delta t / delta VCC). High
impedance through 0 to 2.1 V during power transitions. Pull the enables up to
VCC to maintain it above 2.1 V (p. 1).

Recommended supply ceiling 5.5 V (p. 3). Absolute maximum supply 7 V (p. 2).
See [rating limits](README.md#pw0024a).
