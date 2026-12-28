# INA193AMDBVREP

Texas Instruments SBOS400A, May 2007 revised September 2013, 25 pages.
Local input `inputs/doc/ina193a-ep.pdf` received 2026-12-26 UTC.
Publisher link in `inputs/doc/sources.txt` is
<https://www.ti.com/lit/ds/symlink/ina193a-ep.pdf>.
SHA-256 `663d4b4858b98065db8a4465687ef4bbd6260ccc877c3eb5bea0800a2c03a09f`.
Private reading copy. Redistribution permission unverified.

Pages 1-3 specify the five-pin EP monitor. OUT1 is a voltage output
referenced to GND2, with positive differential VIN+3 minus VIN-4.
V+5 supplies 2.7..18 V. Page 2 assigns 20 V/V to INA193A despite
the three family gains on p. 1. The p. 3 gain accuracy conditions
include 20..100 mV sense voltage. Check the low differential regime,
common mode and output headroom separately. D001 compares all annotated
nets to 18 V, including sense nets in the valid -16..80 V common-mode
range. It cannot validate differential stress.

Pages 2, 18 (11 Nov 2025) and 20 identify INA193AMDBVREP, DBV-5,
mark CCC, -55..125 C and 3000 per reel. No commercial substitution.
Drawing DBV0005A 4214839/K (08/2024), pp. 22-24, puts pins 1..3
down the left and 4..5 up the right in the p. 1 top view, y down.
The lead span 2.6..3.0, length 2.75..3.05, height 0.90..1.45,
pitch 0.95, five 1.10 x 0.60 pads and 2.60 row spacing in mm
match the existing `logic::SOT5P95X300X145N` and its 1.45 mm model.
The library uses square corners where TI shows typical R0.05.
Check mask and stencil tolerances with the assembler.
