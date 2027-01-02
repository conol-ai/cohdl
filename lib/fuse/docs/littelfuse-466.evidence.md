# Littelfuse 466 Series fast-acting 1206 fuses

## Source and scope

Littelfuse, Inc., [466 Series, 1206 Fast-Acting Fuse](https://www.littelfuse.com/assetdocs/fuse-466-datasheet?assetguid=DBE9BCD7-6072-4ADF-BF5B-D33E52A6B90F),
revision GD 06/21/23, three pages. Retrieval date 2027-01-02.
The [PDF mirror read for this record](https://cdn.promelec.ru/upload/items/2023/07/24/466-Series_LittelFuse_.pdf)
supplied 587,095 bytes with SHA-256
`4b8dde921b95ab5ee2a7ac81e609c97c0fda5c7e710724bafa07839ee96993da`.
This digest identifies only the mirror copy. The manufacturer reference
and the mirror agree on the series and revision on pp. 1 and 3. All three
rendered pages carry Littelfuse branding and the same revision. The PDF
creation date is 2023-06-21. The rendered tables and dimension arrows
were checked alongside the extracted text.

This package records derived facts only. Redistribution permission for
the sheet and artwork has not been established. The p. 3 disclaimer
restricts applications and calls for independent evaluation. Review it
and the applicable Littelfuse terms before selecting a part. No PDF,
source image, external CAD or 3D model is included for this land.

## Orders and ratings

Page 1 identifies a fast-acting thin-film fuse for secondary protection.
The item table supplies the amp codes and electrical data. Page 3 supplies
the marks and ordering fields. Append the four-character amp code to
`0466`, then `NR` (N = 5,000 pieces, R = tape and reel) and `HF`
(halogen-free). The decimal point belongs to the code, including the
trailing point in `004.`. Page 3 specifies 8 mm tape to EIA-481 and
IEC 60286-3 and explicitly illustrates the 125 mA order.

| CERN Fuses rowid | Historical code | Amp code | Mark | Exact order (DigiKey) | Rated current | Max AC or DC voltage | Interruption | Nominal cold Ω | Nominal melting I²t (A²s) |
|---:|---|---|---|---|---:|---:|---|---:|---:|
| 20 | 0466.125NR | `.125` | B | [0466.125NRHF](https://www.digikey.com/en/products/detail/littelfuse-inc/0466-125NRHF/2023624) | 125 mA | 125 V | 50 A at 125 VAC/VDC | 3.925 | 0.00064 |
| 21 | 0466.375NR | `.375` | E | [0466.375NRHF](https://www.digikey.com/en/products/detail/littelfuse-inc/0466-375NRHF/2023627) | 375 mA | 125 V | 50 A at 125 VAC/VDC | 0.351 | 0.0045 |
| 22 | 0466.750NR | `.750` | G | [0466.750NRHF](https://www.digikey.com/en/products/detail/littelfuse-inc/0466-750NRHF/2023629) | 750 mA | 63 V | 50 A at 63 VAC/VDC | 0.106 | 0.0276 |
| 23 | 0466004.NR | `004.` | S | [0466004.NRHF](https://www.digikey.com/en/products/detail/littelfuse-inc/0466004-NRHF/2023634) | 4 A | 32 V | 50 A at 32 VAC/VDC | 0.014 | 1.024 |

The CERN rows establish only the historical NR spellings. They do not
establish equivalence to NRHF. DigiKey product titles checked on
2027-01-02 corroborate only the exact order strings. Each has one device
and one primary order. No substitution, availability or delivery claim
follows. Check approvals per rating. For example, the p. 1 CE and UKCA
columns stop at 2 A.

The merged interruption cells on p. 1 cover 0.125–0.375 A, 0.500–2 A
and 2.50–5 A respectively. Each device carries its own nameplate
`current_rating` and maximum `voltage_rating`. D001 compares annotated
net voltages with that voltage. Separately check prospective fault
current at the applicable voltage, waveform, surge energy and protection
coordination. Nominal resistance and melting I²t carry no guaranteed
tolerances in this table.

## Time and environment

- At 25 °C the p. 1 opening-time limits are at least 4 hours at 100%
  of rated current, at most 5 s at 200% and at most 0.2 s at 300%.
  The p. 2 time-current curves show averages. Other clearing times
  require separate verification.
- Page 3 gives an operating range of −55 to +90 °C. Page 2 applies
  temperature re-rating in addition to a 25% reduction for continuous
  service. Its example at 70 °C gives 0.75 × 0.80 = 0.60 of rating.
  Review actual local heating and load history against the nominal curve.
  The five thermal shock cycles from −55 to +125 °C on p. 3 are a
  separate test. Insulation resistance after opening exceeds 10,000 Ω.
- Check the lead-free reflow profile on p. 2, including 60–150 s above
  217 °C, a 260 °C peak with +0/−5 °C tolerance and 20–40 s within
  5 °C of the actual peak. The separate wave process uses another land.

## Body and terminals

All dimensions below are in mm from the metric callouts on p. 3.
The plan views give length 3.175 ± 0.127 and width 1.524 ± 0.127.
The side view gives height 0.584 ± 0.076. The maximum envelope is
3.302 × 1.651 × 0.660. The ends have tin over nickel over copper.
The side view shows 0.660 ± 0.127 top wrap and 0.559 ± 0.127 underside
wrap. The latter determines the axial contact envelope. The end cutouts
are visible but their radii are unspecified.

The drawing shows two unnumbered, nonpolar ends. In the mounting-side
view, centre the part at the origin with +x right and +y down. Required
passive A connects to pad 1 on the left and required passive B to pad 2
on the right. Each device implements TwoTerminal and Fuse (prefix F).
The body letter identifies current, so there is no polarity marker.

## Reflow copper and review margins

`fuse::FP_LITTELFUSE_466_REFLOW` uses the lower right reflow sketch on
p. 3 with its vertical pitch axis turned onto x. The adjacent 4.83 mm
wave pattern and other 1206 lands are outside this derivation.

**Dimension discrepancy for review.** The reflow sketch labels each
land 1.14 along the pitch and 2.03 across it, with a 1.52 inner gap.
Those direct dimensions give 2 × 1.14 + 1.52 = 3.80 overall. The
separate overall callout reads 3.81. The drawing gives no land
tolerance or priority. This footprint keeps the specified pad size
and gap, putting each outer edge 0.005 inward of the centred overall
callout. Confirm this choice with Littelfuse and the assembler before
fabrication.

- Pitch = 1.14 + 1.52 = 2.66. Two rectangular top SMD lands at
  (−1.33, 0) and (+1.33, 0) have zero local rotation. Copper spans
  0.76 ≤ |x| ≤ 1.90 and |y| ≤ 1.015.
- For a centred nominal part the underside ends span |x| = 1.0285
  to 1.5875. Across the stated tolerances the innermost possible edge
  is 3.048 / 2 − 0.686 = 0.838. The furthest end is 3.302 / 2 = 1.651.
  Copper extends at least 0.078 inward and 0.249 outward, and at least
  1.015 − 1.651 / 2 = 0.1895 beyond each side. These are projected
  bounds before placement error. The cutouts reduce actual wettable area.
- The centred 4.40 × 2.80 courtyard encloses the maximum body and
  clears copper by 0.30 along x and 0.385 along y per side. Two 0.12
  silk strokes from x = −1.10 to +1.10 at y = ±1.30 clear copper by
  1.30 − 0.06 − 1.015 = 0.225. Their outer edges lie at |y| = 1.36.
  The reference is at (0, −2.40). These are library choices.
- The drawing specifies no additional keepout. Check placement tolerance,
  solder fillets, paste, mask expansion, silk and reference clearance,
  electrical spacing and thermal clearances on the board. The courtyard
  does not enforce copper exclusion. The land uses default mask and
  paste openings. Physical fit and assembly still require human review.
