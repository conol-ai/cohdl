# TI NGD0006A, LDE06A Rev A

LP2992ILD-5.0/NOPB, SNVS171L revised February 2025, pp. 3, 5, 23, 32, 43
of 44. <https://www.ti.com/lit/ds/symlink/lp2992.pdf>
Reading copy inputs/phase4/doc/ti-lp2992.pdf, source record dated
2026-12-24 UTC, SHA-256
`2c240dff2d391d67c23cd56246f9f7e9b0c2b9c8a387cf9d96c47f23b4d09ed1`.
No redistribution clearance or external CAD.

Use the 1:1 recommended pattern on p. 43. Orient from the electrical
top view on p. 3, with 1..3 left to right below the DAP. Rotate clockwise
to put 1 upper left and count y down. The numbered mechanical view
shows the underside, so reverse its vertical axis before that turn.
All dimensions in mm. Pitch 0.95. Six 0.50 by 0.35 leads with centres
at x = +/-(2.09 + 0.50)/2. The 2.09 arrows end on the inner edges.
Centre 1.20 by 1.92 thermal copper, assigned local number 7. Connect
to the same ground as pin 2. Each row clears this copper by 0.445.

Library choices include 0.05 NSMD relief (minimum web 0.345), dot at
pin 1, reference above, and 4.4 by 3.8 courtyard around the maximum
3.39 by 3.02 body.

**Mandatory board work (p. 23 §7.1.4).** Solder the DAP to ground
copper under the package. Include an array of plated vias in this
area to conduct heat to additional ground planes. The land and review
board have no vias and use full paste. Page 43 gives no via dimensions.
Agree on count, diameter, filling, capping, paste reduction and void
limits with the board shop and assembler before fabrication. Two vias
under the pad are the p. 5 test condition for 72.3 C/W. Recalculate
thermal performance for the actual board.
