# Timer source manifest

- [ti-tpl5010.evidence.md](ti-tpl5010.evidence.md) | TPL5010DDCT | ti-tpl5010.pdf | TI SNAS651A, January 2015 revised September 2018, 27 pages | <https://www.ti.com/lit/ds/symlink/tpl5010.pdf> | SHA-256 `a62ae27e1c3dd0cef4549fe4e7d10c637359804a09c74791e4814f6aa26a0f39`
- [ti-tpl5110.evidence.md](ti-tpl5110.evidence.md) | TPL5110DDCR | ti-tpl5110.pdf | TI SNAS650A, January 2015 revised September 2018, 27 pages | <https://www.ti.com/lit/ds/symlink/tpl5110.pdf> | SHA-256 `1f1b280beedd244762edca079316e22ebd62f7f02cdbf0ce91ecee2820246f18`

The URLs locate TI family manuals. The hashes identify the supplied
private copies inspected offline on 2026-12-27. Their download chain
and equality to live files are unverified. See each record for the
order link embedded on p. 20. No PDF, imported CAD or supplier association
ships here. Recheck rights and lifecycle before release.

## Shared mechanical audit

Both copies include DDC0006A 4214841/E (August 2024), pp. 24-26.
Each top view puts pin 1 at upper left and pin 3 at lower left.
With origin at centre and y down, pins 1..3 lie at x = -1.35 mm
and y = -0.95, 0, +0.95 mm. Pins 4..6 run back up at x = +1.35 mm.
The p. 25 example gives six 1.10 by 0.60 mm lands with typical
0.05 mm corner radius and 0.35 mm gap along each row. No exposed
pad or hole. The p. 26 stencil example uses the same apertures
in 0.125 mm foil.

Use `supervisor::TI_DDC0006A_R005` unchanged. Its centre, dot and
4.30 by 3.60 mm courtyard are library choices. The courtyard adds
0.25 mm per side to the copper span and 0.275 mm per end to the
maximum body length. Mask relief inherits the board process. Confirm
positive NSMD clearance up to 0.07 mm per side with the fabricator
(p. 25) and qualify paste release. No custom mask or stencil rule
is imposed here.

The existing generated STEP has a 1.60 by 2.90 mm moulding
(drawing 1.45..1.75 by 2.75..3.05), tip span 2.80 (2.55..3.05),
overall A = 1.10 (0.70..1.10) and standoff A1 = 0.05 (0..0.10
typical), all in mm. Solid thickness is 1.05 by subtraction.
Page 24 gives no independent A2 tolerance. Straight contact boxes
are 0.60 long, 0.40 wide and 0.16 thick on 0.95 pitch against
0.30..0.60 typical at the gauge plane, 0.30..0.50 width and
0.12..0.20 typical thickness. The boxes simplify the bends.
Allow the maximum plan dimensions for clearance. Do not infer a
guaranteed wetting length or underbody gap from this model.
