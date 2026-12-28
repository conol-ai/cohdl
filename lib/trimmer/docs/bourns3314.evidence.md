# Bourns 3314G top-adjust trimmers

[Bourns 3314, 4 mm Square Trimpot Trimming Potentiometer](https://www.bourns.com/data/global/pdfs/3314.pdf),
Rev. 07/24 (p. 6), seven pages. SHA-256
`dbc1069b1f0b3adf3a45fa3cefede304ab7898b223724f6190234b5ec142d59b`.
[Source policy and capture](README.md). Page numbers count from the first PDF page.

## Ordering

Page 6, How To Order and Standard Resistance Table, read with the common
slot views on p. 1. Style G has surface-mount gull wings. Options 1 and 2
carry the standard marking. Reverse marking would require 3 or 4. Suffix E
means embossed tape, 500 pieces per 7-inch reel for style G, MSL-1 (also
pp. 2 and 4). These are catalog combinations, with no stock or supplier claim.

| Bourns MPN | Code | Nominal ohms | Slot | Footprint |
|---|---|---:|---|---|
| 3314G-1-101E | 101 | 100 | Straight | FP_Bourns_3314G_1 |
| 3314G-1-102E | 102 | 1000 | Straight | FP_Bourns_3314G_1 |
| 3314G-1-103E | 103 | 10000 | Straight | FP_Bourns_3314G_1 |
| 3314G-1-201E | 201 | 200 | Straight | FP_Bourns_3314G_1 |
| 3314G-1-502E | 502 | 5000 | Straight | FP_Bourns_3314G_1 |
| 3314G-2-501E | 501 | 500 | Cross | FP_Bourns_3314G_2 |

## Ratings and use

Page 1, Electrical and Environmental Characteristics. Sealed single-turn
cermet, standard tolerance ±20%, temperature coefficient ±100 ppm/°C,
end resistance at most the greater of 1% and 2 ohms, contact resistance
variation 3% or 3 ohms. Nominal adjustment is 210° electrically and 240°
mechanically (p. 2). The initial wiper setting is listed as 50% of actual
total resistance ±10% (p. 2). Do not rely on an exact midpoint.

Operating range −55 to +125 °C. Power Rating gives 250 mW at 70 °C,
zero at 125 °C and a 300 V ceiling for G. D001 uses the
[nominal full-track limit](README.md#full-track-voltage-on-rv-orders)
on RV orders. Check the differential voltage and actual dissipation
separately. For example, 5 V across an unloaded nominal 100 ohm track
dissipates 250 mW, rising to 312.5 mW at 80 ohms. Check the loaded
segments, wiper current and temperature for the application. No wiper
current limit or interpolated power curve is inferred. The insulation
and dielectric tests give no extra operating margin.

## Terminal and land map

Page 4, circuit symbol under Product Dimensions, and p. 1, 3314G-1
numbered face and common G-1/G-2 views. Turning clockwise from the
adjuster side moves 2 toward 3. Account for all three passive contacts
and explicitly mark an unused contact nc. Coordinates in mm, centred
between rows, looking at the adjuster with the B mark upper left and
+Y down. The underside and adjacent unnumbered Recommended PCB Layout
put the pair above the single lead. Reverse Y to align with the numbered
face. Preserve the left/right assignment from that face on both variants.
For a back placement the board tool handles mirroring.

| Pad | Contact | X | Y | Rectangular copper |
|---|---|---:|---:|---|
| 1 | CCW end, lower right | +1.15 | +2.75 | 1.30 × 1.30 |
| 2 | Wiper, upper centre | 0 | −2.75 | 2.00 × 1.30 |
| 3 | CW end, lower left | −1.15 | +2.75 | 1.30 × 1.30 |

Page 1 specifies row spacing 5.50 and paired **land** pitch 2.30.
Paired **lead** pitch is 2.35, nominally 0.025 outward per lead.
Widths are 0.80 ±0.10 for the pair and 1.30 ±0.10 for the wiper.

## Assembly and model limits

Page 1, G face, underside and side, general tolerance ±0.25 mm.
The 4.50 square case has a 5.00 overall lateral extent and a 6.20
tip span. Seating height 2.55 gives 2.80 maximum before assembly
allowances. Common drive views give 2.45 length for straight and
2.41 for cross, both 0.51 wide and 0.51 deep. Allow access along the
rotor axis from the populated side, including below the PCB for back
placements. Check the H-90 tool (p. 2) and enclosure separately.
The sheet provides no tool sweep envelope.

The two generated STEP envelopes use nominal plan dimensions and maximum
height. They fill the lateral envelope down to the seat, with a centred
drive recess at a reference angle. Flat toe solids use 0.60 typical reach
and 0.20 typical thickness, spanning 2.50 to 3.10 from centre on each side.
The drawing allows a 5° lead angle. The model omits bends, tilt, markings,
solder and rotor detail. It cannot establish coplanarity or fit at tolerance
extremes. Colours distinguish solids only.

Library choices include the pin 1 dot, 6.60 × 7.60 courtyard and reference
5 mm above centre. Half extents 3.30 and 3.80 cover the maximum centred
part (2.625 and 3.225) and outer copper (1.80 and 3.40). The courtyard
does not reserve driver access. Default SMD mask and paste layers follow
the pads with board rules applied at export. The G layout specifies no
separate stencil design. Confirm mask expansion, stencil thickness and
apertures, toe and heel fillets, lead seating, reflow and access with the
assembler before fabrication.
