# Bourns SinglFuse SF-0603F fast-acting chip fuses

## Primary source and scope

Bourns, Inc., [SF-0603F Series – Fast Acting Surface Mount Fuses](https://www.bourns.com/docs/product-datasheets/sf0603f.pdf),
REV. L 04/21 (p. 4, line 294), five pages, 270,000 bytes.
The retrieval record gives 2026-12-28 10:23:33 UTC, HTTP 200, application/pdf,
with the same Bourns URL at both ends. This is a manufacturer copy.
The Bourns wordmark, series title, PDF author and corporate name on
pp. 1 and 5 agree. Verified PDF SHA-256
`e3e35aa49dc424601df3946fecb6c3372227787b72e8e1978d874713162263f5`.

Line numbers count blank lines in the full Poppler `pdftotext -layout`
output (SHA-256 `40e36a5442bc761624dd0e0de7348c038abbb39e1cfab9e978f0d363fe884b4a`).
The rendered pages establish the table boundaries, dimension arrows and
disclaimer text. Some characters on p. 5 extract incorrectly.

This record contains derived facts only. No PDF or external CAD is bundled.
The disclaimer on p. 5 covers application, transfer and export restrictions.
It establishes neither a general redistribution grant nor a blanket ban
on copying this sheet. The size thresholds in LIBRARY.md §2 do not exclude
the PDF. Archiving or documenting a departure from the default in the
package manifest of sources remains a maintainer decision before release.
The generated 0.55 mm body awaits seated review in `connector-70`.

## Exact orders and DC ratings

Page 1 prints each complete order in the electrical table (lines 53–78).
Its first voltage and interruption cells end directly below F050. The
next cells start at F063 and cover the other three selected rows.
Page 3 (lines 183–220) confirms SF, 1608 (EIA 0603), F for fast acting,
the current field and packaging code -2 for 5,000 pieces per 7-inch reel.
The last column gives the typical body marking, which can vary in layout.

| CERN ID | Bourns order | p. 1 line | Rated current | Rated voltage | Interrupting rating | Mark |
|---|---|---:|---:|---:|---|---|
| R06742 | SF-0603F050-2 | 63 | 0.50 A | 50 VDC | 50 A at 50 VDC | F |
| R06743 | SF-0603F100-2 | 66 | 1.00 A | 32 VDC | 50 A at 32 VDC | L |
| R06744 | SF-0603F250-2 | 72 | 2.50 A | 32 VDC | 50 A at 32 VDC | T |
| R06745 | SF-0603F300-2 | 73 | 3.00 A | 32 VDC | 50 A at 32 VDC | 3 |

Each order has its own device and part. No substitution, stock or
lifecycle claim follows from the table. Page 1 (lines 5, 42–50) specifies
a fast-acting thin-film fuse. At 25 °C it carries 100% of rated current
for at least four hours and clears at 200% within 60 seconds. The latter
test currents are 1, 2, 5 and 6 A respectively. Page 4 (lines 254–262)
confirms both tests and separately checks for mechanical damage when
rated voltage is reapplied for 30 seconds after interruption.

Only rated current enters `current_rating`. The DC voltage feeds
`voltage_rating` for D001 on annotated nets. No AC rating is established.
D001 cannot distinguish AC from DC, calculate fault current or verify
interruption, clearing time, pulse energy or thermal derating. Check the
prospective fault current against the specified voltage/current pair
and assess application conditions separately. See p. 1 line 81 for
−20 to +105 °C operation, p. 2 lines 107–157 for average curves and
p. 3 lines 183–203 for thermal derating. Average curves are insufficient
to guarantee a clearing time at other currents.

## Terminations and board geometry

Page 2, Product Dimensions and Recommended Pad Layout (lines 159–174),
uses millimetres above parenthesized inches. The body is 1.60 ± 0.10
long by 0.80 ± 0.10 wide by 0.45 ± 0.10 high. The maximum envelope is
1.70 × 0.90 × 0.55 mm. Each end wraps 0.30 ± 0.20 mm onto the top
and 0.35 ± 0.20 mm onto the underside in the side view. The latter
extends nominally from |x| = 0.45 to 0.80 mm on a centred body.
These dimensions describe the terminations. The adjacent land drawing
supplies the copper dimensions independently.

Use the centre as origin, looking down on the mounting side with +x
right and +y down. The two unnumbered ends are interchangeable.
Following the fuse library convention, required passive A maps to pad 1
on the left and required passive B to pad 2 on the right. Both implement
the two-terminal connection pattern. Each device implements TwoTerminal
and Fuse (designator F). There is no polarity or pin-1 mark.

For `fuse::FP_BOURNS_SF0603F` the outside span is 2.10 ± 0.10,
inside gap 0.80 ± 0.10 and transverse length 0.90 ± 0.10 mm.
Use nominal dimensions for two equal rectangular SMD lands.

- Width along x = (2.10 − 0.80) / 2 = 0.65 mm. Pitch = 0.80 + 0.65 = 1.45 mm.
- Centres are (−0.725, 0) and (+0.725, 0) mm. Copper covers |x| from
  0.40 through 1.05 and |y| through 0.45 mm, with zero local rotation.
  Nominal underside overlap along x is 0.35 mm per end. The outer
  extension is 0.25 mm and the inner extension is 0.05 mm.
- The centred 2.70 × 1.60 mm courtyard leaves 0.30 and 0.35 mm per
  side beyond nominal copper. Even the drawing's maximum centred
  2.20 × 1.00 span leaves 0.25 and 0.30 mm. It also contains the
  maximum body.
- Two symmetric 0.12 mm silk strokes from x = −0.55 to +0.55 at
  y = ±0.72 clear nominal copper by 0.72 − 0.06 − 0.45 = 0.21 mm.
  The reference sits above them at (0, −1.80) mm. The courtyard,
  strokes and reference are library choices. Confirm mask, paste,
  alignment and process margins for assembly. No aperture overrides
  or extra conductive features are specified.

The CERN Fuse symbol (lines 96–132) corroborates the two passive
terminals. FUSC_BOURNS_SF-0603F (lines 373–384) agrees on numbers,
centres and nominal copper. Its source artwork was not imported.
The CERN height corresponds to the maximum. The Bourns drawing governs
this land independently of other manufacturers' 0603 packages.
