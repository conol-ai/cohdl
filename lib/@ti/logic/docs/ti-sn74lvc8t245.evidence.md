# R12418 · SN74LVC8T245PW

Texas Instruments SCES584D, original issue / revision Jun 2005 / May 2026.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74LVC8T245_PW`, part `LS_SN74LVC8T245PW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74lvc8t245.pdf>
- Local source `inputs/phase2/doc/ti-sn74lvc8t245.pdf` (1855672 bytes, 39 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:17.209690+00:00.
- SHA-256 `a2493b65471e5c873e3f71afbe152ac4d0f9233045c5ec289bda602a4b453cf0`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 18-May-2026, p. 21, exact row
  `SN74LVC8T245PW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 27-28. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view and pin functions, pp. 4-5. A tracks VCCA and B tracks VCCB. OE
and direction controls reference VCCA. OE high puts both output banks in high
impedance. With OE low, DIR high sends A to B and DIR low sends B to A.

Table 7-1 (p. 15). Both rails 1.65 to 5.5 V. Bias unused controls to VCCA or
GND. The always-active inputs need defined levels, preferably VCCI or GND (pp.
1, 7, 15-16). Use VCCA as the OE pull-up rail based on the control domain (pp.
1, 5). Ground first, either rail order. Either rail below 100 mV or
disconnected isolates both ports. Release I/O drive before disconnecting (pp.
14-15, 17). The rated PW declaration preserves the older PWR device and its
existing DRC behavior.

Recommended supply ceiling 5.5 V (p. 7). Absolute maximum supply 6.5 V (p. 6).
See [rating limits](README.md#pw0024a).
