# Micro-Fit 3.0 vertical dual-row headers

The seven orders below live in `connectors::headers::micro_fit_vertical`.
Each part name is MOLEX_ plus the order with underscores. The [local
drawing](molex-43045-0612-sales-drawing.pdf), SD-43045-005 G1, EC
UCP2016-4586 approved 2016-08-23, PDF created 2021-06-23, has SHA-256
`549ffa2364c390fcb90f9df06ff1a8a4aac621818f54e6d2f86de5a91d6febba`.
Use PDF page 1 of 2, printed sheet 1 of 1. See the source manifest
for the manufacturer's URL. The file was already present in the library.

## Order and dimension tables

Dimensions in mm. A excludes the end steps, B spans the terminal columns,
C spans the pegs. D is the end step height from the board (note 6).
Rows list circuits left to right in the land, circuit 1 row first.

| ID | Order | Finish | Rows | A | B | C | D | Land after FP_Molex_43045_ |
|---|---|---|---|---:|---:|---:|---:|---|
| R03002 | 43045-0413 | B | 1–2 / 3–4 | 9.65 | 3 | 9 | 6.74 | 0412 |
| R03003 | 43045-0613 | B | 1–3 / 4–6 | 12.65 | 6 | 12 | 6.74 | 0612 |
| R03005 | 43045-0813 | B | 1–4 / 5–8 | 15.65 | 9 | 15 | 1.60 | 08C |
| R03006 | 43045-1012 | A | 1–5 / 6–10 | 18.65 | 12 | 18 | 1.60 | 10C |
| R03007 | 43045-1013 | B | 1–5 / 6–10 | 18.65 | 12 | 18 | 1.60 | 10C |
| R03009 | 43045-1212 | A | 1–6 / 7–12 | 21.65 | 15 | 21 | 1.60 | 12C |
| R03011 | 43045-2012 | A | 1–10 / 11–20 | 33.65 | 27 | 33 | 1.60 | 20C |

The material chart and notes 1–2 give brass terminals in black glass-filled
LCP. Finish A uses reflowed matte tin, B selective gold at the contact and
matte tin on the tail, both over nickel. Each has its own order identity.
The common layout lets B reuse the 04 and 06 A lands and nominal bodies
in micro_fit_3. Their model appearance represents geometry only. Both
10-circuit orders use one new land. No inferred ratings or substitutes.

## Component view and board process

Rotate the upper-right PCB layout 180 degrees in plane. The lower right
circuit 1 moves to (0,0), circuit 2 to (3,0), last to (B,3). With N
columns, circuits i and i+N occupy (3(i−1),0) and (3(i−1),3) for i=1…N.
Each has one passive solder tail. There are no additional solder tabs.
Allow both insulating pegs even on one-peg assemblies. Their unplated
holes lie at (−3,3.94) and (B+3,3.94), 0.94 beyond the second row.
Check the drawing tolerances on pitch (3 ±0.10 non-accumulating), B
and C (±0.10), peg offsets (3 ±0.08 and 0.94 ±0.05).

All finished holes target 1.02 ±0.05. The library's round 1.50 copper
is a process choice with 0.24 nominal radial ring around a plated hole.
The 0.64 square terminal has a nominal 0.905 diagonal. Check actual
formed tails, peg fit, plating, registration and insertion across the
array. The recommended board is 1.57 thick. A 3.18 typical tail extends
about 1.61 below it before solder. No underside keepout is enforced.

The side view puts the housing between y=−2.47 and +4.90 (depth 7.37),
with the latch reaching +6.30. Nominal overall size is (A+0.50) × 8.77
× 9.91 above the board. New rectangular courtyards add 1 per end and
1.25 per side around this stepped envelope. The dot lies outside the
circuit 1 face. Existing 04 and 06 courtyards retain their original
nominal margin. Check dimensional tolerances, harness, release and
mating access separately. The six-way view cannot establish cavity
keying at 08, 10, 12 or 20. Obtain the corresponding mating views
before modelling those bodies or relying on plug fit.
