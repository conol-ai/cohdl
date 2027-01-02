# Bourns SRR6038 shielded SMD power inductors

## Source and scope

The [Bourns datasheet](https://www.bourns.com/docs/Product-Datasheets/SRR6038.pdf)
is the five-page manufacturer copy marked REV. 03/18 on p. 4. The
recorded retrieval was 2026-12-28 10:23:44 UTC, HTTP 200, application/pdf,
274,034 bytes. SHA-256 is
`41015c6c7799b552f1d7a604f483e3c8ded2bbfa50204c581a022e96739383f7`.
The source record identifies the same manufacturer URL at both ends of
the request. No distributor mirror or manufacturer CAD was used.
LIBRARY.md §2 condition 3 applies even before adding the PDF. This record
uses dimensions and published ratings only. No redistribution rights
are assumed for the datasheet, third-party CAD or models. See the notice
on p. 5 and verify performance in the intended application.

## Orders and operating conditions

Page 1, Electrical Characteristics and General Specifications. The lines
count from 1 in the first page of `pdftotext -layout` output. All three
orders specify ±30% at 100 kHz. The stated test voltage is 0.1 V. The
sheet leaves its amplitude convention and DC test bias unspecified.

| Complete order | Line | L (µH) | Q ref. | Test column beside Q (MHz) | SRF typ. (MHz) | DCR max (mΩ) | Irms (A) | Isat (A) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SRR6038-100Y | 44 | 10 | 8.8 | 2.52 | 24.9 | 38 | 2.00 | 2.05 |
| SRR6038-5R0Y | 37 | 5.0 | 8.9 | 7.96 | 42.6 | 24 | 2.90 | 2.95 |
| SRR6038-8R2Y | 42 | 8.2 | 7.4 | 7.96 | 29.6 | 34 | 2.20 | 2.45 |

Use the 100 kHz heading for L. At rated Irms the typical rise is 30 °C.
At Isat the typical inductance loss is 35%. These typical effects do
not guarantee a limit. The operating range of −40 to +125 °C includes
the temperature rise. Check heating and peak-current inductance separately.
Page 2 plots L versus current for 100Y and 5R0Y. Pages 2–3 omit the
8R2Y curve. Its row on p. 1 is explicit and the 8R7Y curve must not
be substituted. Only nominal L is typed by `passive::ChipInductor`.
Pages 1 and 4 give 1,000 pieces per reel. No suffix is added.

## Terminals and orientation

Product Dimensions on p. 1 gives 6.80 ±0.20 mm on both axes and a
height of 3.80 ±0.20 mm. Reserve 7.00 × 7.00 × 4.00 mm maximum.
The underside shows Ag/Ni/Sn terminal bands of 2.30 mm typical on
either side of a 2.20 mm typical gap. Electrical Schematic shows one
undotted winding. The passive A/1 left and B/2 right assignments are
local to `passive::FP_BOURNS_SRR6038`. Neither the feed arrow nor the
body marking defines a winding start.

For a centred top view with +y down, turn Recommended Layout on p. 1
90° counterclockwise, (x, y) → (y, −x). The upper land moves left.
The symmetric outline also permits comparison to the underside without
inferring an end identity. Use the metric REF dimensions. Each land spans
2.60 × 7.30 mm before removing the circular segment. At the straight
ends the copper extends inward 0.05 mm relative to the typical terminal
and outward 0.25 mm relative to the nominal body (0.15 mm at maximum
body size). The drawing gives no tolerance for the terminal bands or
radius for the terminal recess. This comparison assumes perfect centring.

## Recess construction and verification

Let d = 2.10/2 = 1.05 and R = 2.70, in mm. The right land occupies
d ≤ x ≤ 3.65 and |y| ≤ 3.65 outside the central disk. The arc meets
x = d at |y| = h = √(R² − d²) = 2.487468593. The straight ends extend
1.162531407 mm each. The gap grows from 2.10 mm to 5.40 mm at y = 0.
The square-corner area per terminal is
2.60 × 7.30 − R² acos(d/R) + d h = 13.052546799 mm².

The polygon anchor at (2.85, 0) lies inside copper. The bounding-box
centre (2.35, 0) lies in the recess. Rotate the same pad 180° around
its anchor and place at (−2.85, 0) for pad 1. The two anchors are
5.70 mm apart. The declared size is the full bounding span.

To regenerate the positive-y boundary in mm use r = 2.700001 and
t_i = 0.010364 i for i = 0 through 64. The tangent equation is
(1 − t²)x + 2t y = r(1 + t²). Intersect each adjacent pair a, b at
r(1 − ab, a + b)/(1 + ab). End on x = d using the last tangent.
Round to the nearest nm, reflect across y = 0, add the four rectangle
corners outside the recess and subtract the anchor. The extra nm
protects the opening against rounding. The 134 vertices give 129
straight segments along the recess. On the plotted contour, distances
to the origin along those segments range from 2.700000664 to
2.700146036 mm. The centre gap is 5.400002 mm. Each land measures
13.052293633 mm², a loss of 0.000253166 mm² against the ideal above.

## Mask, paste and placement review

The CERN Inductor symbol and IND_BOURNS_SRR6038 footprint independently
agree on numbering, spans and square outer corners. With zero margins
the three rectangular flashes per terminal lie entirely inside its
custom region on copper, mask and paste. Their union with the region
measures 13.081603513 mm² per layer and terminal. The central gap is
5.38554 mm. The library uses one independently constructed region per
terminal to preserve the R2.70 opening. KiCad 10.0.6 Gerbers from both
the module and board give identical copper, mask opening and paste
outlines at zero margins, with 100% nominal paste area. There is no
local mask expansion or stencil reduction.

**Review outer corners, mask rules and paste volume before fabrication.**
Bourns shows rounding on the four outboard corners without a radius
and gives no separate stencil pattern. The square choice retains the
full outer span. Relative to a fillet of radius ρ the extra area per
terminal is 2(1 − π/4)ρ² and the extra diagonal reach is (√2 − 1)ρ.
Actual corner differences remain unknown. Check the final plots and
assembly process, especially if the board applies nonzero offsets.

The 8.8 × 7.8 mm centred courtyard clears actual copper by 0.75 mm
in x and 0.25 mm in y. It also allows 0.25 mm around the conservative
anchor-centred size check (2.85 + 1.30 = 4.15 mm). The two symmetric
0.12 mm silk lines span x = ±0.70 at y = ±3.75 mm. Including their
round ends, clearance to the nearest square land corner is
√(0.35² + 0.10²) − 0.06 = 0.304 mm. The reference centre is (0, −5)
mm. There is no polarity marker.
