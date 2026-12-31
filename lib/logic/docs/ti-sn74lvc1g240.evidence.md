# Single inverting three-state driver

SN74LVC1G240DBVT — <https://www.ti.com/lit/ds/symlink/sn74lvc1g240.pdf>, SCES305M, August 2026.
Physical pages below refer to the supplied 42-page reading copy
`inputs/phase4/doc/ti-sn74lvc1g240.pdf`, SHA-256
`44c6414940caef3c115fa8fb1b7705cb2d5e39695f478f771221f798864cdcba`.
No live retrieval or authentication. In the logic batch with ti-sn74lvc1g32.pdf,
section 2 conditions 2, 3 and 4 do not apply.

The adjacent ti-sn74lvc1g240.pdf.source.json records the TI URL and
2026-12-24 13:55:01 UTC capture. Section 2 condition 1 applies to
shipping this copy. The Important Notice and Disclaimer (p. 42,
updated 10/2025) includes datasheets in paragraph 1. Paragraph 3
limits use to application development with the described TI products
and states "Other reproduction and display of these resources is
prohibited." Bundling copies for general registry distribution falls
outside that development use. No separate permission established.
Retain only this evidence and recheck rights before publication.

K12362 (R12362, Standard Logic row 688) uses the literal Part Number.
Page 19, 7 October 2025 addendum, lists this exact row as Active,
Production, DBV SOT-23 five pins, 250 small tape and reel, -40 to
125 C. Pages 22 and 24 confirm 250, with multiple packing configurations
and Q3 pin one on p. 22. This is an independent order. No suffix was
inferred from the shorter manufacturer field and no stock is implied.

Figure 4-1 and Table 4-1 p. 3 give 1 active-low OE (OE_N), 2 A,
3 GND, 4 Y and 5 VCC. All five are used. The NC in Table 4-2 is
specific to six pins. Table 7-1 p. 11 gives Y low for A high and Y
high for A low with OE low. OE high releases Y regardless of A.
Page 10 calls for a pull-up to VCC for high impedance at power
transitions. Size it for the control driver's sink capability. D004
counts Y unconditionally. Check contention, timing and bias separately.

Use VCC 1.65..5.5 V (p. 5), with 1.5 V for retention only. D001 uses
the operating ceiling across connected nets and cannot enforce the
lower bound, thresholds, slew or the driven output limit relative to VCC.
The p. 4 absolute VCC maximum is 6.5 V. On p. 6 both -40..85 and
-40..125 C columns give Ioff +/-10 uA at VCC zero and VI or VO 5.5 V.
IOZ is listed as 10 uA maximum at VCC 3.6 V and VO 0..5.5 V.

## DBV0005A fit in mm

Pages 26-28, 4214839/K (08/2024), match sot::TI_DBV0005A_R005_NSMD.
Top view 1 upper left, 2 and 3 below, 4 lower right, 5 above.
No pad for the optional support. The local F0005 comparison agrees on
centres and 1.10 by 0.60 extents (2.60 row span, 0.95 pitch) but uses
square corners. Follow TI R0.05, 1:1 paste on the 0.125 example stencil
and the land's chosen 0.05 NSMD relief within 0.07 maximum.

The shared STEP measures 1.60 by 2.90 mould, 2.80 span and 0.40 wide
leads within 1.45..1.75, 2.75..3.05, 2.60..3.00 and 0.30..0.50.
A 1.20 within 0.90..1.45 comes from A1 0.10 (0..0.15 typical) and
A2 1.10 reference. The older logic solid has 1.375 mould thickness.
Use the rounded sot land with 0.45 seated feet (0.30..0.60) of gauge
0.15 (0.08..0.22). Reserve 1.45 plus assembly allowance.
