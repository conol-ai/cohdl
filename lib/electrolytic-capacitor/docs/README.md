# Drawings and manufacturing assumptions

Local PDF names below refer to privately checked copies. The matching
`.pdf.source.json` files record direct manufacturer downloads (HTTP 200,
request and final URL identical). SHA-256 was recomputed over the PDF bytes.
Redistribution rights were not established. Rubycon also exceeds the 8 MiB
limit in LIBRARY.md section 2. For the smaller Vishay file this candidate
proposes evidence only pending permission. No assertion of a vendor ban.
No vendor CAD, third-party body or supplier data was used.

- [Rubycon](rubycon-zlj.evidence.md) covers 100ZLJ47M8X16, 100ZLJ680M16X40, 35ZLJ1200M12.5X25, 50ZLJ1000M16X25, 50ZLJ1500M16X25, 50ZLJ2200M16X31.5, 50ZLJ470M12.5X16, 50ZLJ820M12.5X30 in rub-al-catalog-2026.pdf, Rev.75 AL_2507JP-1, <https://www.rubycon.co.jp/wp-content/uploads/catalog/aluminum-catalog.pdf> SHA-256 `6851ad4aa3b9e720a277fe0c80744b2283cfd09c12ba5585faaf7a6843413449`
- [Vishay](vishay-136rvi.evidence.md) covers MAL213631101E3, MAL213666102E3, MAL213668102E3 in vsh-136.pdf, 28321 revision 16-Mar-2021, <https://www.vishay.com/docs/28321/136rvi.pdf> SHA-256 `6ea2f8e4bc6c9f3d61fedfc464fe360cf1c790fd3d9430b6abc971048af5f7f0`

## Derived PCB process

Both drawings dimension the wires. Neither specifies finished holes or copper.
Use the component-side view with the lead midpoint at (0,0), +Y down.
Turn the positive lead to the left. Number 1 is A at (-F/2,0), number 2
is B at (+F/2,0). Check the negative marking against the minus sign even
when both tails have equal length.

| Nominal wire | Finished PTH | Copper across | Minimum nominal radial ring |
|---|---|---|---|
| 0.6 | 1.4 | 2.3 | 0.45 |
| 0.8 | 1.6 | 2.5 | 0.45 |

All dimensions in mm. A centred pair at the ±0.5 pitch limit displaces each
wire by 0.25. We allow 0.40 radial play at nominal wire size, leaving 0.15
per side for size and registration errors combined. Require the actual
finished-hole and wire diameters and true positions to satisfy this stack,
including plating. Reject forced fits. Qualify solder fill, mask, annulus,
lead trim and process capability with the assembler. No paste. The smallest
copper gap is 3.5 − 2.3 = 1.2. Check voltage spacing for the application.

Legend radius is Dmax/2 + 0.20. Both signs sit 1.20 outside the case radius
with 0.50 half strokes. The square courtyard adds 2 per side to Dmax and
the reference sits 1.20 beyond it. Verify actual body centering and allow
for tilt. Equal dimensions across families retain independent lead-form,
sleeve and height records. Two orders share the ZLJ 16 x 25 land.

[Generated case envelopes](drawn-outline.evidence.md) follow the drawing
tables because no licensable measured model was supplied. The STEP uses
a circumscribed 32-gon, overshooting the circle radially by less than 0.045
at the largest corner. The light sector marks negative symbolically.
Neither the colour nor the sector width is a manufacturing dimension.
Check vent, seal and electrical clearances manually. The courtyard has no
vertical enforcement.
