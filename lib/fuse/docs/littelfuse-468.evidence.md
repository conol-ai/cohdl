# Littelfuse 468 Series 1206 Slo-Blo thin-film fuses

## Sources and scope

The [Littelfuse 468 Series datasheet](https://www.littelfuse.com/assetdocs/fuse-468-datasheet?assetguid=6b7857dc-f79c-4aae-8bcc-a9ef11ddef09),
GD 11/24/22, governs the three NRHF orders. The manufacturer readings
recorded on 2027-01-02 cover ratings and opening times on p. 1 and
markings, numbering, packaging and land dimensions on p. 3. Only those
readings were available for this revision. No file hash is claimed for it.

The [Octopart comparison copy](https://datasheet.octopart.com/0468001.NR-Littelfuse-datasheet-138896686.pdf)
examined on 2027-01-02 is the earlier Littelfuse printing revised 12/13/18.
Its URL ends the order code at NR. The Littelfuse name, series heading
and revision agree across all three pages. This PDF alone is 689,850 bytes,
SHA-256 `54b098b7d1e922e4d80a5d3729fe6f5957c2d13bef691b63639ef3771b5e82fb`.
Page 1 confirms the selected electrical rows and timing limits, p. 2
provides derating and soldering context, and p. 3 shows the dimension
arrows, materials and ordering tables. Line references below count blank
lines in the complete 2018 Poppler `pdftotext -layout` output. The page
images were checked for merged cells and dimension endpoints.

This record gives derived values only. Redistribution permission for the
manual has not been established. No PDF, artwork or external CAD is bundled.
The application disclaimer on the older p. 3 (lines 267–275) calls for
independent testing. Review the current restrictions for the intended use.

## Exact orders and electrical limits

CERN Fuses rows 24–26 supply only the base numbers. Append the p. 1
amp code verbatim to `0468`, then `NR` for tape and reel of 5,000 and
`HF` for halogen free (p. 3). The comparison printing also specifies
8 mm tape (line 263). The decimal point belongs to the amp code. Use
the table because the later worked numeric example contains a typo.
The linked DigiKey product titles, checked 2027-01-02, corroborate the
order strings only. Each order has its own device and primary part.

| CERN row | Base | Amp code | Exact order | Mark | Rated current | Max AC or DC | Interrupting rating | Nominal cold resistance |
|---:|---|---|---|---|---:|---:|---|---:|
| 24 | `0468.500` | `.500` | [0468.500NRHF](https://www.digikey.com/en/products/detail/littelfuse-inc/0468-500NRHF/2023655) | TF | 0.50 A | 63 V | 50 A at 63 VAC/VDC | 0.27000 Ω |
| 25 | `0468001.` | `001.` | [0468001.NRHF](https://www.digikey.co.uk/en/products/detail/littelfuse-inc/0468001-NRHF/2023656) | TH | 1.00 A | 63 V | 50 A at 63 VAC/VDC | 0.0790 Ω |
| 26 | `0468003.` | `003.` | [0468003.NRHF](https://www.digikey.com/en/products/detail/littelfuse-inc/0468003-NRHF/2023658) | TP | 3.00 A | 32 V | 50 A at 32 VAC/VDC | 0.01950 Ω |

On the older p. 1 (lines 53–67), the first merged interrupting cell
covers both selected 63 V rows. The 3 A row has its own 32 V limit.
Page 3 (lines 213–254) confirms all three marks. Both printings give
the same time-delay limits at 25 °C (older p. 1, lines 33–43).

| Fraction of rated current | Minimum opening time | Maximum opening time |
|---:|---:|---:|
| 100% | 4 h | Unspecified |
| 200% | 1 s | 120 s |
| 300% | 0.05 s | 1.5 s |
| 800% | 0.0015 s | 0.05 s |

`current_rating` holds the rated current. `voltage_rating` gives D001
the maximum rated voltage for that row. Review prospective fault current
at the applicable voltage, inrush, clearing time, pulse energy and ambient
derating separately. D001 checks annotated voltage only. The older p. 2
(lines 121–135) applies temperature rerating in addition to a 25% reduction
for continuous use. Its average curves give no further guaranteed limits.

## Package and terminals

The comparison drawing on p. 3 (lines 190–235) gives the following metric
dimensions. Each carries ±0.127 mm. The full width comes from the body
outline, while 1.27 mm spans the narrower metal on the marked face.

| Feature | Nominal (mm) | Range (mm) |
|---|---:|---:|
| Overall length | 3.18 | 3.053–3.307 |
| Overall width | 1.52 | 1.393–1.647 |
| Thickness across ends | 0.635 | 0.508–0.762 |
| End metallization along length | 0.66 | 0.533–0.787 |
| Marked-face termination width | 1.27 | 1.143–1.397 |

The maximum dimensioned envelope is 3.307 × 1.647 × 0.762 mm. The two
tin-over-nickel-over-copper ends are recessed. Treat the termination
dimensions as extents only. The recess and coating profile require
separate review for solder contact and mechanical fit. No 3D body is
provided. Confirm the package tolerances against the current drawing.

## Infrared reflow land

Use only the right-hand solder pattern on p. 3 (older lines 237–249,
labelled “INFARED SOLDER”). The left-hand wave pattern has a 4.83 mm
span and 1.65 mm land length. It is excluded. The 1206 size alone
does not establish a common land pattern.

The right-hand arrows dimension the 1.52 mm gap between facing edges
and the 1.14 mm axial length of the lower land. The transverse width
is 2.03 mm. `fuse::FP_LITTELFUSE_468_REFLOW` preserves these direct
metric dimensions. The outer span is 2 × 1.14 + 1.52 = 3.80 mm,
0.01 mm less than the redundant 3.81 mm callout on the left of the
pair. This discrepancy is consistent with independent rounding of
the labels. It establishes no land tolerance. Confirm the dimension
choice against the current drawing and assembly process before fabrication.

- Centre the vertical pair and turn it 90° counterclockwise in top view,
  so the upper pad moves left. Board +x points right and +y down.
  Both ends are nonpolar. By convention required passive A is left pad 1
  and required passive B is right pad 2. Each device implements TwoTerminal
  and Fuse (designator F). The current mark has no polarity significance.
- Two top SMD rectangles measure 1.14 × 2.03 mm at zero local rotation.
  Pitch = 1.52 + 1.14 = 2.66 mm. Centres are (±1.330, 0) mm. Copper
  occupies 0.760 ≤ |x| ≤ 1.900 and |y| ≤ 1.015 mm.
- On a centred nominal part the end extents run from |x| = 0.93 to
  1.59 mm. Each land overlaps the full 0.66 mm axial projection and
  extends 0.17 mm inward and 0.31 mm outward. Combining minimum length
  and maximum end reach gives 3.053 / 2 − 0.787 = 0.7395 mm. In this
  case 0.0205 mm projects into the gap and 0.7665 mm overlaps copper.
  At maximum length and width the lands project 1.900 − 3.307 / 2 =
  0.2465 mm past each end and 1.015 − 1.647 / 2 = 0.1915 mm past
  each side. Review placement tolerances, actual wetting and fillets
  with the assembler.
- The centred 4.40 × 2.80 mm courtyard leaves 0.300 mm beyond copper
  along x and 0.385 mm along y. It contains the maximum body outline.
  Two 0.12 mm silk lines span x = ±1.50 at y = ±1.30 mm. Their inner
  edges clear copper by 1.30 − 0.06 − 1.015 = 0.225 mm and their outer
  edges stay 0.04 mm inside the courtyard. The reference is above the
  outline at (0, −2.40) mm. These are library choices.
- The drawing specifies no separate keepout, extra pad or via pattern.
  Review board clearances, mask expansion, stencil apertures, reference
  placement and the current reflow profile before use. No mask or paste
  overrides are encoded.
