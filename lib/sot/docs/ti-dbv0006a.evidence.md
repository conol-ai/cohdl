# TI DBV0006A, drawing 4214840/G (08/2024)

TI SBVS050N, May 2004 revised August 2026, 39 physical pages.
<https://www.ti.com/lit/ds/symlink/tps3808.pdf> recorded 2026-12-24 UTC
in the source metadata beside the reading copy `inputs/phase4/doc/ti-tps3808.pdf`.
SHA-256 `b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83`.
Redistribution rights unverified. No external CAD used.

Page 36 shows a 2.6..3.0 lead span, body 1.45..1.75 across the
rows by 2.75..3.05 along them, lead widths 0.25..0.50 and overall
height 0.90..1.45 mm. Page 37 gives six 1.10 by 0.60 exposed lands
with typical radius 0.05 at 0.95 pitch on 2.60 centres. Use that
top view, +x right and +y down, 1 at upper left, 1..3 descending
and 4..6 ascending. No holes, exposed centre pad or special keepout.

The new variant preserves the corner radius and uses TI's preferred
non-solder-mask-defined option. Choose 0.05 mm expansion per edge
within the 0.07 maximum, leaving a nominal 0.25 mask web. Retain
full paste per p. 38 (0.125 stencil example). Confirm fab registration
and stencil release separately. The square-corner lands in dcdc and
load-switch have a different mask policy and 0.20 lateral courtyard
margin. Their geometry stays frozen. Here the 4.8 by 3.8 courtyard
leaves 0.55 beyond copper in x, admits the pin-one dot and clears
the maximum moulding length by 0.375 per end before flash. Reference
above the body. These clearances are library choices.

## TPS3808 model correction, 2026-12-27

Rechecked the private reading copy `inputs/odmould/doc/ti-tps3808.pdf`
against the digest above and the supplied manifest. The historical TI
URL identifies the manual. This check was offline. The source remains
rung 4, with no right to redistribute the PDF established.

On p. 36 the side view measures (1.1) between the mould faces. Note 1
makes this a reference dimension. The 1.45 maximum runs from the seating
plane to the top. The former 0.075..1.45 solid made the mould 1.375
thick. Use 0.075..1.175 for exactly 1.10, retaining the prior stand-off.
The five orders on pp. 19–22 still require **1.45 mm** clearance before
assembly allowances. The STEP is 0.275 mm shorter than that limit.

The p. 36 end view shows a 0.25 gauge plane and a 0..8 degree typical
foot angle. Use a level seat. In absolute x the seat spans 0.95..1.40
and the upright 0.95..1.10, replacing the old flat strips. The square
section at the gauge plane has its inner edge 0.45 from the toe. Each
seat lies inside the p. 37 land (0.75..1.85), with 0.1125 to either
long edge. These are model choices. TI does not dimension the entry
height or the bend radii here.
