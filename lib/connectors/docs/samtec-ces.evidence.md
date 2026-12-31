# Samtec CES straight closed-entry sockets

See the [source manifest](README.md#bcs-and-ces-through-hole-sockets) for
private copies, URLs and digests. Use connectors::headers::samtec_ces
and CON_SAMTEC_ followed by the order with underscores for hyphens.

* yces.pdf, F-226 p. 1 of 1, lower CES matrix and specifications.
  Use 01 through 50 positions, style 01, single row S. The SLW panel
  on the same page has different dimensions and ratings.
* yces-m.pdf, AE p. 1 of 1, ordering block, Table 1, plan and sections
  A-A and B-B. Style 01 uses C-45-01-X in CES-XX-S. Straight top entry,
  no right-angle bend (RA applies only to 02). T gives matte tin
  contact and tail. L gives 10 microinch selective gold contact and
  matte tin tail. The tube table begins at five positions. No packing
  or availability claim is made.
* yces-s.pdf, CES-S A p. 1 of 1, recommended PCB layout, read from
  the rendered sheet. Pitch and span agree with AE and F-226. The
  .032 [0.81] hole callout supplies the bore absent from both.

Dimensions in mm. L upper covers cut length before flash. Finish alone
does not change the seated geometry. The three- and eight-way pairs
share lands and each order retains its own height record.

| ID | MPN | Rows × N | Span | L upper | Bore | Land |
|---|---|---:|---:|---:|---:|---|
| R03692 | CES-102-01-T-S | 1 × 2 | 2.54 | 5.2832 | 0.8128 | `FP_SAMTEC_CES_1X02_01` |
| R03693 | CES-103-01-L-S | 1 × 3 | 5.08 | 7.8232 | 0.8128 | `FP_SAMTEC_CES_1X03_01` |
| R03694 | CES-103-01-T-S | 1 × 3 | 5.08 | 7.8232 | 0.8128 | `FP_SAMTEC_CES_1X03_01` |
| R03695 | CES-105-01-T-S | 1 × 5 | 10.16 | 12.9032 | 0.8128 | `FP_SAMTEC_CES_1X05_01` |
| R03696 | CES-106-01-L-S | 1 × 6 | 12.7 | 15.4432 | 0.8128 | `FP_SAMTEC_CES_1X06_01` |
| R03697 | CES-107-01-L-S | 1 × 7 | 15.24 | 17.9832 | 0.8128 | `FP_SAMTEC_CES_1X07_01` |
| R03698 | CES-108-01-L-S | 1 × 8 | 17.78 | 20.5232 | 0.8128 | `FP_SAMTEC_CES_1X08_01` |
| R03699 | CES-108-01-T-S | 1 × 8 | 17.78 | 20.5232 | 0.8128 | `FP_SAMTEC_CES_1X08_01` |
| R03700 | CES-110-01-L-S | 1 × 10 | 22.86 | 25.6032 | 0.8128 | `FP_SAMTEC_CES_1X10_01` |
| R03701 | CES-125-01-T-S | 1 × 25 | 60.96 | 63.7032 | 0.8128 | `FP_SAMTEC_CES_1X25_01` |

## Numbering and process

Viewed from above the mounting face, +X right and +Y down, passive
P1 through PN run left to right at X = (2i − N − 1) × 1.27, Y = 0.
The strip is unkeyed. Neither the layout crosses nor the packaging
orientation identifies an electrically numbered end. Left P1, square
copper and the silk dot define a board convention. Agree that end with
the mating layout. Connect or explicitly NC every independent contact.

Use .032 inch as nominal finished plated diameter (0.8128). Plating,
1.70 copper across all layers and circular lands after P1 are library
process choices. Nominal ring 0.4436, adjacent gap 0.84. AE gives
.025 × .010 inch REF tails (diagonal about 0.684), 2° sway, .003 inch
maximum terminal burr and .006 inch/inch maximum bow. This comparison
cannot guarantee fit. Qualify the finished hole, registration, array
insertion and underside space with the fabricator. Style 01 projects
.128 ±.005 inch by AE Table 1 and the title block (3.1242 to 3.3782).
The catalog rounds nominal to 3.25. **Lead wave only** per F-226.
Do not assume lead-free compatibility.

L = N × .100 inch, ±.008 inch for these cut lengths. AE note 4 specifies
end walls of .015 +.001/−.005 inch after cutting. AE note 5 limits cut
flash to .015 inch and allows no flash in the holes.
Width .120 and seated height .200 inch are REF, matching the catalog
3.05 and 5.08. Maximum width and height are unknown. The centred
courtyard uses L + 2.54 by 5.0 for extra handling space. The STEP
uses nominal length, reference width and seated height, filling the
standoff region. The 1.12 square by 0.33 deep marks indicate entries
only. Springs, flash and below-board leads are omitted.

F-226 p. 1 gives 400 VAC / 566 VDC for CES. Only the DC rating is
encoded. Verify actual board clearance and mating system separately.
The 5.5 A per pin figure applies to TSW/CES with two powered pins.
Operating range starts at −55 °C and ends at +125 °C with gold or
+105 °C with tin. Check the actual mating stack against the F-226 CES
insertion depth of 2.62–4.06 mm (.103–.160 in).
