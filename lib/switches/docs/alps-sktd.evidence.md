# Alps Alpine SKTD side-push tactile switches evidence

- Manufacturer: Alps Alpine (Alps Electric).
- Exact order codes: `SKTDLDE010` (1.6 N operating force) and `SKTDLGE010`
  (2.0 N), both side push, 3.9 x 2.9 x 1.55 mm, surface mount.
- Manufacturer documents:
  1. "SKTD Series - Basic information", the series drawing sheet (header
     `2017/6/19`, 4 pages); carries the two dimensions views, the circuit
     diagram, the product list and `Drawing No.1` (the land dimensions).
     Read from the copy the distributor LCSC serves for C115365:
     <https://datasheet.lcsc.com/datasheet/pdf/e298825146744d9685b86667fc8031c2.pdf?productCode=C115365>
     SHA-256 `fcf307c6c4b1aedccdcf3c64db139929ee26a8de1094bf7de528d7ad8f09302d`,
     552,830 bytes, vendored beside this record as `alps-sktd-drawing.pdf`.
  2. "Specification sheet" (製品仕様書), DOCUMENT No. `KTD-601`, date `201707`,
     PRODUCT No. `SKTDLDE010`, 7 pages, marked "For reference":
     <https://tech.alpsalpine.com/cms.media/product_spec_sktdlde010_en_f6b507aa69.pdf>,
     linked from the maker's product page
     <https://tech.alpsalpine.com/e/products/detail/SKTDLDE010/>.
     SHA-256 `0e9bd45ce86a943d8dc918d45be452a4729556f51735072911eff4328755257b`,
     610,284 bytes, vendored as `alps-sktdlde010-spec.pdf`.
  3. The series catalogue leaf "TACT Switch Surface Mount Type, 3.9x2.9mm Side
     Push (Surface Mount), SKTD Series", update `2510`, 1 page:
     <https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_sktd_en_46c6dd780a.pdf>
     SHA-256 `d7af6c62749c667927274a47588e6fa3971b50f09e1003d22d0c95d0c7a378f`,
     179,795 bytes. Read, not vendored: it repeats the product list and is the
     sheet that names both codes against the same `Drawing No. 1`.

## Function and ratings

- Momentary, normally-open single-pole single-throw (1 pole 1 contact) side-push
  tactile switch with tactile feedback (specification sheet §3, §4; circuit
  diagram on page 2 of the drawing sheet).
- Specification sheet §1: operating temperature -30 to +85 °C, storage -40 to
  +90 °C. §5: maximum rating 12 V DC 50 mA, minimum rating 1 V DC 10 uA. §6:
  contact resistance 500 mOhm max (measured at 3.2 N, 5 V DC 10 mA),
  insulation resistance 100 MOhm min, dielectric strength 100 V AC for
  1 minute. §7: operating force 1.6 N for SKTDLDE010, travel 0.15 +/- 0.10 mm,
  return force 0.1 N min, stop strength 30 N for 15 s; operating life 200,000
  cycles (§9). §10: reflow 260 °C max for 3 s max, twice max; hand soldering
  350 °C max for 3 s, 20 W max.
- Product list (drawing sheet page 1 and catalogue leaf): side push, 1.6 N
  (`SKTDLDE010`) or 2.0 N (`SKTDLGE010`), travel 0.15 mm, 200,000 cycles at
  5 mA 5 V DC, initial contact resistance 500 mOhm max, IP67 equivalent,
  tape width 12 mm, 4,500 per reel (drawing sheet page 3).

## The land (Drawing No.1, page 2 of the drawing sheet)

The box is captioned "Viewed from switch mounting face". It is read here as
the top view, the way KiCad's manufacturer-specific
`SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010` (Button_Switch_SMD) takes the
same caption on the SKRT leaf: that footprint reproduces the SKRT land box
unchanged (its pads 1/2 at -0.9 mm, its MP pads at +1.05 mm, its stem to
+2.04 mm), so the caption means the component-side view, not a bottom view.
Read that way the SKTD box agrees with itself: the body outline it draws is
3.9 x 1.95 mm, sitting 0.55 mm and 1.40 mm below the hole line, and the
dimensions view's 1.5 mm wide stem rectangle runs from 1.50 mm to 0.55 mm
above the hole line - 0.95 mm beyond the body face, which is the 2.9 mm
overall depth minus the 1.95 mm body.

Hence this file's orientation: the stem points towards -Y, the two terminals
sit at the bottom, and pad 1 is the right-hand terminal the box numbers (1);
the two 0.55 mm guide-boss holes sit on a line 0.425 mm above the footprint
origin, which is the centre of the 3.9 x 1.95 mm body.

Printed dimensions of the land box: overall width 4.6 = 1.15 + 2.3 + 1.15
(land left, gap, land right, the two guide-boss lands outside the 2.3 mm gap);
terminals 0.7 x 1.1 mm on a 2.1 mm inner gap, their upper edge 0.8 mm from
the hole line; centre hold-down 1.4 x 1.1 mm, its upper edge 0.95 mm from the
hole line; guide-boss holes 2-Ø0.55 on a 3.7 mm pitch, each with a R 0.4
round; the lands reach 0.95 mm past the hole line towards the stem and 1.9 mm
below it.

## Measurement (600 dpi render of page 2, 2026-12-19)

The drawing sheet is an HTML-printed page set whose artwork is embedded as
small RGB bitmaps at 90 ppi, so the numbers below carry the source
resolution: about 0.03 mm per raster line, rounded to 0.05 mm where compared
with a printed value.

Scale from the printed 3.7 mm hole pitch: the two hole centres measure
807 px apart, 218 px/mm. At that scale:

| Feature | Measured | Printed |
| --- | --- | --- |
| body outline | 848 x 428 px (3.89 x 1.96 mm) | 3.9 x 1.95 mm (implied) |
| stem | 327 x 206 px (1.50 x 0.95 mm) | 1.5 mm wide, 0.95 mm long |
| land outer width | 1008 px (4.62 mm) | 4.6 mm |
| land top edge | 207 px above the hole line (0.95 mm) | 0.95 mm |
| land bottom edge | 87 px below the hole line (0.40 mm) | R 0.4 round tangent |
| terminal pads | 0.70 x 1.10 mm, inner edges +/-1.05 mm | 0.7 x 1.1 mm, 2.1 mm gap |
| terminal edges from the hole line | 0.83 and 1.93 mm below | 0.8 and 1.9 mm |
| hold-down | 1.40 x 1.10 mm, 0.98 and 2.08 mm below the hole line | 1.4 x 1.1 mm; 0.95 and 2.05 mm |
| boss-land notch | inner edge 1.15 mm from centre, step 0.27 mm below the top edge, then down to the hole line | 1.15 mm; the step is not printed |

## Known gaps

- The sheet prints no plating call-out for the two guide-boss holes. The R 0.4
  copper round it draws around each is modelled as a plated through hole and
  carried on the optional `MP` pin together with the centre hold-down; nothing
  in the sheet says the bosses are soldered.
- The notch step (0.27 mm below the land's top edge) is read from the drawing
  against the R 0.4 round, not against a printed number.
- No 3D body: see `../models/FP_ALPS_SKTD.no-body.md`.

## Vendoring

Both documents are vendored beside this record. `tools/datasheet_ship.py
lib/switches` on them: the package's files are 263,725 B without the two PDFs
and 1,426,839 B with them (5.4x, inside the 27,288,503-byte package limit and
the 50x growth limit), each PDF is under the 8 MiB limit, and neither carries
a redistribution prohibition; the specification sheet is marked "For
reference" and the drawing sheet is the copy the maker's site serves.
Condition 1 of Rule B is a reading of the vendor's terms and the tool does not
check it.

The maker's product page also links a 3D CAD archive
(`product_3dcad_sktdlde010_en_68a4d9e302.zip`), not downloaded; the land and
the parts are drawn from the PDFs named above.
