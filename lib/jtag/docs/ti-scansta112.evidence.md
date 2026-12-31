# Texas Instruments SCANSTA112VS

SCANSTA112VS | <https://www.ti.com/lit/ds/symlink/scansta112.pdf>
SNLS161I (April 2013), 23 pages, addendum 2026-09-18. Supplied file
`inputs/phase3/doc/ti-scansta112.pdf.pdf` with adjacent
`ti-scansta112.pdf.pdf.source.json` dated 2026-12-24.
Measured SHA-256 `a1bace26a628d4592ca7b86d47f88e984db3703367be0a83781aef8a63d824fa` matches the supplied digest.
The URL is from that metadata. No independent download or authentication.
TI restricts reproduction and display on PDF p. 23. Redistribution
rights are unestablished (LIBRARY.md section 2, condition 1).
No binary or upstream CAD is included. Page numbers below count PDF pages.

## R01685 · SCANSTA112VS

The exact VS row on p. 16 is obsolete, TQFP (NEZ), 100 leads.
No substitution with VS/NOPB. Finish and MSL say to call TI.
No package quantity, solder process or availability is inferred.

Fig. 5 p. 5 and NEZ0100A p. 21 agree on the top view. With pin 1
lower left the four runs go right, up, left, down. Use
`qfp::TI_NEZ0100A` with 0.5 pitch, 15.2 row spacing and 1.2 mm
maximum height. The p. 4 ball map does not apply.

## Connection audit

Pages 3 and 5–8 describe seven local scan ports. MPselB1/B0
(MPselB1_B0) selects the master, the other backplane becomes LSP00.
SB/S is SB_S. Keep slot S0–7, ADDMASK, LSPsel0–6 and TRANS defined.
TRANS initializes the control bit at power-up. TLR_TRST controls
ports 0–5 in reset state, TLR_TRST6 controls 6. OE is active low.
RESET and test resets are active low. TRIST reports high impedance.

- Pins 1–25 carry address and mode signals plus rails.
- 26–50 carry B0 and B1. TDI is input. TDO, TMS, TCK and TRST
  on both ports are I/O, including sampled TDO during interrogation.
  The TCK inputs have no pull-ups. Check bus ownership across modes.
- 51–75 include reset controls, LSP01 with pass-through signals,
  LSP02 and TDI03. 76–100 complete LSP03–06. Local TDI is input
  and local TDO/TMS/TCK/TRST drive out. Note reversed data order
  on 90–91 and the clock after reset on 79–80.
- In every decade VCC ends in 3 and GND ends in 8. The 100 pins
  comprise 20 supply contacts, 37 inputs, 8 I/O and 35 outputs.
  Require explicit handling even for unused outputs. Keep unused
  inputs defined. Check tri-state timing separately.

Page 9 gives VCC 3.0–3.6 V and signal range 0 to VCC.
The 4.0 V stress limit is outside operating conditions.
