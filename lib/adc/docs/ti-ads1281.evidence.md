# Texas Instruments ADS1281IPW (R01416)

SBAS378D (2010-06), 51 PDF pages. ADS1281IPW source URL recorded by the supplied metadata: <https://www.ti.com/lit/ds/symlink/ads1281.pdf>.
Offline input inputs/phase2/doc/ti-ads1281.pdf with
ti-ads1281.pdf.source.json dated 2026-12-24. Measured SHA-256
e7708c8998f267c196381449941bde471346781cee9001737acd7ed30fb96cc4.
No independent retrieval. TI's notice on PDF p. 51 prohibits other
reproduction and display. Redistribution rights are unestablished, so
only this record ships (LIBRARY.md section 2, condition 1).

## Order and land

The 2025-11-11 addendum on PDF p. 44 lists ADS1281IPW in a 60-piece
tube and ADS1281IPWR on a 2000-piece reel. Only the tube order is modeled.
No stock or supplier claim.

PDF pp. 48–50 show PW0024A, 4220208/A (February 2017).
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

- Pages 3–5. AVDD relative to AVSS 4.75–5.25 V, AVSS −2.6 to 0 V,
  DVDD 1.65–3.6 V. D001 compares a single 5.25 V ceiling to annotated
  nets. Check spans, lower digital limits and input common mode separately.
  Differential full scale is ±(VREFP − VREFN)/2. Keep AINP and AINN
  within AVSS − 0.1 to AVDD + 0.1 V. Respect the reference limits on p. 4.
- Pages 5, 13–14, 20–23. PINMODE high selects pin control with pulse
  synchronization on RESET (20). With MOD low, 7 selects phase, 8 and 9
  select rate and 10 enables HPF. With MOD high the filter is bypassed.
  Page 5 assigns SYNC to 10 in this case while p. 20 summarizes pin 10
  as HPF and 20 as sync. Keep both inputs defined. Confirm synchronization
  timing with TI before relying on pin 10 in pin-controlled bypass.
- PINMODE low enables register control. Pin 5 becomes SPI DIN, 10 SYNC,
  20 active-low RESET (minimum two CLK periods low). SCLK idles low,
  DIN samples on rising edges and DOUT changes on falling edges.
  DRDY falling indicates data. PWDN low powers down. MFLAG high flags
  over-range. In either control mode the modulator stream drives 7–9
  (MCLK = CLK/4, M1, M0), selected in registers by CONFIG0 FILTR = 00.
  Otherwise all three are inputs. In filtered register mode tie unused
  inputs to DVDD or ground. Review startup, reset and any transitions
  for floating inputs and contention with straps or external drivers.
- Pages 5, 13, 23, 34. Connect DOUT (4) for filtered conversion data.
  Register control resets to CONFIG0 FILTR = 10 (sinc + LPF). In that
  state pins 7–9 are inputs and DRDY signals readiness only. Omitting
  DOUT loses the readout path. For a design using only the raw stream
  on 7–9 (MOD high in pin control or FILTR = 00 in register control),
  use `nc: adc1.DOUT` only if no serial readback is needed, including
  register reads.
- Pages 5, 12–13, 38. MFLAG (11) reports modulator over-range in both
  control modes. Use `nc: adc1.MFLAG` only after deciding to forgo that
  indication. Figure 57 routes each converter's DOUT and MFLAG to the
  FPGA. Synchronized converters can use a single DRDY source, so DRDY
  (3) remains optional. Do not tie the DRDY outputs together. CoHDL
  requires a net or explicit `nc` for DOUT and MFLAG. Verify the actual
  mode, receivers and termination on the board.
- Pages 5, 23, 37–38. Fit 1 µF from BYPAS to ground (the symbol on
  the drawing is microfarads). Below 2.25 V tie BYPAS to DVDD as well.
  At or above 2.25 V leave that tie open. Bypass supplies and reference
  at the pins. Keep digital currents away from the front end and use
  DGND 12 as the key ground point. Connect all three DGND terminals.
