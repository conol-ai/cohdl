# Diodes Incorporated SOD323 package file evidence record (SOD-323 cross-check)

- Library coverage: independent cross-check of `sod::SOD2613X110N`.
- Document identity: Diodes Incorporated, "SOD323 Package Information",
  Rev. 2017-03-16 (March 2017), 5 pages.
- Official source: <https://www.diodes.com/assets/Package-Files/SOD323.pdf>,
  548,057 bytes. Not distributor-served.
- Retrieved: 2026-11-07.
- SHA-256: `40af15e4e467bfc8022cc30ba8988a8211e22e468c7b37a683f259474e36639a`.

## Facts used

- Page 1, "Package Outline Dimensions": He (lead span) 2.30-2.70, E (body
  length) 1.60-1.80, D (body width) 1.20-1.40, A2 (body height) 1.00-1.10,
  A1 (stand-off) max 0.10 (typ 0.05, no minimum), b (lead width) 0.25-0.35,
  c (lead thickness) 0.10-0.15, L 0.20-0.40 mm. Polarity: cathode band.
- Heights, read against the drawing: A2 runs from the body top to its
  underside and A1 from there to the seating plane, so the overall height is
  A1 + A2 = 1.00-1.20 mm (typ 1.10). An earlier record took A2 alone (1.10 max)
  as the overall height and refused KiCad's 1.11 mm SOD-323 body on it; read
  against the drawing that body fits and is vendored (RFC-035 rung 2).
- Page 1, "Suggested Pad Layout": X = 0.590, Y = 0.450, X1 = 2.700 mm, i.e.
  2.11 mm centres and a 1.52 mm gap.

The PDF is not redistributed by this repository. Download it from the
official source and verify the recorded SHA-256 before auditing the land.
