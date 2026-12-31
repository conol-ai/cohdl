# GCT USB4120-03-C

## Primary sources read on 2026-12-16

- `USB4120-03-C` [USB4120 drawing B, 2026-10-27](https://gct.co/files/drawings/usb4120.pdf) (SHA-256 `05017528a133c03aa4f983b1f2e053093f5de93a85243ba894f3610212dd7020`).
- `USB4120-03-C` [Product specification A2, 2024-07-15](https://gct.co/files/specs/usb4120-spec.pdf) (SHA-256 `816ea8c0b1db0e025343318a2e447caff37fa1c3947fe58917e8a406b4905e6c`).

The GCT drawing title block requires written consent to copy it (LIBRARY.md
section 2, condition 1). This package cites the drawing and its companion
specification by hash, following the USB4105 precedent. Recheck the revisions
before using different bytes.

## Electrical contract

Sheet 1 selects 3 microinch gold (03) and tape and reel with cap (C).
The USB 2.0 receptacle mates along +Z. Sheet 2 gives these assignments
on the component side. Keep both physical copies of DP and DN in the
layout and connect each pair to one net close to the receptacle.

| X (mm) | -2.75 | -1.25 | -0.75 | -0.25 | +0.25 | +0.75 | +1.25 | +2.75 |
|---|---|---|---|---|---|---|---|---|
| A row | A1 GND | A4 VBUS | A5 CC1 | A6 DP | A7 DN | A8 SBU1 | A9 VBUS | A12 GND |
| B row | B12 GND | B9 VBUS | B8 SBU2 | B7 DN | B6 DP | B5 CC2 | B4 VBUS | B1 GND |

Sheet 1 and specification p. 2 section 4 give 5 A for VBUS, 6.25 A
for GND, 1.25 A on A5/B5, 0.25 A per other contact, 48 V DC and
-25 to +85 °C. This part has no SuperSpeed contacts.

## Recommended PCB layout on sheet 2

All dimensions in mm. Tolerance ±0.05. Origin on the socket axis,
A1 at negative X and Y. Contacts measure 0.30 × 0.87 at
y = ±(1.30 - 0.87/2) = ±0.865. The B row is reversed in X.
Shield lands at (±2.40, ±2.15) are 1.35 × 1.10 with **horizontal**
plated slots 0.85 × 0.60. The round NPTH at (-3.75, 0) is Ø0.52.
The NPTH at (+3.75, 0) is a 0.72 × 0.52 horizontal slot. Do not swap
the peg holes or read the sheet 1 underside as the land pattern.

Allow for 0.95 shell stakes, board thickness and an unplated milled slot.
The mounted height is 6.50 nominal before adding the plug. Sheet 2 shows
a 10 × 4 pickup cap and 7.5 height during handling. The courtyard includes
its plan view. Reserve vertical clearance for the cap and for plugging.

SH1 to SH4 are the four shell terminations in row order, left to right.
GCT lists SHELL as GND. Connect SHIELD explicitly in the board design.
The current figures are collective for each power rail. Wire both CC pins
independently. The connector provides neither negotiation nor protection.
Check the cable, copper, enclosure and assembly process for the application.
The STEP body is a board-level view without a plug or placement tooling.
