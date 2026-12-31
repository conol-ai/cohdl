# Four ERNI SMC male connector drawings

- [154763 index f, 2020-01-28](https://xonstorage.z8.web.core.windows.net/pdf/erni_154763_apr22_xonlink.pdf) (2 pages, SHA-256 `90ec5961cc84024c367ca43cadb6f292478baba57c5082b95bae25b7b258c485`).
- [254415 index e, 2015-06-26](https://xonstorage.z8.web.core.windows.net/pdf/erni_254415_apr22_xonlink.pdf) (2 pages, SHA-256 `0c57240679d4610bf3cf2feaff57578801ca68a7e0ceeb7a704f2f78c05a32b2`).
- [254587 index e, 2015-07-14](https://xonstorage.z8.web.core.windows.net/pdf/erni_254587_apr22_xonlink.pdf) (2 pages, SHA-256 `3c17de8dc5261f59ab36d788e47f88a86cca772c49447e56ea725ac7dce47bee`).
- [254588 index e, 2015-07-14](https://xonstorage.z8.web.core.windows.net/pdf/erni_254588_apr22_xonlink.pdf) (2 pages, SHA-256 `7d60ad95668145131dde0377062adb69cb90815ad122b4c3b73d9ee3f1de65c7`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

The individual order drawing in each PDF is on p. 1. The second
page is the distributor's wrapper. Use those order numbers as
drawn. The brand owner's series page is for identification.
Recheck geometry before substituting a different suffix.

## Vertical SMC-Q

The lower-right signal in each PCB proposal is **a1**. Both rows
count from right to left on 1.27 centers. The male contact order
here follows these three drawings, even where the generic 3.25 mm
stacking-height illustration on p. 22 of the 2014 catalogue
puts a1 at upper right. An unmated stacking dimension is not
the height above the board.

| Part | Contacts | Peg centers | Inner clip gap | Height in use | With pickup hood |
|---|---:|---:|---:|---:|---:|
| 254415 | 20 | 15.85 | 2.20 | 9.85 | 10.70 |
| 254587 | 16 | 13.31 | 2.60 | 6.75 | 7.60 |
| 254588 | 20 | 15.85 | 2.60 | 6.75 | 7.60 |

The 0.80 × 1.10 contacts are in rows 5.50 apart. Dimension
2.21 ±0.03 runs from the peg to the nearest signal column.
The two 20-position models differ in housing height and clip
pads. Use 1.20 × 2.70 on 254415 and 1.20 × 2.50 on the other two.

## Right-angle SMC-B 154763

Use the p. 1 sections and the proposal at lower left. The 10.77
locator spacing places the two 1.60 holes at X = ±5.385. The
6.35 array uses two rows of 0.80 square pads, at −2.00 and
−3.27 in Y. A1 is at (+3.175, −2.00) and B1 at (+3.175, −3.27).
The section shows the face 6.40 in front of the pegs and a
4.25 height. Do not center a 10.00 body on the signal pads.
The metal feet use the larger 1.20 × 2.70 lands.

On all four patterns the clips span 7.60, with the inner edge
of each 1.20 width 0.30 inside its peg axis. The 1.60 locating
holes are unplated, tolerance +0/−0.03. Keep both clips isolated
from signals. Reserve clearance for below-board pegs, the mate
and the assembly operation.

## Manufacturer and source references

- [ERNI series](https://www.te.com/en/products/brands/erni/erni-smc-connectors.html)
- `154763` [drawing p. 1](https://xonstorage.z8.web.core.windows.net/pdf/erni_154763_apr22_xonlink.pdf) SHA-256 `90ec5961cc84024c367ca43cadb6f292478baba57c5082b95bae25b7b258c485`
- `254415` [drawing p. 1](https://xonstorage.z8.web.core.windows.net/pdf/erni_254415_apr22_xonlink.pdf) SHA-256 `0c57240679d4610bf3cf2feaff57578801ca68a7e0ceeb7a704f2f78c05a32b2`
- `254587` [drawing p. 1](https://xonstorage.z8.web.core.windows.net/pdf/erni_254587_apr22_xonlink.pdf) SHA-256 `3c17de8dc5261f59ab36d788e47f88a86cca772c49447e56ea725ac7dce47bee`
- `254588` [drawing p. 1](https://xonstorage.z8.web.core.windows.net/pdf/erni_254588_apr22_xonlink.pdf) SHA-256 `7d60ad95668145131dde0377062adb69cb90815ad122b4c3b73d9ee3f1de65c7`
