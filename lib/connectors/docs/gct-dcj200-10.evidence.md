# GCT DCJ200-10-A-K1-K, legacy jack

[DCJ200-10, revision X, 2026-08-13, OBSOLETE](https://gct.co/files/drawings/dcj200-10.pdf) (2 pages, SHA-256 `0db841faf12e33db5d3cdff36f6843cff12f9ed73b4e784eb67198237d9aa697`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

**Obsolete.** GCT marks the drawing OBSOLETE. This definition supports
maintenance of old boards. Do not specify it for a new sourcing plan.
Check the physical sample, including the absence of extra pegs, before
reusing the footprint. All measurements below are in mm.

### Ordering and circuit

Sheet 1 gives circuit A, black K1 and packing K. Rated 20 V DC,
5 A. The **pin** is Ø2.00 (+0/−0.05). The 2.05 dimension applies
to the hole in the mating plug. Its nominal outer diameter is 5.5.
Land 1 contacts the center. Spring 2 makes to shunt 3 with no plug.
All three terminals are passive. No center polarity is prescribed.

### Drilling

The manufacturer labels three plated slots on the mounting view.
There is no fourth hole or location for a peg in that view despite
the title block. The origin is the intersection of the socket axis
and the line through terminal 3. The front face lies at Y = 10.8.

| Pin | X | Y from front | Slot X × Y |
|---|---:|---:|---|
| 1 | 0 | −13.7 | 3.60 × 1.00 |
| 2 | 0 | −7.4 | 3.20 × 1.00 |
| 3 | 4.80 | −10.8 | 1.00 × 3.20 |

These are finished overall slot dimensions. Account for plating.
The drawing calls for ±0.05 on the PCB pattern. The additional
0.45 copper per side is a library choice. Verify the routing and
solder process with the fabricator. Allow for the mating plug and
panel in the enclosure.

## Manufacturer and source references

- `DCJ200-10-A-K1-K` [drawing p. 1](https://gct.co/files/drawings/dcj200-10.pdf) SHA-256 `0db841faf12e33db5d3cdff36f6843cff12f9ed73b4e784eb67198237d9aa697`
