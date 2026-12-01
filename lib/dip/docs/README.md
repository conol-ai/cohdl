# `dip` — through-hole DIP land patterns

One land so far, `DIP4P254X762X460N`: the four-lead 300 mil DIP the Sharp
`PC817XxNSZ1B` photocoupler uses. It is the first through-hole land in the
library; every other package here is surface mount.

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
height, the last number taken from the Sharp drawing so the name matches the
document that justifies it.

## Why the drill is 0.8mm

The leads are 0.25 by 0.5mm, so the lead diagonal is 0.56mm. IPC-2221's
allowance for a lead like that lands at about 0.8mm, which is also what KiCad's
generic DIP footprints use for every lead it carries. Nothing here is measured
against a board yet: this is the first through-hole land in the library and it
has no assembly reading behind it.

## Adding the next DIP

A new pin count is a new footprint in this package, not a new device in the
package that uses it: the same rule as `sot`, `soic` and `qfn`. Take the row
spacing and the body from the part's package drawing, the pads and drills from
the corresponding KiCad generic footprint, and record both sources in the file
before the footprint.
