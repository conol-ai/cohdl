# TDK B32524, B32526 and B32529 • untaped MKT

## Scope of the reading

TDK Electronics AG, *Film Capacitors, Metallized Polyester Film Capacitors
(MKT), B32520 ... B32529*, September 2019, 44 pages. PDF page numbers
match print. Private Tayda Electronics copy, SHA-256
`ec6654667aea1ac60e6ac047e08d2acb796741998899c5eac1e09ad6245e0660`.
See the [source register](README.md#tdk-b325) for the actual retrieval
URL and limitations. Page 1 requires prior express consent for dissemination.
Keep the PDF out of the package. Authentication and current ordering status
remain open for manufacturer review.

## Order selection

Read the base directly from the specified row, including the zero after
C or R where printed. Replace + by J (±5%), K (±10%) or M (±20%) and
the three stars by 000. The 220 µF row has a fixed A in place of +.
Its lower and upper error magnitudes are 15% and 5% (187–231 µF).
Only the worst absolute error goes into the standard scalar tolerance.
Use the separate minus and plus fields for that order.

B32529C is stacked PET. B32524Q/R and B32526R are wound PET (p. 2).
The overview on p. 5 puts 82 µF at 63 V in the wound column, and
p. 17 explicitly lists B32526T0826+*** under wound, despite T being
absent from the general code list on p. 2. Use its own wide, low case.
Neither winding direction nor an outer foil terminal is assigned here.
No polarity, lead orientation constraint or automotive qualification
is inferred (compare pp. 2 and 19 on AEC-Q200D).

| Order | Page | C | Error % | Table values, DC V / RMS V | Land |
|---|---:|---:|---:|---:|---|
| B32524Q1476K000 | 15 | 47uF | ±10 | 100 / 63 | `TDK_B32524_L315_W210_H310` |
| B32524R0476K000 | 15 | 47uF | ±10 | 63 / 40 | `TDK_B32524_L315_W180_H275` |
| B32526R0107M000 | 17 | 100uF | ±20 | 63 / 40 | `TDK_B32526_L415_W180_H325` |
| B32526R0157M000 | 17 | 150uF | ±20 | 63 / 40 | `TDK_B32526_L420_W200_H395` |
| B32526R0227A000 | 17 | 220uF | -15/+5 | 63 / 40 (exclude 40 V at 50/60 Hz, [see p. 33](#operating-limits)) | `TDK_B32526_L420_W280_H425` |
| B32526T0826K000 | 17 | 82uF | ±10 | 63 / 40 | `TDK_B32526_L415_W240_H190` |
| B32529C0102K000 | 6 | 1nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0103K000 | 6 | 10nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0104K000 | 6 | 100nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0105K000 | 6 | 1uF | ±10 | 63 / 40 | `TDK_B32529_L73_W45_H95` |
| B32529C0152K000 | 6 | 1.5nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0153K000 | 6 | 15nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0154K000 | 6 | 150nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0155K000 | 6 | 1.5uF | ±10 | 63 / 40 | `TDK_B32529_L75_W60_H105` |
| B32529C0222K000 | 6 | 2.2nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0223K000 | 6 | 22nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0224K000 | 6 | 220nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0332K000 | 6 | 3.3nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0333K000 | 6 | 33nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0334K000 | 6 | 330nF | ±10 | 63 / 40 | `TDK_B32529_L73_W30_H65` |
| B32529C0472K000 | 6 | 4.7nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0473K000 | 6 | 47nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0474K000 | 6 | 470nF | ±10 | 63 / 40 | `TDK_B32529_L73_W35_H80` |
| B32529C0682K000 | 6 | 6.8nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0683K000 | 6 | 68nF | ±10 | 63 / 40 | `TDK_B32529_L73_W25_H65` |
| B32529C0684K000 | 6 | 680nF | ±10 | 63 / 40 | `TDK_B32529_L73_W45_H95` |
| B32529C1104K000 | 7 | 100nF | ±10 | 100 / 63 | `TDK_B32529_L73_W25_H65` |
| B32529C6102J000 | 8 | 1nF | ±5 | 400 / 200 | `TDK_B32529_L73_W25_H65` |
| B32529C6102K000 | 8 | 1nF | ±10 | 400 / 200 | `TDK_B32529_L73_W25_H65` |
| B32529C6222J000 | 8 | 2.2nF | ±5 | 400 / 200 | `TDK_B32529_L73_W25_H65` |
| B32529C6472J000 | 8 | 4.7nF | ±5 | 400 / 200 | `TDK_B32529_L73_W25_H65` |

## Operating limits

**Apply both temperature and frequency limits.** Page 19 gives 20 °C as
the default data condition. For continuous DC and AC up to 60 Hz, the
temperature ceiling equals the table voltage from −55 to +85 °C.
For 85 < Top ≤ 125 °C multiply each table voltage by (165 − Top)/80
(half at 125 °C). Include self-heating. D001 only sees the unadjusted
DC rating and cannot validate AC operation or derating.

**B32526R0227A000 (220 µF, 63 V DC).** The 40 V RMS entry on p. 17
is recorded as `ac_rms_table_rating`. On p. 33, KMK1225-4, the 220 µF
curve falls below 40 V before 50 Hz. Do not apply 40 V RMS at 50 or
60 Hz, even when the temperature factor is unity. Confirm permissible
values with TDK. No numerical replacement is inferred from the plot.

For sinusoidal voltages see pp. 22–23 (B32529), 31 (B32524) and 33
(B32526) at ambient TA ≤55 °C. Above 55 °C consult the manufacturer's
General technical information §3.2.3. The 100 and 150 µF traces in
KMK1225-4 remain level through 60 Hz. There is no 82 µF trace there.
The relevant plots on pp. 22–23 and 31 start at 100 Hz. Do not infer
limits outside the plotted ranges or substitute a nearby capacitance.
Do not extrapolate to combined waveforms or assume mains safety approval.

For short operation the sheet lists 1.25 times the adjusted DC limit
or 1.0 times the adjusted AC limit, at most 2000 h through 100 °C,
1000 h above that through 125 °C. The 1.4 × rated DC test lasts 2 s.
Keep both short duty and test conditions separate from continuous duty.

Check both pulse ceilings on p. 20.

| Pitch mm | DC V | dV/dt V/µs | k0 V²/µs |
|---:|---:|---:|---:|
| 5 | 63 | 250 | 30000 |
| 5 | 100 | 300 | 60000 |
| 5 | 400 | 600 | 500000 |
| 27.5 | 63 | 1 | 130 |
| 27.5 | 100 | 3 | 600 |
| 37.5 | 63 | 0.8 | 100 |

## Drawing and process

Page 2, KMK0835-P-E. Two parallel tinned round wires, pitch e ±0.4 mm,
diameter d1 ±0.05 mm. The sloping pitch witness lines run to the
wire axes. For 000 the free leads extend 6 mm with a −1 mm allowance
below the seating feet. Use straight leads only. Bent or crimped leads
need a separate drawing, installed height and pitch check. From above,
+Y down, assign A/1 at (−e/2, 0) and B/2 at (e/2, 0) by convention.
The dot identifies A on the board. The front view sets length along X.
The end view sets width along Y and height from the feet to the top.
Convert the order tables' maximum W × H × L to L × W × H.
The last three land fields are these maxima in tenths of a millimetre.

The following are library process targets in mm. No maker PCB pattern
or CAD was available. Use circular plated holes on all copper layers,
mask openings on both faces, no paste. Drill values specify finished
holes. The fabricator must compensate for plating.

| e | d1 | Finished hole | Copper diameter |
|---:|---:|---:|---:|
| 5 | 0.5 | 1.15 | 2.00 |
| 27.5 | 0.8 | 1.45 | 2.30 |
| 37.5 | 1.0 | 1.65 | 2.50 |

Require finished hole diameter and hole pitch each within ±0.05 mm.
With the pair centred, the two holes share up to 0.45 mm pitch mismatch.
At minimum hole and maximum wire each pair has 0.10 mm diametral
margin (0.65 − 0.05 − 0.05 − 0.45). Nominal annular ring is 0.425 mm.
Verify actual straightness, insertion without stress, registration,
fill and retention on the assembly line. Use a courtyard 1 mm beyond
the maximum case on each side, silk 0.4 mm beyond with a gap at A,
reference above the courtyard. Verify seating, tail clearance, support
for large cases and application-specific insulation distances separately.

Pages 34–35 give solderability and heat resistance **tests**. Do not
apply the 7.2 mm exception there as a case dimension. For assembly
(pp. 36–38), avoid reflow and place after adhesive curing. For wave
soldering check the profile on p. 36 and MKT body limits on p. 37
(preheat ≤125 °C, soldering ≤160 °C for ≤45 s). Manual or selective
soldering requires body ≤120 °C. The manual example uses a tip below
360 °C for at most 3 s. Avoid loading the terminals or bending them to fit.

The offline inputs contain no eligible manufacturer, KiCad or distributor
solid. Rung 4 uses original maximum boxes seated at z = 0, with the
recesses filled and wire tails omitted. The height records cover seated
cases only. Check any added standoff and underside projection separately.
