# GCT USB4135-GF-A

## Primary sources read on 2026-12-16

- `USB4135-GF-A` [USB4135 drawing A2, 2024-09-13](https://gct.co/files/drawings/usb4135.pdf) (SHA-256 `96941ffad52b3ee61a6388db4229b02cba07e2a47bb2bf9f94a3d751dfc20ac4`).
- `USB4135-GF-A` [Product specification A3, 2024-12-20](https://gct.co/files/specs/usb4135-spec.pdf) (SHA-256 `adeaf1f264b8999c4b40bfd7fd202543201a60246297be6906a83e08a59259a2`).

The GCT drawing title block requires written consent to copy it (LIBRARY.md
section 2, condition 1). This package cites the drawing and its companion
specification by hash, following the USB4105 precedent. Recheck the revisions
before using different bytes.

## Electrical contract

Sheet 1 selects gold flash (GF) and tape and reel (A). This receptacle
has six contacts for power only. The sheet 1 pin table and the component-side
pattern agree, left to right looking down with the mouth towards +Y.

| Contact | B12 | B9 | A5 | B5 | A9 | A12 |
|---|---:|---:|---:|---:|---:|---:|
| Signal | GND | VBUS | CC1 | CC2 | VBUS | GND |
| X (mm) | -2.75 | -1.52 | -0.50 | 0.50 | 1.52 | 2.75 |
| Copper width (mm) | 0.80 | 0.76 | 0.70 | 0.70 | 0.76 | 0.80 |

Sheet 1 and specification p. 2 section 4 give 3 A for VBUS, 4.25 A
for GND, 1.25 A on A5/B5, 48 V DC and -30 to +85 °C.

## Recommended PCB layout on sheet 1

Coordinates in mm. Tolerance ±0.05. The origin is the centre of the
mating face projected onto the board. The front pair of SMT shell feet
is at x = ±10.25/2, y = -2.85, with copper 1.80 × 1.50. The rear pair
is 3.58 further back, y = -6.43, with copper 1.80 × 1.35. The 1.20 long
contact pads end 0.13 behind the front edge of the rear pair, so their
centres are at y = -6.43 + 1.35/2 - 0.13 - 1.20/2 = -6.485.
The dot identifies B12. There are no drilled shell tabs. The component
outline does not set the board cut line or the plug keepout.

SH1 to SH4 are the four shell terminations in row order, left to right.
GCT lists SHELL as GND. Connect SHIELD explicitly in the board design.
The current figures are collective for each power rail. Wire both CC pins
independently. The connector provides neither negotiation nor protection.
Check the cable, copper, enclosure and assembly process for the application.
The STEP body is a board-level view without a plug or placement tooling.
