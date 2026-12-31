# Hirose BM28B0.6, 40 signals and two power contacts

[BM28 series catalogue, February 2022, 11 pages](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7135/PdfFile_134137.pdf) (11 pages, SHA-256 `e90e30eb2eb65551ec2d81513a8f21c552bc36441313c8dcb41d3bbd3f1462af`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

## Which parts mate

| Order code | Manufacturer item | Drawing |
|---|---|---|
| `BM28B0.6-40DP/2-0.35V(51)` | [CL0673-5018-0-51](https://www.hirose.com/product/p/CL0673-5018-0-51) | header p. 5 |
| `BM28B0.6-40DS/2-0.35V(51)` | [CL0673-5019-0-51](https://www.hirose.com/product/p/CL0673-5019-0-51) | receptacle p. 6 |

Use the February 2022 edition on the cover. The copy also bears a
February 2024 copyright imprint. Page 4 defines /2 as two power
contacts. The 40-position rows list ordering option (51). The 0.60 mm
stack is the mated separation. The header alone is 0.465 mm tall,
the receptacle 0.60 mm. These are drawing nominals. See p. 3 for the
30 V rating and the separate signal and power current limits.

## Electrical grouping and orientation

There are **42 electrical terminals and 44 solder lands per half**.
Power feet 41 and 42 form PWR_L. Feet 43 and 44 form PWR_R.
Choose the nets at the design level. Each end is one conductor and
must never carry two different nets. For a used end, route both
feet on that board. There is no extra bridging copper in the land.

Pages 5 and 6 state that the connector has no polarity. In this
library the origin is centred on the pattern. Board y increases down.
At the left of the header signal array the lower position is 1 and
the upper 2. Advance by 0.35 mm per pair. The receptacle reverses
the rows. Flip one board around the horizontal axis, keeping the
left ends together. This brings contacts and the two power pairs
onto their matching nets. Check the orientation in the assembly.
There is no mechanical protection against a reversed mate.

## Pattern and stencil in mm

Both drawings specify 20 columns with B = 6.65 between extremes and
0.18 wide signal pads. The nominal signal gap is 0.17. Page 9 calls
for a 0.08 mm stencil. Use the manufacturer's individual pattern
tolerances, do not scale the signal pitch to increase clearance.

| Side | Pad | Centre x | Centre y | Copper width × depth | Paste |
|---|---|---|---|---|---|
| DP | signal | −3.325 to +3.325 | ±0.5925 | 0.18 × 0.615 | same |
| DP | power | ±3.915 | ±0.325 | 0.52 × 0.40 | 0.52 × 0.32 |
| DS | signal | −3.325 to +3.325 | ±0.785 | 0.18 × 0.33 | same |
| DS | power | ±4.03 | ±0.745 | 0.53 × 0.31 | same |

On the header D = 7.31 measures the inner gap between power columns,
so x = ±(7.31 + 0.52)/2. Signal spans are 1.80 outside and 0.57
inside. The 1.05 and 0.25 dimensions locate the power lands. The
header power stencil uses 0.97 outer and 0.33 inner spans.
On the receptacle H = 8.06 is centre to centre. Its signal spans are
1.90 and 1.24, the power spans 1.80 and 1.18.

## Layout checks outside the land

Keep the hatched areas on pp. 5–6 insulated on the mounting side,
including the header ends (E ≥ 9.80, F ≥ 9.12, total depth ≥ 1.90)
and the centre strip under the receptacle. Review routes, exposed
vias, mask registration and solder volume on that layer. An all-layer
copper ban would also block unrelated routing on the opposite side.
The library does not enforce these surface-specific restrictions.
Confirm the board's fabrication limits before using a clearance below
the project's default. See pp. 9–11 for reflow and FPC support.

## Manufacturer and source references

- `BM28B0.6-40DP/2-0.35V(51)` [drawing p. 5](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7135/PdfFile_134137.pdf) SHA-256 `e90e30eb2eb65551ec2d81513a8f21c552bc36441313c8dcb41d3bbd3f1462af`
- `BM28B0.6-40DS/2-0.35V(51)` [drawing p. 6](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7135/PdfFile_134137.pdf) SHA-256 `e90e30eb2eb65551ec2d81513a8f21c552bc36441313c8dcb41d3bbd3f1462af`
