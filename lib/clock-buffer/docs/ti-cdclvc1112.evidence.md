# Texas Instruments CDCLVC1112PW (R08540)

SCAS895B (2017-02), 37 PDF pages. CDCLVC1112PW source URL recorded by the supplied metadata: <https://www.ti.com/lit/ds/symlink/cdclvc1112.pdf>.
Offline input inputs/phase2/doc/ti-cdclvc1112.pdf with
ti-cdclvc1112.pdf.source.json dated 2026-12-24. Measured SHA-256
7b5ccb44b8bc0016ad2ccc11335aaed807d6dd04dce0078dc0ea0fc196be7820.
No independent retrieval. TI's notice on PDF p. 37 prohibits other
reproduction and display. Redistribution rights are unestablished, so
only this record ships (LIBRARY.md section 2, condition 1).

## Order and land

The 2025-11-10 addendum on PDF p. 17 lists CDCLVC1112PW in a 60-piece
tube and CDCLVC1112PWR on a 2000-piece reel. Only the tube order is modeled.
No stock or supplier claim.

PDF pp. 34–36 show PW0024A, 4220208/A (February 2017).
Body 7.7–7.9 by 4.3–4.5 mm, span 6.2–6.6 mm, height 1.2 mm maximum.
The board example has 24 lands 1.50 by 0.45 mm on 0.65 mm pitch,
5.80 mm between rows. No exposed pad or drill. Map top-view coordinates
(right, down) about center to (down, -right) for
soic::TSSOP24P65_TI_PW0024A. Pad 1 is at (-3.575, 2.900) mm,
12 at (3.575, 2.900), 13 at (3.575, -2.900), 24 at (-3.575, -2.900).

Library choices include rectangular corners in place of typical R0.05,
an 8.4 by 7.8 mm courtyard, a pin-1 dot and nominal copper-sized paste.
Check reference visibility, mask expansion (TI prefers NSMD) and stencil
release with fabrication. TI illustrates 0.125 mm stencil thickness.
The existing generated STEP uses maximum height. Individual heights
remain unknown in the generated inventory. Human review is pending.

## Electrical review

- Pages 3–5, 10. Use the 1112 top view. Connect all five VDD and
  all five GND terminals. Pin 2 (1G, G1 in source) asynchronously
  enables all twelve noninverting outputs when high. A low forces
  every output low. Unused Y outputs can be left open.
- Section 6.3 gives two windows. At 2.3–2.7 V the clock limit is
  180 MHz with minimum pulse width 2.75 ns. At 3.0–3.6 V it is
  250 MHz with 1.8 ns minimum. Input slew 1–4 V/ns. D001 sees only
  3.6 V and cannot check the gap, thresholds or timing.
- Pages 11–12. Match source termination to line and load. Use one
  nearby low-ESR high-frequency bypass per supply terminal (e.g.
  five 0.1 µF capacitors), with short loops. Check voltage drop if
  adding the optional low-resistance supply bead.
