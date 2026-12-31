# SSM double vertical sockets

Private copies at inputs/phase3/doc, paired with .source.json retrieval
records dated 2026-12-24 UTC. The [manifest](README.md#samtec-vertical-smt)
records Samtec source URLs and hashes of the supplied files. No verified
redistribution rights. The drawings require written consent.

| ID | Order | Columns | Contacts | Entry bores |
|---|---|---:|---:|---:|
| R04890 | SSM-102-L-DV-BE | 2 | 4 | 4 |
| R04891 | SSM-103-L-DV | 3 | 6 | 0 |
| R04892 | SSM-103-L-DV-BE | 3 | 6 | 6 |
| R04894 | SSM-104-L-DV | 4 | 8 | 0 |
| R04895 | SSM-104-L-DV-BE | 4 | 8 | 8 |
| R04896 | SSM-106-L-DV-BE | 6 | 12 | 12 |
| R04897 | SSM-111-L-DV | 11 | 22 | 0 |

## Order and entry path

sam-ssm-dv.pdf AR p. 1 of 2 and sam-ssm-cat.pdf F-226 p. 1 of 1.
02–40 per row for DV. L means 10 microinch selective gold contact,
matte tin tail. Phosphor bronze, black LCP. AR plan, looking down
at the socket with +Y down, shows 01 at lower **right**, 02 above.
Pairs progress left every .100 inch. Preserve the same terminal map
for BE. Looking through the PCB reverses the view. Turning the
component over in placement does not select bottom entry.

F-226 lists 405 VAC and 573 VDC. Only the DC figure is encoded.
Check creepage and clearance on the assembled board. 5.2 A per pin
with TSW and 5.6 A with TSM each assume two powered pins. Check the
mate separately. Top insertion .171 to .285 inch or pass-through as
applicable. BE requires at least .219 inch **plus PCB thickness**
from below. Keep the opposite side clear for the mating strip and
verify pin section, length, registration and finished holes.

## Land derivation

sam-ssm-lands.pdf D pp. 2–3, 5–6 of 6, Figs. 4 and 6 and corresponding
stencils. Read inch callouts. Rectangles .040 wide. For outside span
O and inside gap G, length = (O − G)/2 and |Y| = (O + G)/4.

* DV uses .310 and .135, giving 2.2225 and 2.82575 mm.
* DV-BE uses .315 and .165, giving 1.905 and 3.048 mm.
  Each contact needs its own round .040 inch non-plated through
  opening on the same X at Y = ±1.27 mm. Nominal copper to bore
  edge is .0125 inch (0.3175 mm). These mechanical holes have no
  signal assignment. Verify the open path after fabrication.

Neither A nor LC was ordered. Omit both optional locator patterns.
Paste follows copper. Use .006 inch external stencil. The centred
courtyard adds 2 mm to nominal cut length and reserves 10.2 mm
across both rows for pad ends, assembly and marks.

## Model scope

F-226 DV gives .290 inch nominal seated height (7.366 mm), .200
width and .100 per column. AR gives ±.010 cut length, .200 REF
width, .288 REF housing and .292 +.002/−.005 to the bend. The
catalogue nominal lies inside that bend range. Do not treat the
bend datum as a guaranteed assembled maximum. Check seating, flash
and clearance on samples. No vendor model, pinned KiCad body or
supplier measurement was available. Original rung 4 solids represent
the nominal insulator envelope. Square marks use the .040 board
opening width as a visual convention, shallow to Z = 7 mm for top
entry or open through for BE. They do not specify the socket bore.
Contacts, feet, reliefs and springs are omitted.
