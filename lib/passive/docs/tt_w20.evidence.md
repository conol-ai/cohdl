# TT Electronics Welwyn W20 Series, commercial W22 and W24

The 3-page Vitreous Enamelled Wirewound Resistors sheet carries 10.19
on all three pages. The supplied private copy is
`inputs/phase5/doc/tt-w2.pdf`, SHA-256
`2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a`.
Its adjacent `.source.json` records the TT URL listed per order in
[README.md](README.md), 597589 bytes and capture on 2026-12-24.
No independent retrieval. The package exceeds the §2 condition 3
size threshold in LIBRARY.md and redistribution rights are unconfirmed.
No CAD used. Read the rendered pages, as text extraction also exposes
older ordering text. The obsolescence banner applies only to W215.

## Commercial ratings and order syntax

Page 3 gives type, hyphen, three or four E24 value characters (R in
ohms or K in kilohms at the decimal point), J for ±5% and I for standard
Pb-free packing. W22 ships taped on reels of 700 and W24 loose in boxes
of 50 (pp. 2–3). W22-3K3JI is the printed example. The other entries
follow that rule. No CECC release, availability or substitution inferred.

Page 1 gives commercial power at 25 °C, resistance range for J,
limiting element voltage and thermal impedance.

| Type | W | Range | V | K/W | Nominal mass |
|---|---:|---|---:|---:|---:|
| W22 | 7 | 0.1 Ω to 22 kΩ | 200 | 44 | 2 g |
| W24 | 14 | 0.2 Ω to 100 kΩ | 750 | 22 | 5 g |

For every order the source field 75PPM corresponds only to typical
TCR magnitude below 75 ppm/°C. Commercial maximum is ±200 ppm/°C
over −55 to +200 °C, also the stated ambient range. Measure resistance
6 mm from the body (p. 2), especially for sub-ohm parts. The commercial
1000 h load test at 25 °C gives 5% maximum change, 3.5% typical.
The sheet gives no board stack, airflow or fixture for that test.
The separate BS CECC 40-201-002 KB/MB requirements give 6/12 W at
70 °C. The p. 2 graph marks 116%, 100%, 54% at 25, 70, 200 °C
respectively, then a dashed extension to 315 °C. Do not multiply
commercial P25 by 116% or extend ambient use beyond 200 °C.
Confirm the applicable derating basis and test under actual conditions.

The p. 2 proof test (500 V minimum) and overload data do not set
continuous limits. For each order compute the integer square root of
P25 in mW times nominal R in mΩ, then clamp to the element limit in mV.
D001 checks annotated net potentials individually. Check actual terminal
difference, RMS heating, transients and insulation independently.
At fixed voltage a −5% resistor dissipates 1/0.95 times nominal power.
Recompute with minimum in-service resistance and derated power.

## Five W22 kilohm orders

The independent reading of TT's [W20 Series, 09.26](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W20.pdf)
on 2027-01-02 agrees with the rendered 10.19 sheet on commercial W22
ratings (p. 1 in both) and ordering (09.26 p. 4, 10.19 p. 3).
The SHA-256 above covers only the 10.19 PDF. The 09.26 and
[TT TN003](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Application-Note/TN003-Methods-for-Coding-Resistor-Values-in-Part-Numbers.pdf)
citations have no local PDF or digest here.

TT prints `W22-3K3JI` as its example. TN003 pp. 1–2 give the uppercase
`K` multiplier of 1000 and p. 2 explicitly shows `2K0`. All five values
are E24 within the commercial 0.1 Ω to 22 kΩ range. Each uses `J` (±5%)
and `I` (standard Pb-free, 700 per reel). The listings below corroborate
the individual order spellings only. They establish neither stock nor
supplier bindings.

| CERN Resistors THD reference | SQLite rowid | Manufacturer Part Number as recorded | Independent TT order | Order corroboration |
|---|---:|---|---|---|
| R11020 | 551 | `W22-12kJI` | `W22-12KJI` | [RS 1393442](https://uk.rs-online.com/web/p/through-hole-resistors/1393442) |
| R11027 | 569 | `W22-2k0JI` | `W22-2K0JI` | [Mouser 756-W22-2K0JI](https://www.mouser.in/en/ProductDetail/Welwyn-Components-TT-Electronics/W22-2K0JI?qs=sGAEpiMZZMvNd0dY0KymzgGgwVyDrhO8vHMrm8aCm7w%3D) |
| R11028 | 570 | `W22-2k2JI` | `W22-2K2JI` | [RS 1393470](https://uk.rs-online.com/web/p/through-hole-resistors/1393470) |
| R11029 | 571 | `W22-2k4JI` | `W22-2K4JI` | [Mouser product detail](https://my.mouser.com/en/ProductDetail/Welwyn-Components-TT-Electronics/W22-2K4JI?qs=sGAEpiMZZMvNd0dY0KymzgGgwVyDrhO8aKWY0zcm9qA%3D) |
| R11036 | 590 | `W22-4k7JI` | `W22-4K7JI` | [RS 1442821](https://uk.rs-online.com/web/p/through-hole-resistors/1442821) |

The lowercase `k` strings remain distinct CERN records. No exact match,
alias or alternate is claimed. The separate `W22-240RJ` lacks the
packing and finish suffix and is excluded.

For these five orders use 7 W at 25 °C and a 200 V element limit.
Only 12 kΩ reaches the clamp (289827 mV before it, 200000 mV after).
The CERN ±75 ppm/°C field reflects typical performance. Over −55 to
+200 °C, 10.19 gives typical magnitude below 75 ppm/°C and 09.26
reports ±75 ppm/°C typical. Both give ±200 ppm/°C maximum.

All five CERN cases read `LS30.48 L22 x D8` with 8 mm component height.
The local `FP_TT_W22_H3600` has 36 mm pitch, 5.52 mm wider, with a
raised body. At 30.48 mm pitch the same worst-case forming allowances
below would leave (30.48 − 22)/2 − 0.30 − 0.10 − 2.30 = 1.54 mm
straight, short of TT's 1.6 mm minimum. Form and gauge the leads for
the local holes off board. The two mounting patterns are incompatible.

## Horizontal mounting contract

Page 1 shows straight axial leads. W22 has L ≤22 mm and f ≥23.1 mm
to tape. Page 2 gives tape span b = 73 ±2 mm. W24 has L ≤53.5 mm
and minimum 30 mm leads per p. 1 Terminations. Both have D ≤8 mm
and nominal 0.8 mm solder-coated, nickel-plated copper-clad steel wire.
No wire tolerance, PCB pattern, installed lift or forming tolerance is
specified. IEC 68.2.21 covers termination strength and IEC 115-1
clause 4.17.3.2 covers solderability. Neither citation establishes a
board mounting standard here. Page 2 requires ≥1.6 mm before bending,
recommends ≥1.2 mm bend radius and describes solderability to within
4 mm of the body.

The following are **local process requirements** in mm. Qualify a first
article and screen each lot for these forms. Reject incompatible stock
or processes. No factory preform or drop-in compatibility assumed.

* Top view, +y down, midpoint origin. The two ends are interchangeable.
  Assign passive A/1 left and B/2 right. Set pitch to maximum length
  plus 7 per end rounded up to an even mm, giving 36 for W22 and 68
  for W24. Support the leads off board. Centre the body within 0.30
  along X and form two 90° bends with centreline radius 2.20 ±0.10.
  Gauge each downleg within 0.10 radial of its nominal axis throughout
  insertion. At maximum length the straight before each bend is at least
  7 − 0.30 − 0.10 − 2.30 = 4.30 for W22 and 4.55 for W24.
  Accept wire only within 0.75–0.90 over finish. Minimum inside radius
  is 2.10 − 0.45 = 1.65. Inspect for coating and weld damage.
* Gauge axis height 10 ±0.25 from the mounting face. Verify actual
  air gap ≥5.5 and body top ≤14.5, allowing for eccentricity. For each
  end measure horizontal run h from body to downleg centre. With h ≤9,
  board thickness ≤1.75 and trimmed tail 1.5–2, required wire length
  is h + height + (π/2 − 2) × radius + board + tail ≤22.10.
  Confirm this budget after tape removal or cutting. Check solderable
  finish, strain relief and tail clearance on either face.
* Ask for 1.40 ±0.05 finished plated holes, compensating the drill
  for plating. Require hole registration within 0.075 radial relative
  to the same datum. Minimum radial insertion slack is
  (1.35 − 0.90)/2 − 0.10 − 0.075 = 0.05. The 2.80 round pads
  give 0.70 nominal annulus. Verify remaining copper after fabrication,
  solder fill at both wire extremes and mechanical retention.
* The 46 × 20 and 78 × 20 courtyards allow 3.6 beyond each pad
  edge and 6 beside a centred maximum body. Reserve both faces.
  These are mechanical allowances only. At commercial power the simple
  thermal estimate gives 308 K rise for either type. Page 2 warns that
  hot enamel loses insulation. Prevent conductive contact and qualify
  creepage, lift, ventilation and clearances by measuring the body,
  joints, board and neighbours at worst load and ambient. Increase
  spacing or reduce dissipation as needed before use. No rated-load
  board approval or qualified seating drawing is available. Both
  installed models remain pending.

## Orders

| MPN | Nominal | Packing | P25 W | Limit V | Floor mV | voltage_rating mV |
|---|---:|---|---:|---:|---:|---:|
| `W22-0R18JI` | 180mohm | 700/reel | 7 | 200 | 1122 | 1122 |
| `W22-0R47JI` | 470mohm | 700/reel | 7 | 200 | 1813 | 1813 |
| `W22-0R51JI` | 510mohm | 700/reel | 7 | 200 | 1889 | 1889 |
| `W22-0R68JI` | 680mohm | 700/reel | 7 | 200 | 2181 | 2181 |
| `W22-10KJI` | 10000ohm | 700/reel | 7 | 200 | 264575 | 200000 |
| `W22-120RJI` | 120ohm | 700/reel | 7 | 200 | 28982 | 28982 |
| `W22-12KJI` | 12000ohm | 700/reel | 7 | 200 | 289827 | 200000 |
| `W22-1K0JI` | 1000ohm | 700/reel | 7 | 200 | 83666 | 83666 |
| `W22-1R0JI` | 1ohm | 700/reel | 7 | 200 | 2645 | 2645 |
| `W22-1R5JI` | 1500mohm | 700/reel | 7 | 200 | 3240 | 3240 |
| `W22-2K0JI` | 2000ohm | 700/reel | 7 | 200 | 118321 | 118321 |
| `W22-2K2JI` | 2200ohm | 700/reel | 7 | 200 | 124096 | 124096 |
| `W22-2K4JI` | 2400ohm | 700/reel | 7 | 200 | 129614 | 129614 |
| `W22-2R2JI` | 2200mohm | 700/reel | 7 | 200 | 3924 | 3924 |
| `W22-2R7JI` | 2700mohm | 700/reel | 7 | 200 | 4347 | 4347 |
| `W22-3K3JI` | 3300ohm | 700/reel | 7 | 200 | 151986 | 151986 |
| `W22-3R3JI` | 3300mohm | 700/reel | 7 | 200 | 4806 | 4806 |
| `W22-3R9JI` | 3900mohm | 700/reel | 7 | 200 | 5224 | 5224 |
| `W22-470RJI` | 470ohm | 700/reel | 7 | 200 | 57358 | 57358 |
| `W22-47RJI` | 47ohm | 700/reel | 7 | 200 | 18138 | 18138 |
| `W22-4K7JI` | 4700ohm | 700/reel | 7 | 200 | 181383 | 181383 |
| `W22-4R7JI` | 4700mohm | 700/reel | 7 | 200 | 5735 | 5735 |
| `W22-5R6JI` | 5600mohm | 700/reel | 7 | 200 | 6260 | 6260 |
| `W24-10KJI` | 10000ohm | 50/box | 14 | 750 | 374165 | 374165 |
| `W24-15KJI` | 15000ohm | 50/box | 14 | 750 | 458257 | 458257 |
| `W24-20RJI` | 20ohm | 50/box | 14 | 750 | 16733 | 16733 |
| `W24-22KJI` | 22000ohm | 50/box | 14 | 750 | 554977 | 554977 |
| `W24-2R0JI` | 2ohm | 50/box | 14 | 750 | 5291 | 5291 |
| `W24-33KJI` | 33000ohm | 50/box | 14 | 750 | 679705 | 679705 |
| `W24-3R3JI` | 3300mohm | 50/box | 14 | 750 | 6797 | 6797 |
| `W24-470RJI` | 470ohm | 50/box | 14 | 750 | 81117 | 81117 |
| `W24-47RJI` | 47ohm | 50/box | 14 | 750 | 25651 | 25651 |
| `W24-4K7JI` | 4700ohm | 50/box | 14 | 750 | 256515 | 256515 |
