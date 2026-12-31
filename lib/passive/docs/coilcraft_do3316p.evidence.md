# Coilcraft DO3316P power inductors

[SMT Power Inductors, Document 179](https://www.coilcraft.com/getmedia/68efbd05-4ed7-4d0c-b638-adab500812f7/do3316p.pdf)
was retrieved directly from Coilcraft on 2026-12-28. Both pages say
Revised 02/26/19. The page identifiers are 179-1 and 179-2. The 265,477
byte PDF has SHA-256
`cee6ea25ed0aeecd4217359305762e515516041eaa43aada161d4cc848a3b63d`.
LIBRARY.md §2 condition 3 applies. Package files alone exceed 27,288,503 B.
Only the evidence record travels with the package.

## Ordering and electrical characteristics

Each row links to the manufacturer's value page. These pages and its
[series table](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/)
were checked on 2026-12-28. Document 179-1 gives the value-specific
limits, test conditions, termination and tape options. M selects ±20%.
L specifies a gold finish over nickel on phosphor bronze. D is the 13-inch
reel code, 1,000 pieces per full reel. Order quantity and partial-reel
preparation need separate confirmation. Other terminations can have a
different height and length.

| Order | L (µH) | Max DCR (mΩ) | Typical SRF (MHz) | Isat (A) | Irms (A) |
|---|---:|---:|---:|---:|---:|
| [DO3316P-102MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-102/) | 1 | 9 | 100 | 9.0 | 6.8 |
| [DO3316P-103MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-103/) | 10 | 38 | 30 | 3.8 | 3.9 |
| [DO3316P-104MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-104/) | 100 | 280 | 9 | 1.2 | 1.3 |
| [DO3316P-223MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-223/) | 22 | 85 | 19 | 2.3 | 2.7 |
| [DO3316P-332MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-332/) | 3.3 | 15 | 65 | 6.4 | 5.4 |
| [DO3316P-472MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-472/) | 4.7 | 18 | 45 | 5.4 | 4.8 |
| [DO3316P-473MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-473/) | 47 | 140 | 12 | 1.6 | 1.8 |
| [DO3316P-682MLD](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/do3316p-682/) | 6.8 | 27 | 38 | 4.6 | 4.4 |

The nominal inductance is the only typed quantity. The test uses
100 kHz, 0.1 Vrms and zero DC bias at 25 °C. Isat is the DC current
for a typical 10% loss of L relative to zero bias at 25 °C. Irms
is a thermal reference from 25 °C ambient. Note 6 gives no numeric
temperature rise. In the 22 µH row the 2.7 A thermal reference exceeds
the 2.3 A inductance-drop point. Check both curves and thermal conditions
for the intended operating point. The listed ambient range at Irms is
−40 to +85 °C. The total component temperature limit is +125 °C.

## Terminals and assembly

Use the readable top view in Document 179-2. The printed internal code is
on the left and the dash number on the right. A/1 on the left corresponds
to Start, B/2 on the right to Finish. These are local pin assignments.
The left silk stroke is a winding cue. The terminals are passive.
A 180° change exchanges winding ends while the same two pads still fit.
Confirm pickup orientation separately where coupling matters. No reel
rotation, supplier binding, alternate or short-name alias is supplied.

Read the **Recommended Land Pattern**, separate from the underside
terminal drawing. The printed millimetre dimensions are 2.92 by 2.79
for each pad with a centre pitch of 10.29. The inch values 0.115,
0.110 and 0.405 convert to 2.921, 2.794 and 10.287 mm. Use the printed
metric values throughout. The resulting centres are (±5.145, 0) mm,
with an inner gap of 7.37 mm and an outer span of 13.21 mm.

The underside terminal faces are 2.54 mm squares with 7.62 mm inner
separation. Their centres are ±5.08 mm from the same midpoint, 0.065 mm
inboard of the pad centres. Nominal copper extends 0.125 mm at each heel
and 0.255 mm at each toe. Transverse clearance is 0.125 mm per side.
Confirm paste and mask settings with the assembly process.

## Mechanical envelope

For the L finish the maximum overall limits are 12.95 × 9.40 × 5.21 mm
(Document 179-2). The footnote for optional tin finishes does not apply
to these eight orders. Use the midpoint of the terminal pair as the
body datum. The 13.80 × 10.00 mm courtyard clears the copper ends by
0.295 mm and the stated body width by 0.30 mm on each side.

The STEP body is a maximum clearance envelope. It uses the end flat
3.18 ± 0.254 mm and centre flat 3.69 ± 0.254 mm at their upper limits,
connected by the straight edges of the plan view. The hull includes the
8.38 mm round core at the common centre. Its whole height is reserved
to 5.21 mm because the drawing does not locate the winding and base
in Z separately. Check the actual assembly before nesting adjacent
parts close to the clipped corners.
