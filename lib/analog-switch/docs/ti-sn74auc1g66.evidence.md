# SN74AUC1G66DBVR

Texas Instruments SCES386L, March 2002 revised July 2009, 24 pages.
Local input `inputs/doc/sn74.pdf` received 2026-12-26 UTC. Publisher
link recorded in `inputs/doc/sources.txt` is
<https://www.ti.com/lit/ds/symlink/sn74auc1g66.pdf>.
SHA-256 `b7ceacb7d16ea8fbd5b531626a3f85dd7d1c0381545682c61c4bf0ecb7a743a5`.
Private reading copy. Redistribution permission unverified.

Pages 1-3 give the DBV top view and function table. A1 and B2 form
a single bilateral channel. C4 high closes it and low opens it.
There is no inversion or implied direction. Keep the entire signal
between GND3 and VCC5. Use the p. 3 control thresholds at the actual
supply (0.8..2.7 V). The control input allows up to 3.6 V. D001 uses
the supply limit on all pins. Off leakage under power gives no assurance
of isolation without power. Check sequencing and external drive separately.

Pages 2, 11 (7 Oct 2025) and 13 identify the exact 3000-piece DBV reel.
Drawing 4214839/K (08/2024), pp. 15-17, is DBV0005A. Read from
above with y down, pins 1..3 descend the left edge and 4..5 ascend
the right. The 2.6 row span, 0.95 pitch and five 1.1 x 0.6 lands match
`logic::SOT5P95X300X145N`. The body is 2.75..3.05 along the rows,
tip span 2.6..3.0 and height 0.90..1.45 mm. Its existing 1.45 mm
envelope fits. Square corners are the library process choice in place
of the example's typical R0.05. Confirm mask, paste and assembly process.
