# R12423 · SN74LVCH8T245PW

Texas Instruments SCES637D, original issue / revision Aug 2005 / May 2026.
PDF page numbers count from the first sheet of this local copy.

- Device `SN74LVCH8T245`, part `LS_SN74LVCH8T245PW`, land `soic::TSSOP24P65_TI_PW0024A`.
- Manufacturer reference <https://www.ti.com/lit/ds/symlink/sn74lvch8t245.pdf>
- Local source `inputs/phase2/doc/ti-sn74lvch8t245.pdf` (1633746 bytes, 36 pages).
- Adjacent `.pdf.source.json` reports the same final URL at 2026-12-24T13:57:36.538842+00:00.
- SHA-256 `30d0c1c87773bd7ac7213d38ac7f56fbab266f9626b2a8387e2344905dc523c4`.
- Private offline reading only. Redistribution permission is unverified.
  The supplied digest matches. No independent origin authentication.
- Package Option Addendum dated 7-Oct-2025, p. 21, exact row
  `SN74LVCH8T245PW`, TSSOP (PW), 24 leads, 60 per tube.
- PW0024A outline and example board layout 4220208/A (Feb 2017),
  pp. 26-27. Height 1.2 mm maximum. See [frame and process notes](README.md#pw0024a).

## Electrical review

PW top view and pin functions, p. 3. A tracks VCCA and B tracks VCCB. OE and
direction controls reference VCCA. OE high puts both output banks in high
impedance. With OE low, DIR high sends A to B and DIR low sends B to A.

Table 7-1 (p. 14). Both rails 1.65 to 5.5 V. Active bus hold maintains
undriven data inputs, so avoid data pull resistors. It does not bias the
controls. Tie unused controls to VCCA or GND and pull OE up to VCCA for
transitions (pp. 1, 4-5, 13). Ground first, either rail order. Either rail
below 100 mV or disconnected isolates both ports. Release I/O drive before
disconnecting (pp. 13-14, 17).

Recommended supply ceiling 5.5 V (p. 4). Absolute maximum supply 6.5 V (p. 4).
See [rating limits](README.md#pw0024a).
