# TPS3700DDCR

Texas Instruments SBVS187G, February 2012 revised February 2019, 27 pages.
Local input `inputs/doc/tps3700.pdf` received 2026-12-26 UTC.
Publisher link in `inputs/doc/sources.txt` is
<https://www.ti.com/lit/ds/symlink/tps3700.pdf>.
SHA-256 `3bb7daed20b154bf22ded78e23269c6437eb587400b89bce0f543813df94ebf0`.
Private reading copy. Redistribution permission unverified.

Pages 1, 4-6, 11-12 specify the DDC top view and thresholds.
GND2 and VDD5 take 1.8..18 V with 0.1 uF local bypass. Keep INA+3
and INB-4 in 0..6.5 V, including divider loading. D001 checks only
the 18 V device limit. OUTA1 sinks below the falling threshold and
releases above the rising threshold. OUTB6 sinks above the rising
threshold and releases below the falling threshold. Typical falling
and rising values are 394.5 and 400 mV. Both outputs are open drain.
Use pull-ups (up to 18 V), allow for startup and check the POR region
before relying on either state. Wired-OR is described on p. 11.
CoHDL reports D004 if the two outputs share a net.

## DDC mapping

Pages 23 and 25 identify TPS3700DDCR, PXVQ, DDC six-pin thin SOT-23,
3000 per reel, Q3. DDCR2 has different marking and orientation.
Use p. 4's DDC column, never the adjacent DSE view. This PDF omits
the mechanical drawing. The mapping uses TI's package code DDC,
lead count 6, p. 1 nominal 2.90 x 1.60 body and p. 4 numbering.

The separate TI DDC0006A drawing 4214841/E (08/2024) is in
`lib/dcdc/docs/ti-tps563201.pdf`, SLVSD90B, revised September 2024,
30 pages, [mechanical reference](README.md#mechanical-reference),
SHA-256 `febf49b5db77946430756d8031787d51da635899ac73c150beb0e69a0c12930d`.
Pages 25-27 give a thin 0.70..1.10 high DDC, the same nominal body,
six pins, and example copper and stencil. This package-level match
does not establish the drawing revision for a specific production lot.

On p. 26 pins 1..3 run down the left and 4..6 up the right, positive
y down. The six 1.10 x 0.60 pads have 0.95 pitch, row spacing 2.70
and typical corner radius 0.05 mm. Keep that radius. The existing
dcdc pattern has square corners and 0.20 lateral margin. This TI
variant has a 4.30 x 3.60 courtyard to clear 3.80 copper span and
3.05 maximum body length by at least 0.25 per side. Mask and
paste are full pad projections. Check process tolerances separately.
