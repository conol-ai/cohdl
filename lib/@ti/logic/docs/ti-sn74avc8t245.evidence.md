# R12179 · SN74AVC8T245PW

Texas Instruments SCES517K, original issue / revision Dec 2003 / Nov 2023.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74AVC8T245`, part `LS_SN74AVC8T245PW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74avc8t245.pdf>
- Local source `inputs/phase2/doc/ti-sn74avc8t245.pdf` (2612811 bytes, 37 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:09.179031+00:00.
- SHA-256 `7b3fa8f3d8a970b275972fcc0c4e11b1687bba66df910bc195ecdaed820c9302`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 9-Nov-2025, p. 22, exact row
  `SN74AVC8T245PW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 27-28. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view and pin functions, p. 3. A tracks VCCA and B tracks VCCB. OE and
direction controls reference VCCA. OE high puts both output banks in high
impedance. With OE low, DIR high sends A to B and DIR low sends B to A.

Table 6-1 (p. 16). Both rails 1.2 to 3.6 V per pp. 5 and 18. The feature list
starts at 1.4 V but p. 1 also describes 1.2 V operation. Use p. 5 for VCCB
despite the repeated VCCA symbol in the p. 3 VCCB row. Bias unused inputs to
VCCI or GND (p. 5). Prefer the input rail first or ramp both together. Pull OE
up to VCCA through power transitions and enable only after both rails settle
(p. 18). Either rail at GND isolates both ports (p. 1).

Recommended supply ceiling 3.6 V (p. 5). Absolute maximum supply 4.6 V (p. 4).
See [rating limits](README.md#pw0024a).
