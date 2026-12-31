# TRACO Power TEL 8WI single-output modules

**Keep pins 7 and 8 open.** The isolated return is pin 10. Keep
routing clear beneath the metal case and check the insulation paths
on both sides of the board.

## Source record

The [manufacturer endpoint](https://www.tracopower.com/sites/default/files/products/datasheets/tel8wi_datasheet.pdf)
returned HTTP 403 according to the supplied retrieval record. The
[LCSC copy](https://datasheet.lcsc.com/datasheet/pdf/f71e13fb4130ca1c18024abc36563cf5.pdf)
is TRACO Power TEL 8WI Series, 8 Watt, © 2024 Traco Electronic AG,
printed rev 2024-02-07, four pages. The retrieval record for
`tel-lcsc-data.pdf` gives 2026-12-28 03:10:17 UTC. Verified offline,
1,039,273 bytes, SHA-256
`3f932d901707748b640dce9af72c35ef6a94311ac4560012265935b0c8825f77`.
See [distribution status](README.md#traco-power-tel-8wi-and-tvn-3).
No manufacturer CAD or model was used.

A separate text check of the 2026-10-08 revision pp1, 4 reports the
same orders, NCs, output polarity and 23.8 × 13.7 body. That file
was unavailable for inspection. Verify current layout instructions
and actual hardware before release.

## Single-output orders

The p1 model table gives 9–36 V input, nominal 24 V, on all three.
Use the suffix after the hyphen in `TRACO_TEL8_<suffix>` and
`DCDC_TRACO_TEL8_<suffix>`. Each uses `FP_TRACO_TEL8WI`.

| ID | Order code | Output | Maximum current | Maximum capacitive load (p2) |
| --- | --- | --- | --- | --- |
| R05741 | TEL 8-2410WI | 3.3 V | 2000 mA | 680 µF |
| R05742 | TEL 8-2413WI | 15 V | 535 mA | 330 µF |
| R05743 | TEL 8-2415WI | 24 V | 335 mA | 150 µF |

Observe the individual current limits and series power limit together.
At 3.3 V, 2 A yields 6.6 W. The printed figures for 15 V and 24 V
multiply to 8.025 W and 8.04 W. Do not infer extra power beyond 8 W
or the derated limit from those figures. D001 applies the 36 V continuous
input maximum to all annotated pins. Independently check minimum input,
polarities, output levels and load. The 50 V input surge limit applies for
at most 1 s. UVLO is typically 8 V (p2). Neither extends the operating range.

Page 4 Single gives 1 −Vin (input GND), 7 NC, 8 NC, 9 +Vout,
10 −Vout and 16 +Vin. No remote pin. Pin 8 serves as Common only
in the Dual column. Give each NC a separate `nc` entry. An optional
passive role permits accidental wiring, so inspect both pads for nets.
Keep 1 and 10 separate. No case connection is specified.

## Application limits

- Page 2 requires no minimum load. Assess external input fusing.
  The internal Pi filter supports conducted class A. Conducted class B
  and radiated class A require external filtering. Page 3 lists an
  external KY 220 µF input component for burst and surge. Check filter
  selection, voltage rating and derating against the
  [application data](https://www.tracopower.com/overview/tel8wi).
- Pages 1 and 3 give −40 to +80 °C, natural convection (20 LFM),
  5%/K derating above 70 °C and 50% load at 80 °C. Case maximum
  105 °C. Lead-free wave limit 260 °C for 10 s. The general test
  basis on pp2–3 is nominal input, resistive full load and 25 °C
  after warm-up.
- Page 3 specifies functional insulation with input-to-output DC
  tests at 1500 V for 60 s and 1800 V for 1 s. Establish working
  voltage, creepage, clearance and regulatory suitability independently.
  No safety or EMC approval is implied.

## Page 4 drawing and fit in mm

Use the dimensioned bottom view, turned about its horizontal axis
to the component side with Y down. Origin at nominal body centre.
The first column (1, 16) sits at x = 3.0 − 23.8/2 = −8.90.
Add 15.24 for 7 and 10 at +6.34, then 2.54 for 8 and 9 at +8.88.
The end columns have midpoint −0.01. Retain that offset. The row
16, 10, 9 lies at y = 1.77 − 13.7/2 = −5.08, and 1, 7, 8 at
−5.08 + 10.16 = +5.08. Only those six positions are populated.

General tolerances are ±0.5 for x.x and ±0.25 for x.xx. Body limits
are 23.3–24.3 × 13.2–14.2, height 7.5–8.5, tails 3.3–4.3.

### Underside and marking clearance

Reserve the entire case projection below. Keep tracks, unrelated copper,
vias, legend and components clear. Check seating, board thickness and tail
protrusion separately. The footprint cannot enforce this exclusion.
No paste, thermal vias, extra holes or case lands. The [model](drawn-outline.evidence.md)
covers the nominal case plan and the 8.5 mm maximum above the board.
Allow up to 4.3 mm below the seating plane for untrimmed pins.

These are library acceptance budgets in the footprint frame. Allow pin 16
to move at most 0.30 per axis from its nominal board position, with case
skew up to ±0.5° about that pin. Require the simultaneous fit test below
at the final pose. Translation and skew consume the lead budget, with
no extra free play after alignment.

From pin 16 the left and top offsets span 2.50–3.50 and 1.52–2.02.
The far edges reach 24.30 − 2.50 = 21.80 and 14.20 − 1.52 = 12.68.
Including translation gives x −12.70…13.20 and y −7.40…7.90 before
skew. For each axis add the opposite reach times 0.00873 plus its own
reach times 0.000039 (upper bounds for |sin| and 1 − cos). Round out by
0.12 in X and 0.20 in Y. Reserve **x −12.82…13.32, y −7.60…8.10**.
This leaves at least 0.43 inside the 27.5 × 17.5 courtyard.

Omit the frame. Even with centred leads, 24.25 × 14.15 and offsets
2.65 and 1.55 put the right and lower edges at 12.70 and 7.52, over
the former 0.12 strokes at 12.50 and 7.45. The old dot also reached
y = 7.83. Mark square 1 from the left at (−13.36, 5.08). Include
0.18 radius and 0.05 half stroke. Budget 0.10 total outward error per
ink edge for plotting, registration and spread. The dot reaches inward
to −13.03, leaving 0.21 to the envelope and 0.06 on the outside to
the courtyard boundary. Keep the reference at (0, −9.75) within
±3.00 horizontally and ±0.85 vertically including strokes before that
error. Its nearest edge at −8.80 leaves 1.20 to the envelope.

The board uses pad-sized mask openings on both faces. Allow at most
0.10 outward per edge including expansion and registration. The mask
reaches |y| = 6.155 and x = −9.975 on the left. Gaps to reference and
dot are at least 2.645 and 3.055. The 0.59 copper gap leaves 0.39
between openings. Reserve separate space for the reference outside
the courtyard. Verify these limits, adjacent parts and legibility on
the final plots and with the fabricator.

## Library hole budget

The pins are round, diameter 0.50 ±0.05, so the maximum transverse
span is 0.55. We specify 1.30 ±0.05 finished plated holes with 1.95
copper, square on 1 and round elsewhere. Page 4 supplies no drill.
Assume at most 0.25 radial lead error after a common alignment and
0.05 radial hole error relative to the grid. Worst radial margin is
1.25/2 − 0.55/2 − 0.25 − 0.05 = 0.05. The 0.325 nominal annulus
leaves 0.25 to the finished edge at 1.35 maximum hole with 0.05
eccentricity before etch. Minimum adjacent copper gap is 0.59.
Include both floating lands in clearance checks.

Gauge both rows together. If both X spans grow by 0.25 and row
spacing grows by 0.25, centring leaves a corner offset of
√(0.25² + 0.125²) ≈ 0.280, outside the specified 0.25 budget.
Reject out-of-budget parts. Confirm registration, tool compensation,
mask, etch, annular ring and solder fill with the fabricator.
