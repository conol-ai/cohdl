# Samtec BCS-108-L-S-PE pass-through socket

R03687 uses `connectors::headers::samtec_bcs_pe::CON_SAMTEC_BCS_108_L_S_PE`.
The [source manifest](README.md#samtec-bcs-single-row-pass-through)
records the three private copies, pages, restrictions and digests.

## Order and contact path

F-226 p. 1 and CK sheet 1 Table 1 give eight positions, single row,
SSM-XX-S with C-166-10-X phosphor bronze contacts. L selects 10 microinch
selective gold in the contact area and matte tin tails. CK note 7 puts
eight positions in tube packaging. No polarized position is specified.
PE admits a post from the top and provides a path through the board.
Bottom entry requires the separate BE suffix. Placing this order on
the reverse face still requires entry from its own component side.

CK sheet 2 Fig. 4 shows the tail leaving the side of the socket,
turning outwards below the housing and down through the board.
Adjacent positions alternate sides. The two outlines in section
represent alternating tails across the row. Each position has one
signal and one clear passage for a mating post. Keep all eight
passages open and reserve space on the opposite face for both
protruding posts and solder tails. Verify actual post diagonal,
registration, board thickness and solder clearance with the mate.

CK gives .20 inch across the tail rows and .128 ±.010 inch projection
(2.9972 to 3.5052 mm). The .176 inch on sheet 3 is before forming.
Use the PE-specific .293 inch seated height REF (7.4422 mm) in Fig. 4
in preference to the common .290 catalog illustration. Maximum height
is unknown. The .100 inch housing width REF reaches only 1.27 mm
from centre. Even the nearest copper starts at 1.69 mm. A solid housing
misses all eight lands and closes the post paths. No body is supplied
pending a dimensioned seated section with terminal width, thickness,
bend radii and channel clearances. Do not scale the assembly views.

## Numbering and land

Look down from the component side. CK sheet 1 places 01 on the left
in the single-row plan. Note 6 points the first tail up. Reflect the
PE underside detail vertically to recover that view, retaining the
left end. Layout B sheet 6 Fig. 6 independently shows the stagger and
passage row without numbering. For i = 1 through 8, in mm with +Y down,
X = (i − 4.5) × 2.54 for both holes, passage Y = 0 and tail Y = −2.54
for odd i or +2.54 for even i. End span 17.78, tail separation 5.08.
The eight `mount_hole` indices identify passages only. There are no
additional fixing holes.

Use Fig. 6 inch dimensions for the board. Finished .028 inch PTH
converts to 0.7112 mm and .040 inch NPTH to 1.016 mm. The bracketed
metric values are rounded. Confirm drill compensation and finished
fit with the fabricator. Each passive pin needs a net or explicit NC.

Library choices follow the existing BCS 1.70 mm through copper with
a square first pad, round others, 0.4944 mm nominal radial ring and
a silk dot above P1. The nominal web from copper to the central bore
is 2.54 − 0.85 − 0.508 = 1.182 mm. The centred 22.86 × 9.20 mm
courtyard leaves 1.21 mm beyond the tail copper in Y and 1.27 mm
per end beyond the nominal 20.32 mm strip. CK sheet 1 gives +0/−.005
inch moulded or ±.010 cut length tolerance and .015 maximum cut flash.
Check end clearance and the mating stack in the actual installation.

## Operating conditions

F-226 p. 1 gives −55 to +125 °C and 4.34 to 7.24 mm insertion from
the top. With TSM the PE rating is 495 VAC / 700 VDC. The two-powered-
position ratings are 5.0 A per pin with TSM and 4.6 A with TSW.
No unconditional current or voltage limit follows for eight loaded
positions. D001 cannot qualify the assembly.
