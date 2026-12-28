# Samtec BCS through-hole sockets

The [source manifest](README.md#bcs-and-ces-through-hole-sockets) maps each
order to the private copies, URLs and digests. Use connectors::headers::samtec_bcs
and CON_SAMTEC_ followed by the order with underscores for hyphens.

* ybcs.pdf, F-226, p. 1 of 1. The ordering matrix allows 01 through 50
  per row. L selects 10 microinch selective gold in the contact area
  with a matte tin tail. No polarizer, bottom-entry or pass-through
  option occurs here. The series heading alone does not select entry.
* ybcs-m.pdf, CK, 3 sheets. Sheet 1 ordering block, Table 1, top views,
  tail views and notes, sheet 2 Figs. 2 and 3 and sheet 3 packing views.
  D-TE uses SSM-XX-D and C-95-09-XXX, S-TE uses SSM-XX-S and C-95-09-X.
  D-HE uses BCH-XX-D with C-58-04-X and C-58-03-X.
* ybcs-p.pdf, B, 9 sheets. Use only Figs. 1, 3 and 7 on their respective
  sheets. Crosses are dimension datums. Take numbering from CK.

Dimensions below are mm. Span runs from first to last column. L upper
excludes cut flash. The bore is the PTH nominal after plating, converted
from the layout's inch callout without rounding to its metric display.

| ID | MPN | Rows × N | Span | L upper | Bore | Land |
|---|---|---:|---:|---:|---:|---|
| R03682 | BCS-102-L-D-TE | 2 × 2 | 2.54 | 5.334 | 1.016 | `FP_SAMTEC_BCS_102_L_D_TE` |
| R03683 | BCS-103-L-D-TE | 2 × 3 | 5.08 | 7.874 | 1.016 | `FP_SAMTEC_BCS_103_L_D_TE` |
| R03685 | BCS-106-L-D-TE | 2 × 6 | 12.7 | 15.494 | 1.016 | `FP_SAMTEC_BCS_106_L_D_TE` |
| R03686 | BCS-108-L-D-TE | 2 × 8 | 17.78 | 20.574 | 1.016 | `FP_SAMTEC_BCS_108_L_D_TE` |
| R03688 | BCS-110-L-D-TE | 2 × 10 | 22.86 | 25.654 | 1.016 | `FP_SAMTEC_BCS_110_L_D_TE` |
| R03689 | BCS-111-L-D-TE | 2 × 11 | 25.4 | 28.194 | 1.016 | `FP_SAMTEC_BCS_111_L_D_TE` |
| R03690 | BCS-116-L-S-TE | 1 × 16 | 38.1 | 40.894 | 0.889 | `FP_SAMTEC_BCS_116_L_S_TE` |
| R03691 | BCS-150-L-D-HE | 2 × 50 | 124.46 | 127.2032 | 0.7112 | `FP_SAMTEC_BCS_150_L_D_HE` |

## Board frame and fit

Look down on the component side with +X right and +Y down. The hole
array centre is the origin. Each passive contact needs a net or explicit
NC. The silk dot and square land identify P1.

* D-TE follows CK sheet 1's two-row top view, with centred tails per
  Fig. 3. Number the bottom right 1, top right 2 and proceed in pairs
  to the left. For column k from zero, X = span/2 − 2.54k. Odd Y = +1.27
  and even Y = −1.27. Layout B Fig. 1 specifies .100 inch both ways
  and .040 [1.02] PTH. Use this grid even though Fig. 3 shows a rounded
  .10 with a different bracketed metric value.
* S-TE follows the single-row view. P1 starts on the left, X = 2.54k −
  span/2 and Y = 0. Fig. 7 specifies .035 [0.89] PTH.
* D-HE faces +Y. Looking into the mouth, CK Fig. 2 puts 01 below 02
  on the right. Trace D-D and its in-process section. The lower contact
  exits at the front, the upper contact bends down behind the housing.
  Use the same X progression as D-TE with odd Y = +3.937 and even
  Y = −3.937. Layout B Fig. 3 specifies .028 [0.71] PTH and row
  separation .310 ±.002 inch (7.874 ±0.0508). Keep this PCB tolerance
  separate from the formed tails' .310 +.015/−.010 inch. The tail
  projection .125 +.010/−.015 inch gives 2.794 to 3.429. The printed
  3.16 metric nominal differs from 3.175 and the catalog rounds to 3.18.
  Confirm on samples, including 3° sway in section and 2° along the row.
  Reserve horizontal access beyond the courtyard and check obstructions
  on the approach side. This is an inboard pattern without an edge cut.

CK Fig. 3 gives TE projection .122 inch (3.0988) with .005 inch general
tolerance and 2° sway. F-226 illustrates .120 (3.05). Use CK for the
tail and check actual protrusion. L = N × .100 inch. The TE cut limit
±.010 covers the moulded +0/−.005 case. HE uses Fig. 2 ±.008.
Allow up to .015 inch cut flash per CK note 10.

Library choices are 1.70 copper across all layers, round except P1,
0.84 minimum adjacent gap and nominal radial rings 0.342 (D-TE),
0.4055 (S-TE) and 0.4944 (D-HE). Confirm drill compensation, annulus,
registration and insertion yield with the shop. No extra passage holes.
The courtyard length is L + 2.54. Depth is 7.0 for D-TE, 4.6 for S-TE
and 11.8 for D-HE. Even at the HE row the copper edge is 1.113 inside.

## Reference envelope and operating limits

TE uses .100 inch width per row and .290 seated height REF. HE uses
.320 depth and .225 seated height REF including .015 feet. The .210
housing alone omits those feet. Model the HE front at the forward row
and extend the full reference depth rearward, including the bend region.
This filled envelope simplifies the rear contour. Section D-D shows
.070 REF to the lower axis and .100 row pitch. All bodies use nominal
length and a solid base. Shallow 1.12 square, 0.33 deep marks indicate
entry only. No spring, lug, cut flash or below-seat tail geometry.
Maximum actual height and depth remain unknown.

F-226 p. 1 gives −55 to +125 °C, top engagement 4.34 to 7.24,
horizontal 4.34 to 6.35 and lead-free solderability. Voltage ratings
are 495 VAC / 700 VDC for TE with TSM and 450 VAC / 636 VDC for HE
with TSW. Two powered positions give 4.6 A per pin with TSW or
5.0 A with TSM. The mate and loading are outside this declaration.
No unconditional voltage or current limit is inferred. D001 cannot
check these BCS orders. Validate the stack and working clearances.
