# Samtec SSW straight single-row sockets

## Scope and source copies

The [source manifest](README.md#ssw-single-row-through-hole-sockets)
maps every order to both prints, with the source URLs and file hashes.
The private copies in inputs/phase3/doc and their adjacent .source.json
records were supplied together. The recorded final URLs match the
requested URLs. Checks of size, SHA-256, page count, title blocks and
rendered views on 2026-12-27 establish which copies were used. There
was no independent retrieval or authentication.

* samtec-ssw.pdf, 491233 bytes, recorded 2026-12-24 12:44:36 UTC.
  SSW-1XX-XX-XXX-X-XX-XXX-XX revision CM, three sheets. Original
  drawing dated 06/12/1987, CM release date unstated. Sheet 1 gives
  the ordering block, Tables 1, 2 and 4, Fig. 1, notes and tolerances.
  Sheet 2 Figs. 2 and 4 show options absent here. Sheet 3 Fig. 3
  establishes the single-row sequence. No polarizer or notch is fitted.
* samtec-ssws.pdf, 11964 bytes, recorded 2026-12-24 12:35:00 UTC.
  SSW-S A, one sheet, release date unstated. Read the single-row
  layout from the rendered drawing. It has no usable text layer.

The CM proprietary note in the sheet 1 title block requires written
consent for reproduction (LIBRARY.md §2 condition 1). Both PDFs also
meet condition 3 because the existing package exceeds 27,288,503 bytes.
No redistribution permission was established for either file. Only
measurements and references are included. No outside CAD was used.

## Ordering and contacts

In connectors::headers::samtec_ssw_single use CON_SAMTEC_ followed by
the MPN with underscores for hyphens. Each order has its own electrical
declaration and primary entry. CM permits 01 through 50 positions.
Final S selects the SSW-XX-S housing. No RA or LL suffix is present.
The three lead styles use standard insertion force. These are drawing
matches only. Availability and interchangeability are unverified.

| ID | MPN | Contacts | Finish | Contact series | B nominal (mm) | Span (mm) | Land |
|---|---|---:|---|---|---:|---:|---|
| R03880 | SSW-102-01-L-S | 2 | L | C-08-1 | 2.6416 | 2.54 | `FP_SAMTEC_SSW_1X02` |
| R03881 | SSW-102-02-G-S | 2 | G | C-08-2 | 4.9276 | 2.54 | `FP_SAMTEC_SSW_1X02` |
| R03882 | SSW-102-02-L-S | 2 | L | C-08-2 | 4.9276 | 2.54 | `FP_SAMTEC_SSW_1X02` |
| R03884 | SSW-103-01-L-S | 3 | L | C-08-1 | 2.6416 | 5.08 | `FP_SAMTEC_SSW_1X03` |
| R03888 | SSW-104-01-L-S | 4 | L | C-08-1 | 2.6416 | 7.62 | `FP_SAMTEC_SSW_1X04` |
| R03891 | SSW-104-02-L-S | 4 | L | C-08-2 | 4.9276 | 7.62 | `FP_SAMTEC_SSW_1X04` |
| R03894 | SSW-105-01-L-S | 5 | L | C-08-1 | 2.6416 | 10.16 | `FP_SAMTEC_SSW_1X05` |
| R03895 | SSW-106-01-L-S | 6 | L | C-08-1 | 2.6416 | 12.70 | `FP_SAMTEC_SSW_1X06` |
| R03899 | SSW-107-01-G-S | 7 | G | C-08-1 | 2.6416 | 15.24 | `FP_SAMTEC_SSW_107_01_L_S` |
| R03901 | SSW-108-01-G-S | 8 | G | C-08-1 | 2.6416 | 17.78 | `FP_SAMTEC_SSW_1X08` |
| R03902 | SSW-108-01-L-S | 8 | L | C-08-1 | 2.6416 | 17.78 | `FP_SAMTEC_SSW_1X08` |
| R03905 | SSW-108-03-G-S | 8 | G | C-08-3 | 10.0076 | 17.78 | `FP_SAMTEC_SSW_1X08` |
| R03907 | SSW-109-01-L-S | 9 | L | C-08-1 | 2.6416 | 20.32 | `FP_SAMTEC_SSW_1X09` |
| R03909 | SSW-110-01-G-S | 10 | G | C-08-1 | 2.6416 | 22.86 | `FP_SAMTEC_SSW_1X10` |
| R03910 | SSW-110-01-L-S | 10 | L | C-08-1 | 2.6416 | 22.86 | `FP_SAMTEC_SSW_1X10` |
| R03911 | SSW-110-03-G-S | 10 | G | C-08-3 | 10.0076 | 22.86 | `FP_SAMTEC_SSW_1X10` |
| R03912 | SSW-112-01-G-S | 12 | G | C-08-1 | 2.6416 | 27.94 | `FP_SAMTEC_SSW_1X12` |
| R03913 | SSW-112-01-L-S | 12 | L | C-08-1 | 2.6416 | 27.94 | `FP_SAMTEC_SSW_1X12` |
| R03915 | SSW-114-01-L-S | 14 | L | C-08-1 | 2.6416 | 33.02 | `FP_SAMTEC_SSW_1X14` |
| R03917 | SSW-115-01-L-S | 15 | L | C-08-1 | 2.6416 | 35.56 | `FP_SAMTEC_SSW_1X15` |
| R03918 | SSW-115-01-T-S | 15 | T | C-08-1 | 2.6416 | 35.56 | `FP_SAMTEC_SSW_1X15` |
| R03919 | SSW-116-01-L-S | 16 | L | C-08-1 | 2.6416 | 38.10 | `FP_SAMTEC_SSW_1X16` |
| R03920 | SSW-117-01-L-S | 17 | L | C-08-1 | 2.6416 | 40.64 | `FP_SAMTEC_SSW_1X17` |
| R03922 | SSW-118-01-L-S | 18 | L | C-08-1 | 2.6416 | 43.18 | `FP_SAMTEC_SSW_1X18` |
| R03924 | SSW-119-01-L-S | 19 | L | C-08-1 | 2.6416 | 45.72 | `FP_SAMTEC_SSW_1X19` |
| R03927 | SSW-120-01-L-S | 20 | L | C-08-1 | 2.6416 | 48.26 | `FP_SAMTEC_SSW_1X20` |
| R03929 | SSW-124-01-G-S | 24 | G | C-08-1 | 2.6416 | 58.42 | `FP_SAMTEC_SSW_1X24` |
| R03930 | SSW-130-01-T-S | 30 | T | C-08-1 | 2.6416 | 73.66 | `FP_SAMTEC_SSW_1X30` |

CM sheet 1 specifies spring-temper phosphor bronze contacts. L is
10 µin selective gold at the contact and matte tin on the tail. G is
20 µin gold at the contact and 3 µin gold on the tail. T is matte tin
on both surfaces, permitted here with style 01. The exclusion for
low-force styles 21 through 24 does not apply.

## Mating and electrical limits

Enter from the open face along the board normal toward the PCB.
The unkeyed row can be reversed. CM Fig. 3 marks 01 at the left
in the single-row view. Match that end across the facing boards.
Each Pi is one passive contact on pad i. Connect it or mark it nc.

Neither print specifies a qualified square post size or tolerance,
minimum engagement, maximum penetration, contact wipe, bottoming
limit, mated spacing or insertion force in newtons. Obtain the exact
post and socket mating specifications for each style and finish.
Across the stack tolerances, subtract the face gap from the free
post length and check both engagement limits and bottom clearance.
The .031 × .016 inch REF section describes the solder tail. The
contact pushout force in note 3 is a retention test. Neither fixes
mating requirements.

No working AC/DC voltage, current versus temperature and loaded pins,
or service temperature is established. D001 has no voltage limit here.
Batch 024's electrical questions remain open. The older seven-way L
record cites a separate catalogue unavailable for this verification.
Its post size and electrical limits are excluded, including for the
seven-way G order. Do not transfer ratings from a header or pair.

## Seating and solder process

CM Fig. 1 and Table 2 use inches. Apply the title block ±.005 inch
to B. G in that table controls multi-row spacing. C is for bent leads.
The following projections assume a flush seat and exactly 1.60 mm PCB.

| Style | B (in) | B min..max (mm) | Projection min..max (mm) |
|---|---:|---:|---:|
| 01 | .104 | 2.5146..2.7686 | 0.9146..1.1686 |
| 02 | .194 | 4.8006..5.0546 | 3.2006..3.4546 |
| 03 | .394 | 9.8806..10.1346 | 8.2806..8.5346 |

For both R03905 and R03911 the straight S column of Table 1
selects C-08-3-XXX. Use the 03 row of B independently of their
different spans. The extra tail extends on the solder side only.
Reserve far-side space for Bmax minus minimum board thickness,
plus fillet and assembly allowances. Check Bmin minus maximum
board thickness and seating gap for adequate solder reach.
Review tip sway (2° maximum), bow, cut flash, actual plated-hole
tolerances, solder process and full-array fit before fabrication.

## Land and body derivation

SSW-S A gives 2.54 mm pitch and 1.04 mm typical holes for the row.
Use 1.04 mm as the finished plated bore target and agree drill
compensation with the fabricator. The reference tail diagonal is
about 0.886 mm. This nominal comparison cannot prove insertion
under tolerance. CM Fig. 1 gives length (N × .100 + .020) ±.010
inch, width .095 inch REF and seated height .335 ±.005 inch.

In component view +X runs right, +Y down. Place pad i at
((2i − N − 1) × 1.27, 0) mm. The origin is the row midpoint.
The library uses 1.70 mm copper through all layers, square at
P1 and circular elsewhere, leaving 0.33 mm nominal annulus and
0.84 mm adjacent gap. The silk dot above P1 identifies the start.
New courtyard dimensions are (N + 1) × 2.54 mm along X and
4.40 mm across Y. This reserves 0.889 mm per end beyond maximum
length and about 0.99 mm per side beyond reference width. Review
the full service envelope separately. R03899 retains the existing
19.2 × 3.9 mm courtyard and unchanged land and STEP geometry.

New reference bodies use nominal length, 2.413 mm REF width and
8.636 mm upper seated height. The generator reuses the CM drawing
record keyed samtec-ssw-107 for the identical hash. The flat base
fills the standoff region. Shallow square marks on the top follow
the seven-way illustration's 1.12 mm opening and 0.33 mm relief
as graphical conventions only. They convey position and entry
direction. Do not measure cavities or insertion travel from them.
Springs, posts and tails below the seat are omitted. Equal row
counts can share this above-board model across finishes and tails.
