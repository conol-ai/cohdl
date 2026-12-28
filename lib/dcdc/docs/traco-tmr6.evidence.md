# TRACO Power TMR 6 SIP modules

## Source boundary

The [manufacturer sheet](https://www.tracopower.com/sites/default/files/products/datasheets/tmr6_datasheet.pdf)
is the current reference location. These are historical copies checked
offline. Keep them private because redistribution rights are unestablished.
No external CAD used. Verify current production documentation before release.

- Primary [Octopart copy](https://datasheet.octopart.com/TMR6-2411-Traco-Power-datasheet-181400475.pdf),
  `tmr6b.pdf`, TRACO Power TMR 6 Series, 6 Watt, rev 2023-11-16,
  acquired 2026-12-26 UTC, 4 pages, 1,131,054 bytes, SHA-256
  `86980c7f01de4151778a5650cf1e9ab4514b2e4cf8a9c66a69a0cc1363e887d9`.
  Order codes p1, input limits p1–2, control and insulation p3,
  outline and pinout p4. A separate comparison reports matching 9.1,
  11.2 and 3.5 dimensions on 2026-10-08 p4. That file was unavailable.
- [ChipDip series copy](https://static.chipdip.ru/lib/063/DOC027063802.pdf),
  `tmr6a.pdf`, rev 2022-06-03, 4 sheet pages plus a distributor page,
  995,985 bytes, acquisition date unknown, SHA-256
  `efc62fb269bfd551e12838aabaa523c761f9a284a9fd07fd6259c5649cab77ec`.
  Cross-check p1 order codes, p3 control and p4 pinout and lead axes.
- [ChipDip catalog](https://static.chipdip.ru/lib/068/DOC014068310.pdf),
  `tp-tmr6-old.pdf`, 15,137,487 bytes (also over 8 MiB), SHA-256
  `30f5b4acd04a34cdf606a6dc3c9b2afa699925d2575281ac90c1778b46de8f6f`.
  Acquired 2026-12-24 UTC. Industrial Power Solutions Product Portfolio
  2021, cover p1, PDF created 2020-12-02, issue date unknown. Cross-check
  p47 of 162, upper TMR 6 only. Exclude the WI series below.

## Order and rating check

For the seven codes below, the suffix selects device TRACO_TMR6_suffix and part
DCDC_TRACO_TMR6_suffix on FP_TRACO_TMR6. Both series tables on p1 agree
with p47. Dual voltages and current limits are per rail relative to Common.
Use operating input maxima. The 15, 36 and 50 V surge limits for the
5, 12 and 24 V groups apply for at most one second (2023 p2).

| MPN | Operating input V | Output V | Maximum mA | Pin table |
| --- | --- | --- | --- | --- |
| TMR 6-0511 | 4.5–9 | 5 | 1200 | single |
| TMR 6-1222 | 9–18 | ±12 | 250 | dual |
| TMR 6-2411 | 18–36 | 5 | 1200 | single |
| TMR 6-2413 | 18–36 | 15 | 400 | single |
| TMR 6-2415 | 18–36 | 24 | 250 | single |
| TMR 6-2419 | 18–36 | 9 | 666 | single |
| TMR 6-2422 | 18–36 | ±12 | 250 | dual |

## Connections and limits

Both p4 pin tables give 1 −Vin (input GND), 2 +Vin, 3 Remote, no 4,
5 NC and 6 +Vout. Single outputs return on 7 (−Vout), with 8 NC.
Dual outputs have Common on 7 and a driven −Vout on 8. Give each NC
its own `nc`. An optional passive pin still accepts an accidental net.
Keep the secondary separate from −Vin. The 1600 VDC input-to-output
test for 60 s is for functional insulation (2023 p3). Establish working
voltage, clearance and creepage independently on the assembled board.

Remote is current controlled. Pin 3 refers to pin 1 (2023 p3).
Open enables output. 2–4 mA disables it, with an internal 1 kΩ resistor
(both p3). The 2.5 mA maximum is the idle supply current when off.
Check the drive circuit separately before use. No GPIO level or current
direction is assumed. Check model-specific thermal derating and observe
the 260 °C / 6 s maximum for lead-free wave soldering (2023 p3).

**Excluded from this package: 0512, 0513 and 0523.** D001 compares
every annotated connection to the instance's input limit. With a 9 V input
rating, `[12V]` on 0512 pin 6 and `[15V]` on 0513 or 0523 pin 6 raise
D001 at nominal output. This also affects 0523 pin 8 at 15 V magnitude.
Reconsider these three only when all four annotations can pass while
retaining the 9 V input protection.

Check output ratings and polarity separately for all models.
CoHDL voltage annotations are unsigned. Dual `output_voltage_per_rail`
records the magnitude.

## Drawing and placement (mm)

| Drawing | Depth | Seated height | Tail below seat | Bottom lower edge to lead |
| --- | --- | --- | --- | --- |
| 2021 p47 | 9.2 | 11.1 | 4.0 | 3.2 to near edge |
| 2022 p4 | 9.1 | 11.2 | 4.1 | 3.2 to near edge |
| 2023 p4 | 9.1 | 11.2 | 4.1 | 3.5 to centre |

Use the last row. The front mark and bottom numbering agree on pin 1
at left. Turn the bottom view about the horizontal axis. Its lower edge
becomes the upper edge on the PCB, Y down. Pin 8's centre witness fixes
y = 3.5 − 9.1/2 = −1.05 throughout. Pin 1 starts at x = 2.0 − 21.8/2
= −8.90. Pitch 2.54, gap 3 to 5 spans 5.08, total span 17.78.
The previous candidate used the catalog edge as centre (−1.40).
Recheck placement and regenerate drill data for any earlier layout.

General tolerances are ±0.5 for x.x and ±0.25 for x.xx.
The case spans 21.3–22.3 × 8.6–9.6 × 10.7–11.7. The 0.5 relief
is included. Allow up to 4.6 below the seat for tails before trimming.
The model uses nominal plan and maximum height. Reserve the underside
including the end supports, whose widths are unspecified.

For an axis-aligned assembly with pin 1 within ±0.30 of its nominal grid
in each axis, combine its 2.0 ±0.5 and 3.5 ±0.5 edge offsets with maximum
case size. The union fits x = −11.70…+12.20 and y = −5.35…+5.85.
The 25 × 12.5 courtyard allows at least 0.30 more per side. Check tilt,
skew and free play separately. The 23.2 × 10 silk is a placement guide.
Avoid routing under the module. No automatic keepout, exposed pad, paste
or thermal vias.

## Finished hole budget (mm)

The 2022 bottom view dimensions 0.50 along the row and 0.25 across it.
The 2023 bottom rectangles agree and p4 specifies ±0.10 on the section.
The maximum 0.60 × 0.35 has diagonal 0.69462. For rigid leads offset
0.25 along the row only, the far corner needs diameter
2√((0.30 + 0.25)² + 0.175²) = 1.15434. A 1.10 hole admits only
√(0.55² − 0.175²) − 0.30 = 0.22142 along the row.

Our process assumption after aligning the row is at most 0.25 radial
lead residual per site and 0.05 radial hole position error to the grid.
Specify 1.40 ±0.05 **finished** after plating. At 1.35 minimum, the
along-row case leaves 0.675 − 0.05 − 1.15434/2 = 0.04783 radial.
Even with arbitrary residual direction, the conservative margin is
0.675 − 0.05 − 0.25 − 0.69463/2 > 0.0276. The lead-only offset limit
along the row with this hole budget is √(0.625² − 0.175²) − 0.30 = 0.30.

Check all seven sites simultaneously. For example, if the 1–3 and 3–5
spans each grow 0.25, centring the 0.50 excess leaves 0.25 at the ends.
If the 5–8 span also grows 0.25, even the best translation leaves 0.375,
outside this budget. These scenarios illustrate accumulation. The sheet
does not specify correlated errors or a whole-row position tolerance.
Gauge the row, qualify samples and reject out-of-budget assemblies.

Use 2.05 copper, square at 1 and round elsewhere. Nominal ring 0.325,
adjacent gap 0.49, 3 to floating 5 gap 3.03, 3 to 6 direct gap 5.57.
Include floating copper in path checks. At 1.45 maximum finished hole
and 0.05 hole-to-copper eccentricity, the geometric ring to the finished
edge is 0.25 before etch allowance. Confirm tool compensation, actual
annulus, registration and solder fill with the fabricator. Neither sheet
specifies a drill or guarantees this process.
