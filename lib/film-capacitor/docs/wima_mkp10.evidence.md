# WIMA MKP 10

PP with double-sided metallized electrodes. Main Catalogue 2026 (03.26), p. 52. See [catalogue provenance,
order fields and assembly limits](README.md) and [operating limits](../README.md#wima-pulse-orders).

| CERN | Order | Page | C | ±% | DC V | AC table V RMS | dV/dt V/µs | 2 s test × Ur | Box | L × W × H mm | PCM mm | Wire mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R02700 | MKP1F031003G00MB00 | 53 | 100nF | 20 | 250 | 180 | 650 | 1.6 | 3G | 13 × 6 × 12 | 10 | 0.6 |
| R02701 | MKP1U022204J00JSSD | 57 | 22nF | 5 | 2000 | 700 | 4400 | 1.6 | 4J | 18 × 9 × 16 | 15 | 0.8 |
| R02702 | MKP1U034707G00KSSD | 58 | 470nF | 10 | 2000 | 700 | 1150 | 1.4 | 7G | 41.5 × 20 × 39.5 | 37.5 | 1 |
| R02703 | MKP1V022205I00MSSD | 59 | 22nF | 20 | 2500 | 700 | 11500 | 1.4 | 5I | 26.5 × 11 × 21 | 22.5 | 0.8 |
| R02704 | MKP1W032207F00KSSD | 59 | 220nF | 10 | 3000 | 700 | 1800 | 1.2 | 7F | 41.5 × 19 × 32 | 37.5 | 1 |

The prefix MKP1 denotes MKP 10 (p. 131). Use 00 for the two-pin
version on pp. 53, 58–59. Page 59 gives interchangeable wires and
±0.4 mm exit pitch. R02702 uses 7G as printed on pp. 58 and 136.
The historical Case field (19 wide, 32 high) conflicts with this
order. Do not substitute 7F.

Page 52 gives self-healing PP, −55 to +105 °C, AEC-Q200 qualification,
<1 FIT at half Ur and 40 °C, and slopes at rated swing for TA < 40 °C.
The 500 h humidity test at 85 °C and UrDC is separate. The 2 s test
depends on both voltage and **length** (41.5 mm for 7G and 7F).

Page 53 prints 250 V DC / 180 V AC without a star in the header.
Apply its AC footnote conservatively (also starred on p. 54), including
f ≤ 1000 Hz and the combined limit. Even 180 × 1.4 exceeds 250.
Pages 57–59 carry the same footnote for the higher voltages.
The sinusoidal guides on pp. 61–62 use 15 K internal rise. The 250 V
voltage graph begins at 100 Hz and the 2000–3000 V graphs at 1 kHz.
Check the PCM after the slash. For instance the 0.022 µF/22.5 trace
at 2500 V fits R02703, while 0.22 µF/37.5 at 2000 V cannot stand
for R02702 at 0.47 µF. None confirms a limit at 50/60 Hz.

### R02700 taped leads

B00 denotes AMMO 490 × 370 with H = 16.5 mm and taped pin code 00
(pp. 131, 133–135, size 3G). H locates the body relative to the feed
hole. Final cut length is unspecified. Only straight PCM 10 is supported.
Exclude the optional 7.5 mm crimp. Page 133 gives 0.6 mm wire
(+0.06/−0.05) and spacing 10 ±0.8 at the tape edge. A finished hole
of at least 1.25 mm cannot accommodate that entire spread with
0.66 mm wire and ±0.05 mm hole pitch (1.25 − 0.66 − 0.80 − 0.05
= −0.26 mm). Prepare and gauge to 10 ±0.4 mm at insertion before
using this land, leaving 0.14 mm diametral margin. Qualify trim,
tail length and solder fill on the actual assembly.
