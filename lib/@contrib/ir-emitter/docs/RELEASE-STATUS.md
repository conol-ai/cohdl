# Release status: `@contrib/ir-emitter` 0.2.0

This version carries a layout constraint. No body is attached.

## This package's lands

The package has one land awaiting a placement datum.

Pending (rear-edge offset and optical direction): `FP_VSMY14940_3P0X2P51mm`.

## Optical axis unresolved

The copper, pin numbering and electrical declaration are unchanged.
Check existing placements against the deeper courtyard. Move any overlapping
parts and reserve the optical path separately. The footprint does not
specify which side faces the receiver. Confirm the cathode and lens on
a physical sample or a dimensioned assembly drawing before use.

Doc 84209 Rev. 1.6 p. 5 shows 2.51 mm overall depth, 1.10 mm substrate
depth and a 1.40 mm pad depth. Let `r` be the distance from the row to
the back edge, with the lens facing away from it. Requiring the full
terminal **depth** on copper gives `B − 0.70 ≤ r ≤ 0.70`, where `B` is
the actual substrate depth. At nominal dimensions this means 0.40–0.70 mm.
The tip then reaches 1.81–2.11 mm, beyond the old 1.55 mm boundary at
both extremes. The lateral contact is partial by design, with nominal
overlap of 0.60 mm across X at each end.

For the fixed CAD pads, use the independent worst limits of the
drawing's ±0.10 mm package dimensions. The greatest reach under this
condition is `2.61 − (1.00 − 0.70) = 2.31` mm. Reserve 0.25 mm more
on each side of the row, as the land view does not label polarity.
The resulting 4.10 × 5.12 mm rectangle is a layout constraint. It does
not bound placement or board fabrication error and does not imply that
the terminal will centre during reflow. A drawing tying the terminal
back edge to the copper and identifying the cathode in the land view
is still required to fix a 3D position.
