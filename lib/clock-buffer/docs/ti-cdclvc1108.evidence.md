# Texas Instruments CDCLVC1108PW

CDCLVC1108PW | <https://www.ti.com/lit/ds/symlink/cdclvc1112.pdf>
SCAS895B (February 2017), 37 pages, addendum 2025-11-10. Supplied file
`inputs/phase3/doc/ti-cdclvc1112.pdf` with adjacent
`ti-cdclvc1112.pdf.source.json` dated 2026-12-24.
Measured SHA-256 `7b5ccb44b8bc0016ad2ccc11335aaed807d6dd04dce0078dc0ea0fc196be7820` matches the supplied digest.
The URL is from that metadata. No independent download or authentication.
TI restricts reproduction and display on PDF p. 37. Redistribution
rights are unestablished (LIBRARY.md section 2, condition 1).
No binary or upstream CAD is included. Page numbers below count PDF pages.

## R08539 · CDCLVC1108PW

Pages 16 and 21 select the PW tube order, 90 per tube. Pages 3–4
give the 1108 column and PW16 top view. In order, pads 1–8 are
CLKIN, 1G, Y0, GND, VDD, Y4, GND, Y6. Pads 9–16 are Y7, VDD, Y5,
GND, Y2, VDD, Y3, Y1. Connect every supply pad. 1G (G1 in source)
is asynchronous and drives all outputs low when low. Page 10 allows
unused outputs to float. Pages 1 and 5 give 180 MHz at 2.5 V
(2.3–2.7 V) and 250 MHz at 3.3 V (3.0–3.6 V). The gap between
supply bands requires a separate check. The absolute limit is 4.6 V.

Pages 22–24 give PW0016A 4220204/B (December 2023).
`soic::TI_PW0016A_4220204B` turns the top view counterclockwise
90 degrees about center. Pin 1 starts at (−2.275, 2.9) mm,
8 ends at (2.275, 2.9), 9–16 return at y = −2.9. Pitch 0.65,
copper 0.45 by 1.50, height 1.2 maximum. No EP or drill.
