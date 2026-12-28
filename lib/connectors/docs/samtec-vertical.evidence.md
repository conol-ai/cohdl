# Samtec straight vertical headers

## Order and circuit map

Use `connectors::headers::samtec_vertical`. Replace hyphens with underscores
in the order and prefix it with `SAMTEC_` for the device, `CON_SAMTEC_` for
the part or `FP_SAMTEC_` for the land. Each required passive Pn goes to
contact n. Mark unused circuits nc. None of these drawings establishes
operating voltage or current. D001 cannot check them. Qualify the chosen
mate, environment, board thickness and solder process separately.

All lengths below are mm converted from inches at 25.4 exactly. Upper
and lower refer to the component view, +Y down. H is the unmated
seat-to-tip reference stack. L is total straight pin length REF.

| Order | Print | Upper / lower or single | Finish | A × depth | L | Post C | Tail | H |
|---|---|---|---|---|---:|---:|---:|---:|
| HTSW-101-23-L-D | BQ | 2 / 1 | L | 2.54 × 5.0292 | 11.303 | 5.842 | 2.921 | 8.382 |
| HTSW-101-23-L-S | BQ | 1 | L | 2.54 × 2.4892 | 11.303 | 5.842 | 2.921 | 8.382 |
| HTSW-102-23-L-D | BQ | 2,4 / 1,3 | L | 5.08 × 5.0292 | 11.303 | 5.842 | 2.921 | 8.382 |
| HTSW-104-07-G-D | BQ | 2,4,6,8 / 1,3,5,7 | G | 10.16 × 5.0292 | 10.922 | 5.842 | 2.54 | 8.382 |
| HTSW-104-07-T-S | BQ | 1–4 | T | 10.16 × 2.4892 | 10.922 | 5.842 | 2.54 | 8.382 |
| HTSW-104-24-T-S | BQ | 1–4 | T | 10.16 × 2.4892 | 12.192 | 6.731 | 2.921 | 9.271 |
| TSW-104-24-T-S | DS | 1–4 | T | 10.16 × 2.54 | 12.192 | 6.731 | 2.921 | 9.271 |
| FTSH-108-02-F-DV-ES | ET + H | 2,4,…,16 / 1,3,…,15 | F | see ES below | formed | see below | SMT | unresolved |

## Straight through-hole strips

BQ and DS p. 1 select pitch code 1, all positions filled, S or D,
straight tails, no locking, polarizing or washer option. Table 2 gives
HTSW-50-S-LCP or HTSW-50-D-LCP in natural high-temperature LCP for
BQ. DS gives TSW-50-S in black PBT with phosphor bronze terminals.
Both insulators are UL 94 V-0. BQ does not identify the terminal alloy.
L selects 10 µin light selective gold on the contact and matte tin
on the tail. G selects 10 µin contact and 3 µin tail gold. T selects
matte tin on both in the applicable print. The drawings do not specify
an oven profile. Do not transfer process limits between the two plastics.

- P. 2 Fig. 1 and p. 3 Fig. 3 give pitch and contact order. Follow
  the .100 spacing diagram with the straight posts of Fig. 1. In S,
  01 starts at the bottom and numbers increase upwards. Turn clockwise.
  In D, 01 and 02 start at upper left and upper right. Turn anticlockwise
  to put 01 below 02 on the left. Neither operation mirrors the view.
  For N columns and zero-based i, x = (i − (N − 1)/2) × 2.54.
  S uses y = 0. D uses y = +1.27 for odds and −1.27 for evens.
  These strips are unkeyed. Establish pin 1 on the mating assembly too.
- A = N × .100 in. BQ gives +.005/−.015, DS Table 8 gives ±.015
  for S. Depth is REF, .098 or .198 for BQ and .100 for DS S.
  Fig. 1 gives .100 REF from seat to top of the insulator. BQ p. 6
  Table 1 gives (L, C) in inches for -07 (.430, .230), -23 (.445,
  .230), -24 (.480, .265). DS p. 6 Table 1 selects T-1S6-17-XXX-2
  for -24, C .265 and p. 5 Table 4 gives L .480. The partial CW
  sheet agrees on that selection. DS governs the finish and tolerances.
- Compute H = C + .100 and tail = L − H in inches. C is ±.008
  (0.2032 mm), sway up to 2°. The seat stack and L are references.
  No guaranteed maximum overall height or minimum protrusion follows.
  With 1.60 board stock the nominal projections are 0.94 for -07
  and 1.321 for -23/-24. Budget the mating stroke and underside clearance.
  Maximum cut flash on p. 1 is .010 in BQ and .020 in DS.
- The prints give .025 square REF and no PCB bore. Library choice
  for soldering is Ø1.15 finished plated, target ±0.05, Ø1.85 copper
  with 1.85 square on 1. The .635 square has a .898 diagonal. At the
  proposed minimum bore there is about .101 radial clearance before
  post and position variation. A 2° lean across 1.60 consumes about
  .056 of that. Annulus .350 nominal, .325 at largest bore before
  registration, adjacent copper gap .690. Have the fabricator compensate
  for plating. Verify post limits, array fit, solder fill and mask
  against actual parts and board tolerances before production.
- Silk box extends 1.40 beyond extreme centres, with a dot below 1.
  The library courtyard adds .90 per end to A and extends 2.30
  beyond outer rows for flash, marking and assembly access. STEP shows
  the seated insulator envelope and straight exposed posts. Reliefs,
  chamfers, plating boundaries and below-seat tails are omitted.
  Keep height limits unknown. No external 3D model was supplied.

## FTSH moulded end shrouds

ET p. 1 and p. 3 Fig. 6 select eight positions per row, double
vertical SMT, -02, moulded ES (minimum five, snap minimum nine).
The doubled contact count does not make this a sixteen-position shroud.
LCP UL 94 V-0, phosphor bronze, F contact 3 µin selective gold,
matte tin tail. Fig. 1 and Table 1 give .016 square REF posts,
A .075 (1.905) and B .070 REF contact area. The .115 +.005/−.003
dimension uses the bend per note 5. Nominal sheared tail span .23.
Use the moulded drawing for the housing. It gives (8 + 2) × .050 =
12.70 length, .175 = 4.445 depth and .178 = 4.5212 shroud height,
all REF from inches (the last is printed as 4.51 in brackets).
Layout H p. 3 Tables 2–3 show .175 for the moulded type and
8 × .050 + .101 = 12.7254 for the general ES outline. Allow for
both. The .194 height belongs to snap shrouds. The moulded shroud
base lacks a dimension to the seating plane and the wall sections are
unspecified. Obtain a seated section for the 3D body and clearance check.

**No locating holes for this order.** ET Fig. 6 depicts projections
under the moulded example. ET p. 1 assigns alignment pins to -A,
p. 2 Fig. 3 details those pins and p. 5 Table 2 separately lists
-ES and -ES-A. Layout H p. 1 Table 1 assigns the .040 hole to -A.
P. 3 Fig. 3 applies to ES and limits the .047 NPTH pair to EPC and EC.
Neither applies here. Check incoming parts for a flat, peg-free mounting
interface before assembly. Reject a pegged substitution.

H Figs. 1 and 3 show 01 lower left, 02 above, 03 next right.
Eight columns at .050 with x = −4.445 + i × 1.27. Use the inch
dimensions throughout. .029 × .110 gives .7366 × 2.794 copper.
From .270 overall, row centres are ±(.270 − .110)/2 = ±2.032 mm
after conversion. Inner gap 1.27, lateral gap .5334. H p. 2 Fig. 2
uses the same openings and .006 foil (0.1524). Paste is 1:1,
foil thickness is an assembly instruction. Check actual mask expansion
and stencil with the assembler. Library silk brackets clear the ends
of the copper, dot below 01. A 14.4 × 8.8 courtyard covers the larger
outline, copper and identification mark. Reserve vertical access for
the mate separately. No pick pad or tape option is assumed.

## Private drawing trail

Files under `inputs/doc/` entered this project on 2026-12-26 UTC.
The links in [the source register](README.md#vertical-header-sources) are manufacturer locators recorded in `sources.txt`.
Hashes identify the supplied files only, including where generated
records use the label “served SHA-256”. No direct download, current
revision or vendor authentication is claimed. The title blocks reserve
reproduction to written consent. No grant was supplied. Keep these
copies private under LIBRARY.md §2. No CAD was used to derive the lands.
Title dates below are original drafting dates. Revision release dates
and retrieval times are unknown unless separately indicated.

| Local copy | Issue and pages used | SHA-256 |
|---|---|---|
| htsw.pdf and identical samtec-htsw.pdf | BQ, 02/17/87, pp. 1–3, 6–7 of 7. The latter cache has the same final URL, 703738 bytes and timestamp 2026-12-24T12:34:57.693457Z in samtec-htsw.pdf.source.json. | `1b67562fde61dc2488bd76240e48c70399c0cffd9a1a62866d89535f186e49b4` |
| tswm.pdf | DS, 08/24/1988, pp. 1–3, 5–6 of 6 | `047ecedcc921fb0aed7127f08b9ba0fc1200d92d33fb7ded1b311d0ed8f42063` |
| tswmk.pdf | CW, 8-24-88, p. 1 of 1 supplied (sheet 1 of 4), comparison only | `845b5698f2a1c59f6de21091a4ddc913ec9eb054b29b983f5c83877dd3553583` |
| ftsh.pdf | ET, 10/12/1995, pp. 1–5 of 5 | `50a8d0ca3c8d5df0152d66171745f2a6911098617ae9774cb69d439ebd983b38` |
| ftsh-land.pdf | H, 2019-08-27 ECN-364793, pp. 1–4 of 4. P. 4 covers EJX only. | `caa205b92560423f3b0aea9c69d6c38340d1b7f01b0655092994450e935edcb3` |
