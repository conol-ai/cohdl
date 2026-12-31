# Littelfuse 1.5KE axial TVS

[Manufacturer datasheet](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7), six pages,
JC.10/30/20, read on 2026-12-28. The
[reading copy](https://datasheet.lcsc.com/datasheet/pdf/793df9890ca76ae51a71808963748ba8.pdf?productCode=C1975189)
served by LCSC is also six pages, JC.10/30/20, 954,495 bytes.
SHA-256 `4290e23a327d92033ea6bc313bbb32e93789197733494e685b5e05680b3999a4`.
See the [source policy](README.md#littelfuse-do-201-and-smc) for scope.

## Orders

A code with no extra packing suffix selects 1,200 on a reel (p. 6).
The bulk option appends `-B`. The number within the order denotes
the breakdown class. For example the 10 V class stands off 8.55 V.
In the table the reverse current limit doubles for bidirectional
parts at VR ≤ 10 V. This affects 1.5KE8.2CA and 1.5KE10CA. Exclude
the four starred inputs 1.5KE300CA, 1.5KE400A, 1.5KE400CA and 1.5KE510A.
The source's power field disagrees with the 2 kW stacked-die note
in the manufacturer rating table.

The electrical values are from p. 2 at 25 °C. VR is the maximum reverse
standoff. VBR is the breakdown interval at IT. VC is the maximum
clamp at the listed IPP. IR is the maximum leakage at VR, with the
low-voltage footnote already applied. A denotes a unidirectional part,
CA a bidirectional one. The marking column gives the short top code
where one is listed.

| Order | Type | Mark | VR (V) | VBR (V) | IT (mA) | VC (V) | IPP (A) | IR (µA) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [1.5KE10A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 8.55 | 9.50–10.50 | 1 | 14.5 | 104.8 | 10 |
| [1.5KE10CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 8.55 | 9.50–10.50 | 1 | 14.5 | 104.8 | 20 |
| [1.5KE12A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 10.20 | 11.40–12.60 | 1 | 16.7 | 91.0 | 5 |
| [1.5KE12CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 10.20 | 11.40–12.60 | 1 | 16.7 | 91.0 | 5 |
| [1.5KE15A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 12.80 | 14.30–15.80 | 1 | 21.2 | 71.7 | 1 |
| [1.5KE15CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 12.80 | 14.30–15.80 | 1 | 21.2 | 71.7 | 1 |
| [1.5KE18CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 15.30 | 17.10–18.90 | 1 | 25.2 | 60.3 | 1 |
| [1.5KE200A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 171.00 | 190.00–210.00 | 1 | 274.0 | 5.5 | 1 |
| [1.5KE24A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 20.50 | 22.80–25.20 | 1 | 33.2 | 45.8 | 1 |
| [1.5KE24CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 20.50 | 22.80–25.20 | 1 | 33.2 | 45.8 | 1 |
| [1.5KE33CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 28.20 | 31.40–34.70 | 1 | 45.7 | 33.3 | 1 |
| [1.5KE6.8A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 5.80 | 6.45–7.14 | 10 | 10.5 | 144.8 | 1000 |
| [1.5KE8.2A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | uni | - | 7.02 | 7.79–8.61 | 10 | 12.1 | 125.6 | 200 |
| [1.5KE8.2CA](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5ke_datasheet.pdf?assetguid=9d02c7d2-86a5-4bff-9251-966d6af02bf7#page=2) | bi | - | 7.02 | 7.79–8.61 | 10 | 12.1 | 125.6 | 400 |

Check the 10/1000 µs waveform, starting temperature, pulse count and
the mounting conditions on pp. 1 and 3–4. The 1500 W peak pulse
specification for these rows does not set a continuous dissipation
limit. Derate for temperature. The model checks only VR against each
annotated net (D001). Verify actual voltage between terminals, surge
energy, heating, required insulation distances and system clamp margin
separately.

## Connection and orientation

On the A land, as viewed from the component side, pad 1 on the left
connects to Cathode and pad 2 to Anode. The case band identifies
the cathode (p. 5). Pin numbers are a library convention. For a positive
shunt connect Cathode to the protected line and Anode to return.
The compiler's D002 can flag Anode on an annotated ground in this
circuit. Keep the polarity correct. Do not reverse it to silence D002.
The CA land assigns IO1 and IO2 to pads 1 and 2. The two ends are
interchangeable. There is no polarity bar on CA. The drawings do not
establish a feeder rotation for an assembly supplier.

## Horizontal form for DO-201

Page 5 gives straight leads ≥25.40 mm per side, body length 7.20–9.50,
wire diameter 0.96–1.07 and body diameter 4.80–5.30 mm. The inch
column rounds differently. Allow 9.525 mm length and 5.334 mm diameter
when gauging the form. The band shown at the right of the package
sketch moves to the left when oriented with pad 1 at negative X.

Use a local 20.32 mm formed pitch matching the CERN drawing, centred
at X = 0. Holes are nominally 1.40 mm in 2.10 mm round copper. The
nominal annulus is 0.35 mm and nominal radial clearance for 1.07 mm
wire is 0.165 mm. Allow for hole-position error, drill tolerance and
plating. The centred 23.6 × 6.8 mm courtyard leaves 0.59 mm beyond the
pads at either end and over 0.73 mm beside the widest body.

Even at the longer inch limit the centred straight-line distance from
the package end to each hole centre is 5.3975 mm. That is a total
budget for the seal keep-out, straight section and bend radius before
alignment allowances. Qualify the forming tool, seal clearance,
finished bores, lift, board thickness, tails and both-side clearances
before layout release. The p. 6 carrier pitch is unrelated to hole
spacing. Installed height is unknown until forming is fixed. Neither
land carries a speculative 3D model.

The pattern leaves mask expansion to the project and emits no paste.
Verify the finished openings on each side before manufacture.
