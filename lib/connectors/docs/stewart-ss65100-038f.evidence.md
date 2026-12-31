# Stewart Connector SS65100-038F

[CT650085F revision B4](https://xonstorage.z8.web.core.windows.net/pdf/belfuse_ss65100038f_apr22_xonlink.pdf) (2 pages, SHA-256 `a85b85baf92c62b147c3e18e325cd45361e160e4e7fd643ccd6624cf6793eda8`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

Sheet 1 of the drawing (PDF p. 1) lists both the 30 and 50
microinch options. This part uses the 30 microinch row and the
shielded case. Do not use the drawing for the unshielded 030F.
The drawing gives a 260 °C, 10 s maximum. Confirm the soldering
profile with the manufacturer.

## Component view

Use the metric centerline dimensions. P1 is in the upper left of
the PCB view. Its row is 2.54 mm behind P2. Adjacent numbers step
1.27 along X, hence the first and last contacts span 11.43.
From the even row, move 6.35 toward +Y to the pegs. The shield
stakes sit 3.89 back from the pegs on 15.75 centers. Both stakes
connect to the same shield. Route the common shield explicitly.
The two unplated locating holes sit on 11.43 centers.

The drawing specifies finished diameters of 0.89 ±0.08 for the
ten contacts, 1.65 ±0.08 for the stakes and 3.18 to 3.25 for
the two locating holes. The nominal 3.20 for the pegs must stay
within that range after fabrication. The 1.50 and 2.45 annular
land diameters are library choices, with nominal rings of 0.305
and 0.400. The through-hole geometry has no solder paste. Check
lead, peg and shield projection and clearance on the underside.

## Outline

Use 16.51 × 17.27 × 17.27 mm maxima. The 6.78 maximum places
the peg axes relative to the +Y face of this envelope. The shield
stakes and the locating hardware do not define extra signals.

## Manufacturer and source references

- `SS65100-038F` [Stewart Connector](https://www.cinch.com/media/drawings/products/ethernet-usb/dr-stw-ss65100-038f.pdf)
- `SS65100-038F` [drawing p. 1](https://xonstorage.z8.web.core.windows.net/pdf/belfuse_ss65100038f_apr22_xonlink.pdf) SHA-256 `a85b85baf92c62b147c3e18e325cd45361e160e4e7fd643ccd6624cf6793eda8`
