# R12182 · SN74AXC8T245QPWRQ1

Texas Instruments SCES892D, original issue / revision Nov 2018 / Jan 2024.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74AXC8T245_Q1`, part `LS_SN74AXC8T245QPWRQ1`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74axc8t245-q1.pdf>
- Local source `inputs/phase2/doc/ti-sn74axc8t245-q1.pdf` (2554697 bytes, 39 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:53:33.159629+00:00.
- SHA-256 `949ddaf9beece4d831356ba039cdf0c519afdbd56a3236bb82e5d6e3d5cc02c9`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 8-Jan-2026, p. 28, exact row
  `SN74AXC8T245QPWRQ1`, TSSOP (PW), 24 leads, 2000 per large tape and reel.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 32-33. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view and pin functions, pp. 2-3. A tracks VCCA and B tracks VCCB. OE
and direction controls reference VCCA. OE high puts both output banks in high impedance.

Pins 2 and 11 are DIR1 and DIR2. With OE low, DIR1 high sends 1-4 from A to B,
low from B to A. DIR2 low selects the same direction for 5-8, high selects the
reverse (p. 22, Table 7-1). Both rails 0.65 to 3.6 V (p. 5). Simultaneous
up/down translation requires both at least 1.40 V (p. 21). Ground first, no
further rail order (p. 25). Pull OE up to VCCA during transitions. Either
supply below 100 mV disables outputs (p. 1). The typical 288 kohm data
pulldowns on p. 22 allow idle inputs, but p. 5 note 3 and Table 7-1 note 1
call for defined levels. Conservatively require both banks and bias unused
inputs to VCCI or GND. Drive all controls. Only the PW leads apply, with no QFN pad.

Recommended supply ceiling 3.6 V (p. 5). Absolute maximum supply 4.2 V (p. 4).
See [rating limits](README.md#pw0024a).
