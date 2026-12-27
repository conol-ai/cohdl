# Samtec TSW straight headers

## Orders and circuit ends

In `connectors::headers::samtec_tsw`, replace hyphens with underscores
and prefix the order with SAMTEC_ for the device or CON_SAMTEC_ for
the part. The land is FP_SAMTEC_TSW_RxNN_Cmmm with uppercase X,
R rows, two-digit columns and post length in mils. Orders with the
same land share an above-board envelope. Check tail and finish by
order even when the land matches. There are no implied substitutes.

Millimetres, from inches × 25.4. Ends give circuits from bottom to
top at the left and right ends of the component view. A is nominal
body length. L is overall pin length REF, C the exposed post, H the
reference height above the board. Projection assumes a 1.60 board.

| ID | Order | Rows × columns | Ends | A | L | C | H | Tail | Projection |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| R04965 | TSW-101-07-G-S | 1 × 1 | 1 → 1 | 2.54 | 10.922 | 5.842 | 8.382 | 2.54 | 0.94 |
| R04967 | TSW-101-23-L-D | 2 × 1 | 1/2 → 1/2 | 2.54 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04968 | TSW-101-23-L-S | 1 × 1 | 1 → 1 | 2.54 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04971 | TSW-102-23-L-D | 2 × 2 | 1/2 → 3/4 | 5.08 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04972 | TSW-102-23-L-S | 1 × 2 | 1 → 2 | 5.08 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04973 | TSW-103-23-L-D | 2 × 3 | 1/2 → 5/6 | 7.62 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04974 | TSW-103-23-L-S | 1 × 3 | 1 → 3 | 7.62 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04976 | TSW-104-23-L-D | 2 × 4 | 1/2 → 7/8 | 10.16 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04977 | TSW-104-23-L-S | 1 × 4 | 1 → 4 | 10.16 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04980 | TSW-105-23-L-D | 2 × 5 | 1/2 → 9/10 | 12.7 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04981 | TSW-105-23-L-S | 1 × 5 | 1 → 5 | 12.7 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04983 | TSW-106-23-L-D | 2 × 6 | 1/2 → 11/12 | 15.24 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04984 | TSW-106-23-L-S | 1 × 6 | 1 → 6 | 15.24 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04986 | TSW-107-23-L-D | 2 × 7 | 1/2 → 13/14 | 17.78 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04988 | TSW-108-23-L-D | 2 × 8 | 1/2 → 15/16 | 20.32 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04989 | TSW-108-23-L-S | 1 × 8 | 1 → 8 | 20.32 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04990 | TSW-109-23-L-D | 2 × 9 | 1/2 → 17/18 | 22.86 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04992 | TSW-110-08-G-D | 2 × 10 | 1/2 → 19/20 | 25.4 | 13.462 | 5.842 | 8.382 | 5.08 | 3.48 |
| R04993 | TSW-110-08-L-D | 2 × 10 | 1/2 → 19/20 | 25.4 | 13.462 | 5.842 | 8.382 | 5.08 | 3.48 |
| R04994 | TSW-110-23-L-D | 2 × 10 | 1/2 → 19/20 | 25.4 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04996 | TSW-111-23-L-D | 2 × 11 | 1/2 → 21/22 | 27.94 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04997 | TSW-112-23-L-D | 2 × 12 | 1/2 → 23/24 | 30.48 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04998 | TSW-113-23-L-D | 2 × 13 | 1/2 → 25/26 | 33.02 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R04999 | TSW-114-23-L-D | 2 × 14 | 1/2 → 27/28 | 35.56 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05000 | TSW-115-23-L-D | 2 × 15 | 1/2 → 29/30 | 38.1 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05001 | TSW-116-08-L-D | 2 × 16 | 1/2 → 31/32 | 40.64 | 13.462 | 5.842 | 8.382 | 5.08 | 3.48 |
| R05002 | TSW-116-08-L-S | 1 × 16 | 1 → 16 | 40.64 | 13.462 | 5.842 | 8.382 | 5.08 | 3.48 |
| R05004 | TSW-116-23-L-D | 2 × 16 | 1/2 → 31/32 | 40.64 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05005 | TSW-116-23-L-S | 1 × 16 | 1 → 16 | 40.64 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05007 | TSW-117-23-L-D | 2 × 17 | 1/2 → 33/34 | 43.18 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05008 | TSW-120-07-T-T | 3 × 20 | 1/2/3 → 58/59/60 | 50.8 | 10.922 | 5.842 | 8.382 | 2.54 | 0.94 |
| R05012 | TSW-124-23-L-S | 1 × 24 | 1 → 24 | 60.96 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05013 | TSW-130-07-T-S | 1 × 30 | 1 → 30 | 76.2 | 10.922 | 5.842 | 8.382 | 2.54 | 0.94 |
| R05014 | TSW-132-07-L-T | 3 × 32 | 1/2/3 → 94/95/96 | 81.28 | 10.922 | 5.842 | 8.382 | 2.54 | 0.94 |
| R05015 | TSW-132-08-L-D | 2 × 32 | 1/2 → 63/64 | 81.28 | 13.462 | 5.842 | 8.382 | 5.08 | 3.48 |
| R05016 | TSW-132-23-L-T | 3 × 32 | 1/2/3 → 94/95/96 | 81.28 | 11.303 | 5.842 | 8.382 | 2.921 | 1.321 |
| R05017 | TSW-150-14-T-S | 1 × 50 | 1 → 50 | 127 | 13.462 | 8.128 | 10.668 | 2.794 | 1.194 |

## Reading DS

- P. 1, space 1, 01 through 50 positions per row, every position
  filled. Straight, no locking lead, clip or omitted pin. Table 2
  selects TSW-50-S, RTSW-50-D (note 10 permits TSW-50-D), TSW-50-T.
  Black DuPont PBT UL 94 V-0, phosphor bronze. T in the final field
  fills **three** rows. Q would omit the middle row.
- The finish field precedes the row. G gives 10 µin (0.254 µm) gold
  contact and 3 µin (0.0762 µm) gold tail. L gives 10 µin selective
  gold contact and matte tin tail. T gives matte tin on both ends.
  Tin thickness and underplate are unspecified. P. 5 Table 7 concerns
  band marks for tin, not plating thickness.
- Pp. 2–3 Figs. 1 and 3. View down the posts, +Y down. For S rotate
  the single numbered column clockwise. For D and T rotate the .100
  spacing view anticlockwise, putting 01 below 02 and 03 on triples.
  No reflection. Use only the numbering of the spacing diagram, with
  Fig. 1 straight terminals. For zero-based column i and row j from
  the bottom, circuit = 1 + iR + j, x = (2i + 1 − N) × 1.27,
  y = (R − 1 − 2j) × 1.27. Required passive Pn goes to circuit n.
  Mark unused circuits nc. Establish pin 1 on the unkeyed mate too.
- A = N × .100 inch, Table 8 ±.015 for S/D, +.010/−.015 for T.
  Depth R × .100 REF, seat to insulator top .100 REF, C ±.008.
  Note 3 gives .005 maximum height variation, note 7 allows 2°
  post and tail sway, note 12 gives .020 maximum cut flash.
- P. 6 Table 1 to p. 5 Table 4, straight terminal T-1S6-xx-XXX-2.
  In mils (lead → xx, C, L), 07 → 07, 230, 430. 08 → 08, 230,
  530. 23 → 16, 230, 445. 14 → 08, 320, 530. Table 1's additional
  pin types accommodate bends in p. 4 Fig. 5. Straight -08 uses
  the same terminal in both rows per Fig. 1. The asymmetric -LA/-RA
  tolerance does not apply. H = C + .100 inch. Tail = L − H.
  No maximum seated height or guaranteed minimum projection follows.

## Board process and limitations

DS gives a .025 inch square post, no recommended PCB bore. Use the
Samtec vertical strip process in this library for soldered PTH.
Specify Ø1.15 finished after plating, target ±0.05, 1.85 square
copper on 1 and Ø1.85 elsewhere. Nominal copper gap 0.69. Annulus
0.35 nominal, 0.325 at largest bore before registration. A nominal
0.635 square spans 0.898 diagonally, leaving 0.101 radially at
minimum bore. A 2° tilt over 1.60 uses 0.056. This budget excludes
post size and array position error. Gauge the full strip, especially
long and triple arrays, against production holes. Confirm drill
compensation, mask, annulus, solder fill and protrusion. Allow extra
underside space for -08. Qualify the process for PBT and the selected
finish, including gold removal if required. No oven profile, press fit,
wire-wrap qualification, voltage or current rating follows from DS.
D001 cannot check voltage. Check the mate, stroke and service space.

Library silk runs 1.40 outside end centres with a dot below pin 1.
The centred courtyard adds 0.90 per end to A and 1.03 per side to
nominal depth for cut variation, flash and marking. STEP shows a
seated insulator envelope and square posts, omitting reliefs, tips,
finish boundaries and below-seat tails. Heights remain unknown for
limit checks. No outside 3D data supplied. Original drawing-based
models await human review in connector-tsw-ds-strips.

## Private evidence

TSW-XXX-XX-XXX-X-XX-XXX issue DS, original drawing date 1988-08-24,
revision date unknown. All six sheets of inputs/doc/tswm.pdf were
read locally. SHA-256
`047ecedcc921fb0aed7127f08b9ba0fc1200d92d33fb7ded1b311d0ed8f42063`.
See [source register](README.md#tsw-straight-strips) for the locator
from inputs/doc/sources.txt and [comparison](samtec-vertical.evidence.md#private-drawing-trail)
for the partial CW sheet. CW agrees on terminal lengths but gives
different cut allowances. DS controls. The digest identifies only the
private copy, including in generated served-hash fields. No direct
retrieval, vendor authentication or redistribution grant. The title
block requires written consent. No CAD used.
