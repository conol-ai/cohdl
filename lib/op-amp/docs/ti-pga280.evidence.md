# Texas Instruments PGA280AIPW (R09272)

SBOS487B (2020-03), 50 PDF pages. PGA280AIPW source URL recorded by the supplied metadata: <https://www.ti.com/lit/ds/symlink/pga280.pdf>.
Offline input inputs/phase2/doc/ti-pga280.pdf with
ti-pga280.pdf.source.json dated 2026-12-24. Measured SHA-256
99dd350b2255f666877d8d91efd3b694cc097cb5021f266311d8a30d441b9051.
No independent retrieval. TI's notice on PDF p. 50 prohibits other
reproduction and display. Redistribution rights are unestablished, so
only this record ships (LIBRARY.md section 2, condition 1).

## Order and land

The 2025-11-09 addendum on PDF p. 42 lists PGA280AIPW in a 60-piece
tube and PGA280AIPWR on a 2000-piece reel. Only the tube order is modeled.
No stock or supplier claim.

PDF pp. 47–49 show PW0024A, 4220208/A (February 2017).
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

- Pages 3–6, 39–40. VSP − VSN 10–36 V, VSOP − VSON and DVDD − DGND
  each 2.7–5.5 V. Separate input, output and logic supplies permit
  level shifting without galvanic isolation. D001 checks only 36 V.
  Check all differences and headroom independently. The specified
  temperature range on p. 6 ends at 105 °C despite the ordering row
  extending to 125 °C.
- Keep VSN lowest. DGND and VSON must stay at or above VSN.
  Allow at least 1 V from DVDD to VSP and 1.5 V from VSOP to VSP
  for the specified output range. Keep VSON below VSP − 5 V and
  VOCM below VSP − 2 V, within VSON + 0.1 to VSOP − 0.1 V.
  Use external Schottky protection from VSN to VSON and DGND
  (see Fig. 70 for polarity). Limit high-voltage rise and fall to
  less than 1 V/µs. TI suggests RC filtering with 15–22 ohm series
  resistors. Check drops and decouple noisy DVDD.
- Pages 3, 16, 21. Drive VOCM near output midsupply. Use INP1/INN1
  for the signal, select the auxiliary pair only when connected.
  Prefer both VOP/VON. Single-ended operation may leave either unused
  output open. Check swing on both and connect at least one externally.
- Pages 3, 24, 31, 34. CS is an active-low SPI input. The pin table
  and register 8 DIR[6:0] identify seven GPIOs despite section 7.4.1
  saying six. Reset makes all seven unterminated CMOS inputs. Require
  connections to cover reset, bias unused inputs externally and verify
  direction before using push-pull, active-low ECS or special functions.
  Check for contention during reconfiguration. Minimize digital activity
  during precision measurements.
- Pages 3, 24–25. SDO (14) is the SPI data output. During an extended
  chip select (ECS) transfer, CS stays low while the selected peripheral
  uses the bus. The PGA280 puts SDO in high impedance and requires
  external termination during that transfer. This condition alone does
  not establish a termination requirement for every standalone use.
  Mark an unused SDO explicitly with `nc: amp.SDO` only after checking
  that the design needs neither readback nor the ECS connection.
- Pages 7, 25. Directly sharing the return line requires every inactive
  output to be high impedance. Check mutually exclusive drive, bus bias
  and release timing for every participant. Section 6.3 specifies at
  most 25 ns from CS rising to SDO high impedance at −40 to +105 °C,
  DVDD 2.7–5.5 V and 20 pF on SDO. This does not specify the delay
  into ECS while CS stays low. CoHDL reports D004 for multiple outputs
  on one net even with mutually exclusive selects. Neither a net nor
  an explicit `nc` verifies physical termination or bus timing.
