# Amphenol MUSBRM1C1M0

Checked [P-MUSBR-M1C1-XX](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/p-musbr-m1c1-xx.pdf)
revision F, EAR 14747, 2019-07-31, sheets 1 and 2 on 2026-12-18.
The copy inspected via the distributor has SHA-256
`61ecb73c01ee1fd32917618eb40fd873bb7d7471d466e481496acd518747474b`.
Its linearization hints caused qpdf warnings. A local rewrite passed
qpdf and both rendered sheets matched the original byte for byte at
1470 px. The hash above identifies the original. Keep the drawing
external under LIBRARY.md section 2 condition 1. Check the title block
and [Amphenol terms](https://www.amphenol-cs.com/terms-conditions)
before using or sharing the source.

## Selection and contacts

[MUSBRM1C1M0](https://www.amphenol-cs.com/product/musbrm1c1m0.html)
selects the 24-pole right-angle receptacle with M2.5 × 0.45 threads
and no dust cover. The vertical M5 has different stakes. Use the
revised tails covered by [PCN-C1409](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/321/PCN-C1409_MUSBR-M_Tail_Length.pdf),
page 1. Its M1 drawing on pages 2 and 3 is revision E. Revision F
controls this land and includes the two hatched regions.

Sheet 2 views the component side, with the edge toward +Y. Row A
runs A1 at X = −5.725 to A12 at +5.725. Row B runs B12 at
−5.35 to B1 at +5.35. Their outer Y coordinates are −1.325
and +1.325. A5, A8, B5 and B8 step inward by 0.80. Keep CC1
and CC2 separate. Join each USB 2.0 polarity at its matching
contacts. Route the six G holes as one midplate return and
the two shell stakes as one shield return. These pin groups carry
no guarantee of isolation. Follow sheet 1 note 3 on combined
current, including returns. Do not assume a voltage or protocol
rating from the presence of the connector.

## Holes and routing

All dimensions are mm. Use 30 finished Ø0.53 ±0.05 holes in
Ø0.93 ±0.05 round lands. G1 through G6 lie on Y = 0 at
X = ±4.95, ±3.85 and ±2.75. The closest nominal copper
gap is sqrt(0.75² + 0.80²) − 0.93, about 0.167. The drawing
gives a Ø0.13 positional zone and basic hole locations.

The shell stakes at X = ±8.90 take plated 0.95 ±0.05 by 3.15 slots
parallel to Y. The 1.35 by 3.55 copper uses the width of the hatch
and the round lands' 0.20 nominal ring as a library choice. Confirm
the annulus, finished slots, 0.70 by 2.50 shell tails, mask webs and
spacing with the fabricator. Preserve plating in CAM.

Keep signal traces out of both 1.35 wide strips from Y = −2.50
to the PCB edge on every layer. `routing_keepout` conservatively
blocks all tracks, vias and pours there on the mounting face.
The stakes remain legal. Connect them from the other face or
plane in accordance with the grounding design. Review inner and
opposite layers separately. IPC-2581 export is disabled here
until the routing restrictions can be preserved.

## Board and panel

Supply an actual DXF profile and fixed placement. Keep the land
core on the board and the whole 24 wide region from Y = +6.93
through +12 clear of stock. Check drill-to-edge, copper-to-edge
and fastener clearance independently. The review coupon uses an
edge at +6.50 and a 1.60 stack as examples. Allow for the
2.60 ±0.30 contact tails and the nominal 2.75 shell tails. Check
solder protrusion and underside access on the chosen stack.

Use the panel drawing on sheet 2. The 10.55 by 5.55 cutout
has R1.25 corners and an axis 3.15 above the board. The two
Ø2.80 ±0.08 clearances are 18.50 apart. Check 5.00 thread
depth, panel thickness, fastener stack, seal and insertion
space on the enclosure. The 23.50 ±0.25 by 8.80 ±0.25 flange
is modelled at nominal width and maximum height, with the axis
held at nominal. Depth is 14.95 REF. Only the area beyond the
edge extends below the board. The [insert](README.md#type-c-model-dimensions),
nose corners, bores and standoffs are schematic. The solid does
not establish seal compression or certify interference margins.
