# Littelfuse SMF bidirectional SOD-123FL land

`diode::LITTELFUSE_SOD123FL_CA` uses two identical
`diode::P_LITTELFUSE_SOD123FL_CA` lands. Coverage is limited to Littelfuse
SMF5.0CA, SMF17CA, SMF24CA and SMF28CA. Page 2 lists these base orders
in the bidirectional column. Page 6 distinguishes the standard reel from
the separate `-T13` option. Matching names from Diotec or Hongjiacheng
do not establish package identity.

## Sources and revision limits

Both readings date to 2027-01-02. These notes retain measurements only.
Permission to redistribute the datasheet has not been established.

- [Littelfuse SMF series](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af),
  JC 11/02/23, six pages. The recorded manufacturer readings cover the
  selected orders on p. 2, metric dimensions and lands on p. 5 and
  packaging on p. 6. The JC drawing was unavailable for direct inspection.
- [Octopart mirror of the earlier Littelfuse series sheet](https://datasheet.octopart.com/SMF18A-Littelfuse-datasheet-170905047.pdf),
  GD 05/18/23, six pages. Inspected the rendered order table on p. 2,
  package views and land drawing on p. 5 and marking and reel options
  on p. 6. Only this GD copy is 831,969 bytes with SHA-256
  `0afc718a2d9377c7b3733d5f00dfa069b7bc52a7f68345baf9ea877c0e4a3eac`.

## Package limits

Page 5 dimensions in mm. The GD drawing establishes the axes below.
Its A–H limits and three metric land dimensions agree with the JC readings.
The GD table ends at H. The JC readings also report I and J. Confirm their
datums and any effect on the contact profile against the JC drawing before
production or 3D modelling. Neither enters the calculations below.

| Key | Range (mm) | Feature in the board frame |
|---|---:|---|
| A | 2.50–3.10 | Moulded body length along x |
| B | 3.40–3.90 | Overall tip-to-tip span along x |
| C | 0.70–1.20 | Terminal width along y |
| D | 1.50–2.00 | Moulded body width along y |
| E | 0.35–0.90 | Length of each terminal foot along x |
| F | 0.05–0.26 | Terminal stock thickness |
| G | 0.00–0.10 | Body standoff above the seating plane |
| H | 0.90–1.10 | Overall seated height |
| I | 0.00–0.20 | JC reading only, feature unconfirmed |
| J | 0.40–0.60 | JC reading only, feature unconfirmed |

## Copper and centred contact

Turn the vertical package view on p. 5 a quarter turn to align B with
the horizontal pad pair. In board top view +x runs right and +y down.
Use the printed metric dimensions directly, without back-converting the
rounded inch labels. The 1.60 mm dimension spans the facing edges.
Each rectangle measures 1.30 mm along x and 1.40 mm along y.

The origin bisects the gap. Pitch is 1.60 + 1.30 = 2.90 mm and outside
span is 1.60 + 2 × 1.30 = 4.20 mm. The drawing assigns no pin numbers.
The library maps left IO1 to pad 1 and right IO2 to pad 2. Both ends
are interchangeable. The p. 6 band applies only to unidirectional parts.

| Pad | Centre (mm) | Copper x (mm) | Copper y (mm) |
|---|---|---|---|
| 1 | (−1.45, 0) | −2.10 to −0.80 | −0.70 to +0.70 |
| 2 | (+1.45, 0) | +0.80 to +2.10 | −0.70 to +0.70 |

Assume centred terminals and package, zero placement error and rectangular
foot projections. Using distance from the origin along either end in mm:

- The toe lies at B/2 = 1.70–1.95. Copper beyond it is 0.15–0.40.
- The heel lies at B/2 − E = 0.80–1.60 using independent extremes.
  At B = 3.40 and E = 0.90 it meets the inner copper edge exactly.
  Minimum heel allowance is **zero**. The full projected length remains
  on copper in this centred case, including the shortest 0.35 foot.
- Each side has (1.40 − C)/2 = 0.10–0.35 of copper beyond the terminal.
  The minimum projected overlap per end is 0.35 × 0.70 = 0.245 mm².
  Actual solder contact depends on the terminal profile and process.

## Layout decisions and checks

The existing `sod::SODFL3818X120N` pairs a Hongjiacheng outline with
Diodes Incorporated copper. Its 4.20 mm outer span matches, but its
1.34 × 1.80 mm lands on 2.86 mm pitch leave a 1.52 mm gap and its
silk marks a cathode. Neither that geometry nor the 1.20 × 1.20 mm
CFP3 lands of `diode::FP_D_SOD_123W` reproduce this SMF layout.

The maximum centred outline spans 3.90 × 2.00 mm including the tips.
Combining it with the copper gives 4.20 × 2.00 mm. Adding 0.25 mm
per edge yields the 4.70 × 2.50 mm courtyard. Symmetric 0.12 mm silk
lines at y = ±1.12 mm clear the body by 0.06 mm and copper by 0.36 mm.
The reference sits at (0, −2.00) mm. There is no polarity mark.

Use plain top SMD lands with default mask and paste, no holes or exposed
pad. Check placement, etch, mask registration, stencil and heel wetting
with the assembler, especially at the zero heel allowance. The 3D body
is pending. No model or enclosure clearance has been verified.
