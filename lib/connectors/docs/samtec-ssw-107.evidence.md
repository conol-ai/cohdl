# Samtec SSW-107-01-L-S

## Sources checked on 2026-12-17

- `SSW-107-01-L-S` [Assembly CM, original drawing dated 1987-06-12](https://suddendocs.samtec.com/prints/ssw-1xx-xx-xxx-x-xx-xxx-xx-mkt.pdf) (3 pages, SHA-256 `890f20796637b7947c7655aabf919d055b56988a01c20338b635f2daf35b051f`). The sheet gives no date for CM itself.
- `SSW-107-01-L-S` [Recommended SSW single-row PCB layout, SSW-S rev A, undated](https://suddendocs.samtec.com/prints/ssw-s.pdf) (1 page, SHA-256 `f0da4d42482916595034a3c2ea5e2c60f2901a64003b252ff43859f8c854d898`).
- `SSW-107-01-L-S` [SSW/SSQ catalogue F-226, undated](https://suddendocs.samtec.com/catalog_english/ssw_th.pdf) (1 page, SHA-256 `6d89f5c186a49e0f52f37d7bf7b5095081aff8f98e5ba18a85b0811caaf6f509`).

The proprietary notice in the assembly title block requires Samtec's
written consent to reproduce that drawing (LIBRARY.md section 2,
condition 1). Adding any of the three PDFs would also exceed the package
size threshold in condition 3.

## Part and electrical limits

Assembly sheet 1, Fig. 1 and Table 2 specify a straight seven-position
single row with style 01 through-hole tails. F-226 p. 1 gives L plating
(10 µin gold on the contact and tin on the tail). Use the SSW column
and a compatible 0.025 inch square post. The DC rating is 655 V and
the AC rating is 465 V. The 4.7 A per pin figure is for an SSW/TSM
pair with two pins powered. Check derating for the actual population
and check PCB clearances independently.

## Board convention

The layout drawing gives the 2.54 mm pitch and 1.04 mm hole. This
single row has no key. P1 is the square land on the left in component
view. P4 is the origin and P7 is 15.24 mm from P1. Choose the mating
board's numbering to agree after the board flip. The 1.70 mm land
diameter (side for P1) is a library choice. It gives 0.33 mm nominal
annulus. Confirm the finished plated hole and tolerances with the fab.

Inch dimensions govern on the assembly drawing. The body is
(7 × 0.100 + 0.020) ±0.010 inch long and 0.095 inch wide (reference).
The model uses the upper height (0.335 + 0.005) × 25.4 = 8.636 mm.
It ends at the seating plane. Reserve space on the far side for the
style 01 tail, 0.104 ±0.005 inch from the seating plane, less the
board thickness. The pin cross section is reference only.
