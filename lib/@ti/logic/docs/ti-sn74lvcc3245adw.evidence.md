# R12420 · SN74LVCC3245ADW

Texas Instruments SCAS585R, November 1996 revised May 2026, 32 pages.
SN74LVCC3245ADW <https://www.ti.com/lit/ds/symlink/sn74lvcc3245a.pdf>
Private reading copy `inputs/phase3/doc/ti-sn74lvcc3245a.pdf`, 1151022 bytes,
SHA-256 `7db28552f9c968692adc932e508b7c72ced88e5e61ca44ba61b8f6293fc81100`.
The adjacent .pdf.source.json reports this final URL on 2026-12-24
at 13:57:31 UTC. Hash verified offline. Origin not independently
authenticated. Redistribution rights unestablished, so the PDF stays out.

The 7 October 2025 addendum p. 19 and tube table p. 23 identify
SN74LVCC3245ADW, SOIC DW, 24 leads, 25 per tube. Page 3 explicitly
shares the pin table with PW. VCCA 1, DIR 2, A1–A8 3–10, GND 11–13,
B8–B1 14–21, active-low OE 22, NC 23 (leave open), VCCB 24.
With OE low, DIR high sends A to B, low sends B to A. Hold OE high
for isolation. Controls reference A (pp. 1, 13).

Pages 4–5 give VCCA 2.3–3.6 V and VCCB 3–5.5 V. Absolute supply
maximum 6 V. Check each bus against its own rail and use the matching
thresholds. D001 cannot enforce the lower A ceiling. Bias unused inputs,
connect ground first and bypass both rails locally (pp. 15–16).

DW package drawing 4040000-5/G and land 4209202-5/F on pp. 29–30.
See `soic::TI_DW24_4209202_5F`. Check the separate mask and paste
openings and confirm stencil design before assembly.
