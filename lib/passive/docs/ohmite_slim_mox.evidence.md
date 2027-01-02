# Ohmite Slim-Mox radial resistors with screened leads

These radial parts require incoming inspection. Use the two local
lands only with the gauge and board process below. Neither land defines a
safe working voltage for a board.

## Evidence and scope

- Ohmite, *Slim-Mox*, EC# 11564, five pages. The [DigiKey copy](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8915/Res-slimmox%20Datasheet.pdf)
  was captured 2026-12-28 09:54:58 UTC, 372,271 bytes, SHA-256
  `b146cde4df7ccd29aa7fdfbb5d7f1db77bb40a0290ee0a3ecff88fca62203a18`.
  PDF metadata dates the file to December 2025. No separate issue date
  verified. See PDF 1 (printed 73) for standard ratings, terminals, package
  drawing and dimensions, PDF 5 (77) for the coefficient bands, derating,
  performance tests and order key. Pages 2–4 cover dividers or HT styles.
- Allied Electronics, 2014 catalogue, *High Voltage Resistors*, one-page
  extract, printed 1811, proof dated 8/29/14. The [reading copy](https://5.imimg.com/data5/WJ/NZ/YC/GLADMIN-20294/ohmite-sm106031006ke-fixed-resistor.pdf)
  was captured 2026-12-28 09:53:51 UTC, 376,036 bytes, SHA-256
  `2c95cc6226cf478d0490f1d7be7c13aa704dd7b1a127e9ae51b26a4a0baa8c70`.
  The printed page, distributor footer and Ohmite tables identify this
  secondary source. Its URL names another order. Use the SM102 and SM104
  manufacturer-type columns for the historical spellings and the inch-first
  dimensions for a tolerance cross-check. Use Ohmite for the ratings.
- Checked the rendered tables and drawings alongside text extraction.
  The copies establish neither current availability nor the latest revision.
  Direct manufacturer download, mirror authorization and redistribution
  rights remain unverified. Review provenance before release. Evidence only
  under LIBRARY.md §2 condition 3 (passive already exceeds 27,288,503 bytes).
  No upstream drawings, CAD or document binaries are distributed here.

SM selects Slim-Mox, 102 or 104 the style, 0 the standard 0.032 inch
terminal for these styles, 3 standard epoxy. Multiply the first three
resistance digits by ten to the power of the fourth in ohms. F means ±1%
and E means RoHS compliant. The optional T before E specifies tape and
reel. The listed FE orders have no T. No particular container, quantity or
lead preparation is inferred. Ohmite cautions that tolerance and reel
availability vary. Five orders also appear on Allied p. 1811.

## Order checks on 2026-12-31

Each row links one exact order to its Ohmite and DigiKey listings.
The evidence available for these pages consists of indexed observations.
No raw page, stable web revision or web content hash was available.
The file hashes above apply only to the two PDF copies. Listings can
change and do not establish supply, packaging or lot conformance.

For every row, the Ohmite title and DigiKey description agree on the
resistance and ±1% grade specified by F on p. 77. Both listings agree
on power. Ohmite's voltage agrees with p. 73. A separate Ohmite field
labelled Tol displays `0.50` throughout, with no stated unit or meaning.
Seek clarification before procurement. Use ±1% only. The displayed TCR
of `25.000` cannot establish performance across temperatures. Apply
the bands below and confirm any required coefficients for the lot.

| Order | Ohmite | DigiKey | Allied stock | MΩ | P25 (W) | Ceiling (kV) | Nominal limit (mV) | Hot band (ppm/°C) |
|---|---|---|---|---:|---:|---:|---:|---:|
| SM102031005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM102031005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM102031005FE/4300994) | 70024569 | 10 | 1 | 5 | 3162277 | 50 |
| SM102032004FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM102032004FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM102032004FE/4301009) | — | 2 | 1 | 5 | 1414213 | 50 |
| SM102033005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM102033005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM102033005FE/1832247) | — | 30 | 1 | 5 | 5000000 | 50 |
| SM102035004FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM102035004FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM102035004FE/2442538) | — | 5 | 1 | 5 | 2236067 | 50 |
| SM102035005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM102035005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM102035005FE/2442539) | — | 50 | 1 | 5 | 5000000 | 50 |
| SM102035006FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM102035006FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM102035006FE/1979245) | 70024574 | 500 | 1 | 5 | 5000000 | 100 |
| SM104031005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104031005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM104031005FE/824186) | 70024576 | 10 | 1.5 | 10 | 3872983 | 50 |
| SM104031006FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104031006FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM104031006FE/824188) | 70024577 | 100 | 1.5 | 10 | 10000000 | 50 |
| SM104032005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104032005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM104032005FE/824194) | — | 20 | 1.5 | 10 | 5477225 | 50 |
| SM104033005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104033005FE/) | [Listing](https://www.digikey.com.au/en/products/detail/ohmite/SM104033005FE/824199) | — | 30 | 1.5 | 10 | 6708203 | 50 |
| SM104034005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104034005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM104034005FE/824204) | — | 40 | 1.5 | 10 | 7745966 | 50 |
| SM104035004FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104035004FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM104035004FE/824208) | — | 5 | 1.5 | 10 | 2738612 | 50 |
| SM104035005FE | [Title](https://www.ohmite.com/catalog/slim-mox-series/SM104035005FE/) | [Listing](https://www.digikey.com/en/products/detail/ohmite/SM104035005FE/824209) | 70024580 | 50 | 1.5 | 10 | 8660254 | 50 |

## Ratings at the resistor

Page 73 gives 200 Ω to 5 GΩ, 1 W at 25 °C and 5 kV maximum operating
voltage for 10203. For 10403 it gives 500 Ω to 5 GΩ, 1.5 W at 25 °C
and 10 kV. Here 5,000 MΩ equals 5 GΩ. For epoxy use −55 to +110 °C.
Read the solid curve on p. 77 as full power through 25 °C, then multiply
by (110 − ambient °C)/85 down to zero at 110 °C. Exclude the silicone
curve. Use the lower of the operating ceiling and sqrt(allowed watts ×
actual ohms) for continuous drop. Equivalently constrain power by both
the derated rating and ceiling squared over actual resistance. At 25 °C
and nominal 500 MΩ the 5 kV ceiling allows only 50 mW.

The parts store P25 in `power_rating`, the separate ceiling in
`operating_voltage_max` and the nominal 25 °C drop floored to whole
millivolts in `voltage_rating`. D001 screens individual marked nets.
Check the differential voltage, low-end initial resistance, drift, heating,
transients, spacing, creepage, contamination, leakage and insulation in
the application. The 750 V dielectric test on p. 77 supplies no isolation
rating. The courtyard supplies no electrical clearance guarantee.

Page 77 gives 25 ppm/°C at 0–85 °C through 1,500 MΩ for 102 and
2,500 MΩ for 104. Its 85–125 °C columns give 50 ppm/°C through
250 MΩ and 450 MΩ respectively, then 100 from 251 MΩ and 451 MΩ
through 5,000 MΩ. Limit use to the epoxy temperature range. No
subzero coefficient is inferred. The <2 ppm/V columns extend through
640 MΩ and 1,100 MΩ respectively, covering these orders. The <5 ppm/V
columns start at 641 MΩ and 1,101 MΩ. Confirm required VCR with Ohmite
per the footnote. FE alone makes no special coefficient selection.

## Local gauge and assembly contract

All dimensions below are mm. Top view, A/1 left, B/2 right, electrically
interchangeable. Use two round plated holes at x = ±5.08 or ±11.43,
y = 0. Page 73 gives C = 10.16 or 22.86, D = 0.813 and headers
C ±0.025 and D ±0.002 under mm/in. Page 1811 prints the same headers
under inches (mm). Carry both interpretations. In mm the deviations are
0.025 and 0.002. In inches they convert to 0.635 and 0.0508. Use 0.864
as a rounded-up wire bound. At minimum bore 1.20 with centre error
0.05, even ideally shared pitch error leaves radial play of
(1.20 − 0.815 − 0.025)/2 − 0.05 = 0.130 for mm, but
(1.20 − 0.864 − 0.635)/2 − 0.05 = −0.1995 for inches.
Unscreened insertion cannot be assumed.

The following are local acceptance limits. Verify each assembly with a
fixture before soldering. Reject failures without forcing or bending leads.

- Require straight leads with finished diameter 0.760–0.864 including
  plating and burrs. In one common seated frame require each centreline
  within 0.060 radially of its nominal axis throughout insertion, including
  tilt and the trimmed tip. This bounds pitch error by 0.120. Specify
  finished plated diameter 1.25 ±0.05 and radial bore location error
  ≤0.05 throughout. Minimum radial play is
  (1.20 − 0.864)/2 − 0.060 − 0.05 = 0.058. A 1.10 target with the
  same tolerances fails at −0.017. Agree plating compensation with the
  fabricator. Limit preplate cut to 1.40, cut-to-land offset to 0.05 and
  copper diameter to 2.40 ±0.05. Minimum ring is
  (2.35 − 1.40)/2 − 0.05 = 0.425. Qualify solder fill across the full
  range including the smallest wire and largest bore.
- Page 73 gives A max 8.64, B max 14.73 or 27.43 and thickness 2.54.
  Allow for inch rounding with B bounds 14.74 and 27.44. Thickness and
  root geometry lack full tolerances. Gauge the complete seated projection
  including coating, tilt and eccentricity inside a centred 15.50 × 3.50
  or 28.50 × 3.50 rectangle. Require each root and transition inside
  radius 1.50 of its nominal hole, extending ≤2.00 below the body.
  The outer root reaches 6.58 or 12.93 from the centre. Both fit the
  projection. Centred courtyards 17 × 5 and 30 × 5 add 0.75 per edge.
- Hold the body underside 2.50–3.00 above the mounting face, leaving
  ≥0.50 under the roots and limiting installed height to 11.64.
  For board thickness up to 1.70 and trimmed tail 1.00–1.50 require
  up to 6.20 usable length per side from the underside, plus trimming
  allowance. Check actual lengths. The drawing gives 33.02 typical.
  Reserve both faces, verify retention, solder access, cooling and
  electrical keepouts separately. No installed model is claimed.
