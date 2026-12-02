# Diodes Incorporated SOT23 package file evidence record (SOT-23-3 cross-check)

- Library coverage: independent cross-check of `sot::SOT3P190X290X130N`.
- Document identity: Diodes Incorporated, "SOT23 Package Information",
  Rev. 2017-01-30 (January 2017), 5 pages.
- Official source: <https://www.diodes.com/assets/Package-Files/SOT23.pdf>,
  549,814 bytes. Not distributor-served.
- Retrieved: 2026-11-07.
- SHA-256: `d4843d22b6c5502465b699ec9a5e42a83dbf54dd286b0eaa9e630956841b7608`.

## Facts used

- Page 1, "Package Outline Dimensions": H (body length) 2.80-3.00, B (body
  width) 1.20-1.40, C (lead span) 2.30-2.50, G 1.78-2.05, J (stand-off)
  0.013-0.10, K 0.890-1.00, K1 0.903-1.10, A (lead width) 0.37-0.51, M (lead
  thickness) 0.085-0.150 mm.
- Heights, read against the drawing: K1 is the overall height (seating plane
  to body top); K stops at the leads' underside. An earlier record named K as
  the height. KiCad's 1.20 mm SOT-23 body exceeds K1's 1.10 mm maximum either
  way, so this land's body is generated from this table (RFC-035 rung 4).
- Page 1, "Suggested Pad Layout": X = 0.8, Y = 0.9, C = 2.0 (row centre
  spacing), X1 = 1.35 (centre line to the outer edge of the right-hand land,
  i.e. 0.95 + 0.40), Y1 = 2.9 (= C + Y) mm.

The PDF is not redistributed by this repository. Download it from the
official source and verify the recorded SHA-256 before auditing the land.
