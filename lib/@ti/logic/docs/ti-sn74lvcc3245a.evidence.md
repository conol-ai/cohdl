# R12421 · SN74LVCC3245APW

Texas Instruments SCAS585R, original issue / revision Nov 1996 / May 2026.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74LVCC3245A`, part `LS_SN74LVCC3245APW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74lvcc3245a.pdf>
- Local source `inputs/phase2/doc/ti-sn74lvcc3245a.pdf` (1151022 bytes, 32 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:31.897429+00:00.
- SHA-256 `7db28552f9c968692adc932e508b7c72ced88e5e61ca44ba61b8f6293fc81100`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 7-Oct-2025, p. 19, exact row
  `SN74LVCC3245APW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 25-26. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view and pin functions, p. 3. A tracks VCCA and B tracks VCCB. OE and
direction controls reference VCCA. OE high puts both output banks in high
impedance. With OE low, DIR high sends A to B and DIR low sends B to A.

Table 7-1 (p. 13). VCCA 2.3 to 3.6 V, VCCB 3 to 5.5 V (p. 4). Pin 23 is NC.
Keep A and B within their respective rails and bias unused inputs (p. 15).
Ground first, either rail order. Either rail below 100 mV or disconnected
isolates both ports. Release I/O drive before disconnecting (pp. 13, 16). For
isolation hold OE high in the VCCA domain (pp. 1, 3, 13). Check the 3.6 V
A-port ceiling separately from D001.

Recommended supply ceiling 5.5 V (p. 4) on B, 3.6 V on A. Absolute maximum
supply 6 V (p. 4). See [rating limits](README.md#pw0024a).
