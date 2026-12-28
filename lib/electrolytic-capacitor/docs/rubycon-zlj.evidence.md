# Rubycon ZLJ standard radial orders

Capacitors Catalog Rev.75 AL_2507JP-1 (PDF p. 159, no explicit release
day identified, PDF created 2025-10-22). Private rub-al-catalog-2026.pdf,
159 pages, 28,369,676 bytes, fetched 2026-12-24 16:24:31 UTC from
<https://www.rubycon.co.jp/wp-content/uploads/catalog/aluminum-catalog.pdf>.
SHA-256 `6851ad4aa3b9e720a277fe0c80744b2283cfd09c12ba5585faaf7a6843413449`.
Evidence only under LIBRARY.md section 2 condition 2. See [source and process](README.md).

PDF pp. 13 and 81 (printed 12 and 80) specify Vdc, ZLJ, uF, M
(±20% at 120 Hz and 20 C), option, lead forming and DXL. Here both optional
fields are empty. Use the long straight leads on p. 82. Exclude coded
forming and taping (pp. 15–17) and all dotted EFU rows. The 100 V 47 uF
8 x 16 EFU row gives 820 mA and 140/630 mOhm. Only the unmarked row below
it matches this order. These are catalog combinations. Confirm the order
specification with Rubycon before production (p. 159).

## Standard size rows

PDF pages are one above the printed pages. Dimensions in mm, ripple in
mA RMS at 105 C, maximum Z in mOhm at +20 / -10 C, both at 100 kHz.
Use the p. 81 frequency multipliers away from 100 kHz. Range -40 to +105 C.

| MPN | PDF / column | V | uF | D x L | Max D x L | F / wire | Ripple | Z |
|---|---|---|---|---|---|---|---|---|
| 100ZLJ47M8X16 | 84 L | 100 | 47 | 8 x 16 | 8.5 x 17.5 | 3.5 / 0.6 | 780 | 200 / 900 |
| 100ZLJ680M16X40 | 84 L | 100 | 680 | 16 x 40 | 16.5 x 42 | 7.5 / 0.8 | 3510 | 27 / 81 |
| 35ZLJ1200M12.5X25 | 82 R | 35 | 1200 | 12.5 x 25 | 13 x 27 | 5 / 0.6 | 3200 | 19 / 57 |
| 50ZLJ1000M16X25 | 83 L | 50 | 1000 | 16 x 25 | 16.5 x 27 | 7.5 / 0.8 | 3510 | 22 / 70 |
| 50ZLJ1500M16X25 | 83 L | 50 | 1500 | 16 x 25 | 16.5 x 27 | 7.5 / 0.8 | 3600 | 18 / 54 |
| 50ZLJ2200M16X31.5 | 83 L | 50 | 2200 | 16 x 31.5 | 16.5 x 33.5 | 7.5 / 0.8 | 4100 | 18 / 54 |
| 50ZLJ470M12.5X16 | 83 L | 50 | 470 | 12.5 x 16 | 13 x 17.5 | 5 / 0.6 | 2200 | 40 / 120 |
| 50ZLJ820M12.5X30 | 83 L | 50 | 820 | 12.5 x 30 | 13 x 32 | 5 / 0.6 | 3370 | 23 / 74 |

## Orientation and clearance

PDF p. 82 identifies + on the longer lead (A, 1), − on the shorter
(B, 2). The short lead extends at least 15 and the difference is at least
4. Pitch F ±0.5. PET sleeve, D +0.5 maximum and length L +1.5 at L ≤16,
L +2 at L ≥20. PDF p. 6 confirms the negative band or arrows. Do not
count the sleeve as insulation. Keep the can isolated.

PDF pp. 7–8 require matching hole pitch and stress-free seating. Keep
at least 2 mm free above the pressure vent for these nominal diameters
(8 through 16). Add this to actual mounted height on the populated side.
Keep wiring and patterns clear of the vent and seal. Avoid extra holes
under and around the can and heaters on either face. If a vent faces
the PCB, provide an aligned gas escape opening after confirming its
location. The land assumes outward relief. Confirm vent orientation,
support for shock or vibration and routing before board release.
