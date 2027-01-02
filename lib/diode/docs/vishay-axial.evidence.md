# Vishay glass diodes on 10.16 mm centres

These horizontal forms are conditional on the forming and insertion limits
below. All dimensions are in mm. The pitch, bends, holes, copper, silk and
assembly allowances are library choices. Vishay specifies the straight
packages and handling precautions.

## Manufacturer evidence

The links identify Vishay documents by number. SHA-256 covers each complete
PDF, including any appended disclaimer. Dimensions use the metric callouts.

| Document | Revision | Pages used / total | SHA-256 |
|---|---|---|---|
| [85604 BZX55-Series](https://www.vishay.com/docs/85604/bzx55.pdf) | 2.0, 07-Nov-2024 | 1, 5 / 6 | `f32a337b23a25f8ce84cdeec8a532ddeed894b7982848d1ed78be29fb7f34902` |
| [85599 BZT03-Series](https://www.vishay.com/docs/85599/bzt03.pdf) | 1.8, 11-Sep-2019 | 1, 3 / 4 | `02476aeceb979dc3c76a73ad0c4963bbb2a0de7aeb4e8b15897863a25cbb8215` |
| [84006 SOD-57 Outline Dimensions](https://www.vishay.com/docs/84006/sod-57.pdf) | 1.0, 24-Nov-2021 | 1 / 1 | `5e1b751b86e78058dc47ec3e4921be8109cd3f72c67864fb7bb1668f29730100` |
| [86158 Trim and Form Process Recommendations](https://www.vishay.com/docs/86158/trimandformprocessrec.pdf) | 25-Apr-2018 | 1–2 / 2 | `832aeaa5a8168cd78e2fd0021e12942e981e8670fac2c6a7d800a1b89ed6d48e` |

| Land | Family and drawing | Glass length | Body diameter | Wire diameter | Straight lead per end |
|---|---|---:|---:|---:|---:|
| `VISHAY_DO35_H1016` | BZX55, DO-35 (DO-204AH), 85604 p. 5 | 3.1–3.9 | 1.3–1.7 | 0.4–0.6 | ≥26 |
| `VISHAY_SOD57_H1016` | BZT03, SOD-57, 85599 p. 3 and 84006 p. 1 | ≤4.0 | ≤3.6 | ≤0.82 | ≥26 |

Both SOD-57 sources reproduce drawing 20543 with the same limits.
The ordering tables on p. 1 identify packing options. The BZT03 table
gives an example only. The [BZT03](vishay-bzt03.evidence.md) and
[BZX55](vishay-bzx55.evidence.md) records link the individual orders.

## Orientation

Viewed from above the component, +Y points down. The axis runs along X
through the origin midway between holes. Match the band to the heavy
left bar, pad 1 (K) at (−5.08, 0). Pad 2 (A) is at (+5.08, 0).
For a positive shunt connect K to the protected rail and A to ground.
Pad numbers are a library convention. Document 85604 labels the cathode
band. Drawing 20543 shades the left end without a polarity legend.
Confirm the BZT03 band against the exact part marking before assembly.

## Forming window

Vishay 86158 p. 2 requires **strictly more than 1.5** between glass
and bend. Measure from each actual glass end to the first tangent of
the bend, including any earlier onset of curvature. Keep stress off
the glass. Use a rounded tool and clamp the wires as shown in Fig. 2
(minimum 2.5 kg in the note's units, visible light clamp marks, over
2.5 kg for simultaneous bending). Trim the leads sequentially per
p. 1, Fig. 1.

For a 90° quarter-circle bend let P be pitch, L maximum glass length
and R the wire **centreline** radius. The horizontal run consumed by
the curve is R. Select R = 1.25–1.30 after forming. At the smallest R
the inner radius R − wire diameter / 2 is at least 0.95 for DO-35
and 0.84 for SOD-57. Qualify those radii with the forming tooling.
Vishay gives no numerical radius in 86158.

Allow at most 0.15 axial displacement of the body centre from the
fixture centre and 0.05 inward error per formed leg from its nominal
axis. Gauge each side independently. The minimum straight run is
`(P − L) / 2 − Rmax − 0.20`.

| Form | End to nominal hole axis at P = 10.16 | Minimum straight run | Margin above 1.5 | Minimum run at P = 7.62 |
|---|---:|---:|---:|---:|
| DO-35 | 3.13 | 1.63 | 0.13 | 0.36 |
| SOD-57 | 3.08 | 1.58 | 0.08 | 0.31 |

Both forms fit only within a controlled process. Reject a 7.62 pitch
under these constraints. If springback, seal geometry, tool access or
other errors consume the margin, increase pitch to satisfy
`P > L + 2 × (1.5 + Rmax + total inward error)` and qualify a separate
land. Never force a formed part into the holes.

## Insertion and board space

| Form | Nominal drill / round copper | Nominal radial play at max wire | Courtyard | Selected lead axis height above board |
|---|---:|---:|---:|---:|
| DO-35 | 0.90 / 1.60 | 0.15 | 13.2 × 3.6 | 2.00 ±0.10 |
| SOD-57 | 1.10 / 1.80 | 0.14 | 13.2 × 5.4 | 2.50 ±0.10 |

Both holes are plated through with 0.35 nominal annulus. Require finished
bores within ±0.05 of nominal after plating. Limit combined radial
misalignment through the board to 0.08 per lead, including formed leg,
hole location, tilt and insertion errors. Remaining radial play at minimum
bore is (0.85 − 0.60) / 2 − 0.08 = 0.045 and
(1.05 − 0.82) / 2 − 0.08 = 0.035 respectively. Confirm finished bore,
registration, residual copper ring, mask openings and solderability with
the fabricator. No paste is specified.

At minimum axis height, clearance under the largest body is 1.05
and 0.60 respectively. The vertical straight lead above the board
is at least 0.60 and 1.10 after subtracting Rmax. Check board thickness,
trimmed tails, access on both sides, actual lift and installed height
before release. Neither land assumes a formed 3D model.

Keep the installed body centre within 0.25 of nominal on each board
axis. The courtyard extends 0.72 and 0.62 beyond the outer pad edges
and at least 0.65 beyond either side of the displaced body. The bar at
X = −2.80 is 0.30 wide. Its nearest edge clears even the larger pad
by 5.08 − 0.90 − 2.95 = 1.23. The horizontal strokes at Y = ±1.35
and ±2.25 clear the displaced glass by at least 0.14 including half
the stroke width. Reference text sits above each courtyard.
