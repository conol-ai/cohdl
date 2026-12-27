# Two-input positive OR

SN74LVC1G32DBVR and SN74LVC1G32DRLR — <https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf>, SCES219W, August 2026.
Physical pages below refer to the supplied 51-page reading copy
`inputs/phase4/doc/ti-sn74lvc1g32.pdf`, SHA-256
`58f445df950a01435493e62963d07d8d80813180c6da5b8ca5c853df364ebf93`.
No live retrieval or authentication. In the logic batch with ti-sn74lvc1g240.pdf,
section 2 conditions 2, 3 and 4 do not apply.

The adjacent ti-sn74lvc1g32.pdf.source.json records the TI URL and
2026-12-24 13:54:47 UTC capture. Section 2 condition 1 applies to
shipping this copy. The Important Notice and Disclaimer (p. 51,
updated 10/2025) includes datasheets in paragraph 1. Paragraph 3
limits use to application development with the described TI products
and states "Other reproduction and display of these resources is
prohibited." Bundling copies for general registry distribution falls
outside that development use. No separate permission established.
Retain only this evidence and recheck rights before publication.

The 5 November 2026 addendum lists both literal Part Number values
as Active, Production, -40 to 125 C. Each is independent of the short
manufacturer field. Neither a substitution nor a stock claim follows.

| Input and Standard Logic row | Order | Five-pin package | Large tape and reel | Order, Q3 tape and box pages |
|---|---|---|---|---|
| K12364 / R12364 / 690 | SN74LVC1G32DBVR | SOT-23 DBV | 3000 | 20, 24, 26 |
| K12366 / R12366 / 692 | SN74LVC1G32DRLR | SOT-5X3 DRL | 4000 | 21, 25, 27 |

Figure 4-1 and Table 4-1 p. 3 cover both packages. Inputs A and B
are 1 and 2, GND 3, driven Y 4 and VCC 5. No NC, enable or three-state
control. Table 4-2 concerns six pins. Page 12 gives Y high for either
input high, low for both low. Drive both inputs to defined levels.

Page 6 gives operating VCC 1.65..5.5 V, retention only at 1.5 V.
The absolute VCC maximum on p. 5 is 6.5 V. D001 compares connected
nets to the recommended ceiling. Check minimum voltage, thresholds,
slew and output swing separately. Page 7 gives Ioff at VCC zero,
VI or VO 5.5 V, +/-10 uA over -40..85 C and +/-25 uA over -40..125 C.

## Separate mechanical checks in mm

Both top views start at upper left, descend through 3 and return up
the right from 4 to 5. No holes or centre pad. F0005 and F0948 match
their respective centres and extents, with square corners. Follow TI's
rounded R0.05 metal and full paste. Mask expansion is a process choice.

- DBV0005A pp. 28-30, 4214839/K (08/2024). Use sot::TI_DBV0005A_R005_NSMD,
  1.10 by 0.60 on 0.95 pitch, 2.60 row span, relief 0.05 within 0.07
  maximum and 0.125 example stencil. No land for the optional support.
  Shared STEP span 2.80, mould 1.60 by 2.90, lead width 0.40 against
  2.60..3.00, 1.45..1.75, 2.75..3.05 and 0.30..0.50. A 1.20 within
  0.90..1.45 equals A1 0.10 (0..0.15 typical) plus A2 REF 1.10.
  The old logic mould is 1.375 thick. The selected model seats 0.45
  feet (0.30..0.60), gauge 0.15 (0.08..0.22). Reserve 1.45 plus margin.
- DRL0005A pp. 38-40, 4220753/E (11/2024). Use sot::TI_DRL0005A_4220753E,
  0.67 by 0.30 on 0.50 pitch, 1.48 row span, relief 0.04 within 0.05
  maximum and 0.10 example stencil. A 0.60 maximum, A1 0..0.05 typical,
  no independent A2 stated. See the sot record for the derived section,
  flat terminal dimensions and allowances. Disregard the generic SOT23-5
  case label in the source inventory.
