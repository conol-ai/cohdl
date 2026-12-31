# TRACO Power TVN 3 single-output modules

**Keep case pins 9 and 12 off every circuit.** Give each an isolated
solder land. Never route to either, even to ground, a shield or each other.
Sites 10 and 11 are stand-offs. Leave their seats flat and undrilled.

## Source record

TRACO Power TVN 3 Series, 3 Watt, four pages per copy. The
[manufacturer endpoint](https://www.tracopower.com/sites/default/files/products/datasheets/tvn3_datasheet.pdf)
returned HTTP 403 according to the supplied retrieval record. The following
offline copies carry Traco Electronic AG's copyright and printed revisions.
Each retrieval record gives 2026-12-28 03:10:51 UTC. The byte counts and
SHA-256 values match the supplied files. See [distribution status](README.md#traco-power-tel-8wi-and-tvn-3).
No manufacturer CAD or model was used.

- Primary [ChipDip copy](https://static.chipdip.ru/lib2/a/888/DOC066888279.pdf),
  `tvn-cd.pdf`, rev 2025-08-07, 784,079 bytes,
  `ee96075f59be730082438518bac1b21b46cdfed3ec6cc072299b1932bf8b6e4f`.
  Orders and rated values p1, limits and emissions p2, remote control,
  thermal, isolation and assembly p3, outline and pinout p4.
- [Octopart copy](https://datasheet.octopart.com/TVN3-1210-Traco-Power-datasheet-179777502.pdf),
  `tvn-octo.pdf`, rev 2024-02-07, 887,354 bytes,
  `d5b3e2e32c5613805e58e1ae0431e3e9aa38dd05c8e99b8cd3877976c13a1466`.
  The family table on p1 includes the 09 group despite the URL. Compare
  remote on p3 and the case prohibition and 3.60 dimension on p4.
- [LCSC copy](https://datasheet.lcsc.com/datasheet/pdf/49677987b849c900c73d4015e50b2be2.pdf?productCode=C5971026),
  `tvn-lcsc.pdf`, rev 2023-09-21, 885,646 bytes,
  `9db77121761846390c56a4ba057dc5d13cc642a547f8a14cd2e142b83519a801`.
  Compare p1 orders and p3 remote. Page 4 has the same case numbers,
  lacks the later warning and gives the older 3.3 row offset.

A separate text check reports that the [2026-04-15 sheet](https://www.tracopower.com/products/tvn3.pdf)
pp1, 4 also lists these codes, identifies case pins 9 and 12 as forbidden
connections and distinguishes supports 10 and 11. That file was unavailable
for inspection. Verify the production revision and sample fit before release.

## Orders and electrical limits

All three p1 tables agree. The 9 V nominal group operates at 4.5–13.2 V.
The ceiling for D001 is 13.2 V. The 15 V input surge lasts at most 1 s.
UVLO spans 2–4 V, typically 3 V (2025 p2). Neither extends the range.

| ID | Order code | Output | Maximum current | Maximum capacitive load (p2) | Status |
| --- | --- | --- | --- | --- | --- |
| R05910 | TVN 3-0911 | 5 V | 600 mA | 2200 µF | DCDC_TRACO_TVN3_0911 |
| R05911 | TVN 3-0913 | 15 V | 200 mA | 820 µF | Hold |
| R05912 | TVN 3-0915 | 24 V | 125 mA | 470 µF | Hold |

Only `TRACO_TVN3_0911` binds a part on `FP_TRACO_TVN3`. For 0913
and 0915 both check and build reject the rated annotation on pin 6.
D001 compares every net to the same 13.2 V input rating. Revisit when
15 V and 24 V on the secondary can pass with excess VIN still rejected.
Check output limits, minimum VIN and isolation separately on every design.

Use the p4 Single column. 1 is −Vin (input GND), 2 +Vin, 3 Remote,
5 NC, 6 +Vout, 7 −Vout (isolated return), 8 NC. Position 4 is absent.
Give 5, 8, 9 and 12 separate `nc` entries. The passive optional roles
preserve the numbered holes and allow omission. CoHDL also accepts a
net on such a pin, so inspect the board and netlist for any connection.
Treat the metal case, both tabs and supports as one conductive object
when checking isolation.

Remote refers to pin 1 (p3). Leave 3 open for on. Off requires 2–4 mA
with an internal 1 kΩ resistor. The 2.5 mA maximum describes idle
input current when off. Verify drive direction and interface against the
[external circuit proposal](https://www.tracopower.com/info/current-remote.pdf)
before driving it. No GPIO threshold is assumed.

- Page 2 gives 10 mV peak-to-peak typical and 15 mV maximum at 20 MHz.
  No minimum load. Assess input fusing. The input has an internal
  capacitor. Conducted and radiated class A and B results require
  external filtering. Page 3 lists 220 µF, 100 V externally at the input
  for burst and surge. Check the [application data](https://www.tracopower.com/overview/tvn3).
- Page 3 gives −40 to +90 °C, natural convection (20 LFM), 3.33%/K
  derating above 75 °C, about half power at 90 °C, case 105 °C maximum.
  Lead-free wave limit 260 °C for 6 s. The general test basis on pp2–3
  is nominal input, resistive full load and 25 °C after warm-up.
- Functional insulation only. The 60 s DC tests are 1600 V input to
  output and 1000 V from either side to case. Page 2 explicitly reports
  no 62368-1 certification. Establish working voltage, creepage and
  clearance independently, including floating copper. No safety claim.

## Drawing and fit in mm

Use the 2025 p4 dimensions. Flip the bottom view about its horizontal
axis to get the component side, +Y down, origin at nominal body centre.
Pin 8 is 2.0 from the right, hence x = 21.8/2 − 2.0 = 8.90.
Move left by 3 × 2.54, 5.08 and 2 × 2.54 to reach 1 at −8.88.
The 3.60 witness runs to the lead centre. All seven leads have
y = 3.60 − 9.6/2 = −1.20. The 2023 dimension would give −1.50,
a 0.30 shift relative to the tabs. Do not combine those drawings or
scale the illustration to infer the row.

The right support axis is 5.6 from the right edge, x = 5.30.
Subtract 10.60 to get −5.30. The bottom view shows the case tabs
in the outer walls. Using the 0.30 thickness, their nominal centrelines
are 9.6/2 − 0.30/2 = 4.65 from centre. This assumes flush outer faces,
with no separate setback dimension. Confirm on hardware. The top-side
locations are 9 (−5.30, +4.65), 12 (+5.30, −4.65), with 10 at
(+5.30, +4.65) and 11 at (−5.30, −4.65) reserved for support only.
The case detail gives a 2.5 shoulder width, 0.6 relief and 3.5 tail
below the seat. Signal tails extend 4.1 below it. Maintain support under
both shoulders and both stand-offs. Check actual contact area, solder
fillets, coplanarity, board thickness and reverse-side protrusion.
Keep the underside free of unrelated copper, tracks, vias, legend and
components. The land cannot enforce that exclusion.

General tolerances are ±0.5 for x.x and ±0.25 for x.xx. Body limits are
21.3–22.3 × 9.1–10.1 and 10.7–11.7 seated height including relief.
Allow up to 4.6 below the seat.

### Underside and marking clearance

These library acceptance budgets apply in the footprint frame. Allow
pin 8 to move at most 0.30 per axis from nominal, with case skew up to
±0.5° about that pin. Require all nine sites to fit simultaneously at
the final pose as specified below. Translation and skew consume the
lead budget, with no extra free play after alignment.

From pin 8 the right and top offsets span 1.50–2.50 and 3.35–3.85.
The far edges reach 22.30 − 1.50 = 20.80 and 10.10 − 3.35 = 6.75.
Including translation gives x −12.20…11.70 and y −5.35…5.85 before
skew. For each axis add the opposite reach times 0.00873 plus its own
reach times 0.000039 (upper bounds for |sin| and 1 − cos). Round out by
0.06 in X and 0.19 in Y. Reserve **x −12.26…11.76, y −5.54…6.04**,
including the full area under the relief. This leaves at least 0.74
inside the 26 × 15 courtyard. Verify that the shoulders and supports
stay within the assumed walls on actual parts. Reject overhang, tilted
seating or an opening under either stand-off.

Omit the frame. With centred leads, length 22.2, right offsets 1.6
to pin 8 and 5.2 to the support, the right axis remains at 5.30 but
the left wall reaches −11.70, over the old 0.12 stroke at −11.60.
Mark square 1 from above at (−8.88, −7.00). Include 0.22 radius and
0.05 half stroke. Budget 0.10 total outward error per ink edge for
plotting, registration and spread. The dot reaches inward to −6.63,
leaving 1.09 to the envelope and 0.13 on the outside to the courtyard
boundary. Keep the reference at (0, −8.50) within ±3.00 horizontally
and ±0.85 vertically including strokes before that error. Its nearest
edge at −7.55 leaves 2.01 to the envelope.

The board uses pad-sized mask openings on both faces. Allow at most
0.10 outward per edge including expansion and registration. Case copper
reaches |y| = 5.875, openings 5.975. Gaps to reference and dot are at
least 1.575 and 0.655. The 0.49 row gap leaves 0.29 between openings.
Reserve separate space for the reference outside the courtyard. Verify
these limits, adjacent parts and legibility on the final plots and with
the fabricator.

## Library hole budget

Page 4 gives ±0.10 on pin dimensions. No drill or guaranteed relative
position envelope is specified. Require finished plated diameters within
±0.05. After one rigid alignment, budget 0.05 radial hole position error
and the following maximum radial lead offsets to the nominal grid.

| Sites | Maximum section | Maximum diagonal | Residual | Finished hole | Copper | Minimum radial fit margin |
| --- | --- | --- | --- | --- | --- | --- |
| 1–3, 5–8 | 0.60 × 0.35 | 0.69463 rounded up | 0.25 | 1.40 | 2.05 | 0.02768 |
| 9, 12 | 1.10 × 0.40 | 1.17047 rounded up | 0.20 | 1.80 | 2.45 | 0.03976 |

Margin = minimum hole radius − half diagonal − residual − 0.05.
All rings are 0.325 nominal, 0.25 to the finished edge at maximum hole
and 0.05 eccentricity before etch. Adjacent row copper gap is 0.49.
The direct 3 to 5 gap is 3.03. Include the floating tabs in path checks.
At minimum shoulder width 2.0 and maximum hole 1.85 only 0.075 per
side remains when centred. Gauge bearing on both sides of each hole,
especially with lateral error. Reject a seating fault even if the leads fit.

For example, a 0.75 accumulated row error leaves at least 0.375 at an
end after centring, outside the budget. Gauge all nine sites together
and confirm shoulder seating, hole compensation, mask, annulus, etch
and solder fill with the fabricator. No paste, extra holes or thermal vias.
The [model](drawn-outline.evidence.md) reserves the nominal case plan
up to the 11.7 mm height limit, including the stand-off relief. It omits
below-board tails. Check their clearances separately.
