# `dip` — through-hole DIP land patterns

One land so far, `DIP4P254X762X460N`: the four-lead 300 mil DIP the Sharp
`PC817XxNSZ1B` photocoupler uses. It is the library's first generic
through-hole land in its own package. Connector packages already carried
plated through-hole pads (for example `lib/connectors`' Würth PHD header
land); what is new here is a reusable DIP land pattern, not the first PTH
pad in the tree.

## Where the geometry comes from

The part's own package drawing is the authority for the package, not the land:
Sharp's sheet gives 2.54mm pin pitch, a 7.62 +/-0.30mm lead span, a 6.5 x
4.60mm body and 0.25 x 0.5mm leads 3.2 +/-0.4mm long (page 2, "Outline", 1.
Through-Hole). The sheet is vendored as `lib/opto/docs/sharp-pc817x.pdf`
(SHA-256 `04c5dfe12e1140687ec47236af43378758d2b84e2195cdf498cba06646b672f2`,
from https://global.sharp/products/device/lineup/data/pdf/datasheet/PC817XxNSZ1B_e.pdf),
in the package whose part it describes, rather than copied here.

Sharp does not publish a through-hole land. The only recommended footprint in
the sheet is for the SMT gullwing lead form - 2.2mm long pads at 2.54mm pitch,
8.2mm across the outer pad edges (page 9) - and that is a different ordering
code (`…IP1B` rather than `…NSZ1B`). Two things follow:

- the gullwing land is not used here, because it is not this part;
- the through-hole land is a library choice, recorded as such rather than
  dressed up as a Sharp dimension.

The choice follows KiCad's generic `DIP-4_W7.62mm` footprint (KiCad 10.0.4,
format 20260206, source SHA-256
`3884cdce734b1b9dc37167becc5e797e7cd5967b16a43b7341902b21c2415be3`), the same
provenance route the `soic` package documents for its SOIC-8 land. Kept: 1.6mm
round pads on 0.8mm drills, 2.54mm pitch, 7.62mm row spacing, and the 9.73 x
5.59mm courtyard. Changed: no silkscreen body outline, because the body is 6.5
x 4.6mm and would leave no gap between the pads; there is a pin-1 dot instead.

`DIP4P254X762X460N` = DIP, 4 pins, 2.54mm pitch, 7.62mm row span, 4.60mm body
dimension along a row, the last number taken from the Sharp drawing so the name
matches the document that justifies it. Sharp page 2's top view puts 6.5
+/-0.5 mm across the rows (the lead-span direction) and 4.60 +/-0.35 mm along a
row (pin 1 to pin 2); overall height is 4.15 +/-0.40 mm. The public land name
still encodes 460, not 415 — that is a release decision, not a docs rewrite.

## Why the drill is 0.8mm

The leads are 0.25 by 0.5 mm nominal; the nominal diagonal is
√(0.25² + 0.50²) ≈ 0.559 mm. Sharp page 2 allows +0.10 mm on thickness and
±0.10 mm on width, so the worst-case diagonal is √(0.35² + 0.60²) ≈ 0.695 mm.
A finished 0.800 mm hole then leaves about 0.105 mm diametral clearance.
IPC-2222's hole-to-lead allowance (levels A/B/C: max lead + 0.25 / 0.20 /
0.15 mm) implies finished-hole minima of about 0.945 / 0.895 / 0.845 mm for
that worst-case lead — so this 0.8 mm drill meets none of those levels. The
value is what KiCad's generic DIP footprints use for this lead form; a tighter
fit than IPC-2222 would need assembly evidence (measured lead stock, plating
allowance, and insertion yield) that this land does not yet have. The drill
geometry itself is unchanged here.

## Adding the next DIP

A new pin count is a new footprint in this package, not a new device in the
package that uses it: the same rule as `sot`, `soic` and `qfn`. Take the row
spacing and the body from the part's package drawing, the pads and drills from
the corresponding KiCad generic footprint, and record both sources in the file
before the footprint.
