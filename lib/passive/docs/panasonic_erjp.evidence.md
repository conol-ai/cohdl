# Panasonic ERJP06 and ERJP08 anti-surge thick film chip resistors

The 21 complete F orders below use two dedicated reflow lands. Their
ordering syntax and value ranges come from the family tables. Confirm
availability and the current delivery specification with Panasonic before
design freeze or purchase. No supplier binding or alternate is included.

## Evidence and scope

All four Panasonic Industry PDFs apply to every order below. Dates are
printed issue dates. The capture records give 2026-12-27 UTC. The copies
were checked offline against their URL records, byte counts and SHA-256.
No manufacturer CAD was used. The PDFs stay outside the package under
LIBRARY.md §2 condition 3. The existing package alone exceeded 27,288,503
bytes. Redistribution rights remain unconfirmed.

| Panasonic document | Printed date | PDF pages | Pages used | SHA-256 |
|---|---|---:|---|---|
| [AOA0000C331, Anti-Surge Thick Film Chip Resistors](https://industrial.panasonic.com/cdbs/www-data/pdf/RDO0000/AOA0000C331.pdf) | 2026-03-28 | 9 | 1 ordering, 2 ratings, 3 curves and construction, 4 dimensions and ESD, 5 tests, 6–9 precautions | `ae9046912bbabace1851da64039cd4d426063ac0a4a9827eae52ae5fa04903ec` |
| [DMM0000COL17, Surface Mount Resistors Land Pattern](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL17.pdf) | 2025-12-24 | 3 | 1 rectangular type, ERJP | `fc707b230cce91d464bc3aaf1ed614fa5b412f40cbe7df7cab1541d2c164a882` |
| [DMM0000COL26, Surface Mount Resistors Packaging Method (Taping)](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL26.pdf) | 2026-05-28 | 4 | 2 anti-surge rows | `2f9dadece46f54d40343dda99bde4ddf16cfd5d5cded51ce49f37c1b9f30cf4e` |
| [DMM0000COL14, Surface Mount Resistors Recommended Soldering Conditions](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL14.pdf) | 2020-03-01 | 1 | 1 rectangular reflow | `e45fce2af6de6c7145f0fc725e979ccbb69d586e004956b209d9f49d3a99490f` |

AOA0000C331 pp. 6 and 7–9 carry their own dates of 2024-05-10 and
2023-06-30 respectively. Check special-use agreements, mounting direction
as taped, environmental restrictions, board stress, storage and solder
volume with the actual assembly.

## Decoding and rating limits

AOA0000C331 pp. 1–2 and COL26 p. 2 give ERJ + P06 (0805) or P08 (1206),
F (±1%), four value characters and V (punched carrier, 4 mm pitch,
5,000 per reel). R is the decimal point in 20R0 and 75R0. Otherwise
multiply the first three digits by ten raised to the last digit in ohms.
The F rows allow E24 and E96 from 10 Ω through 1 MΩ. PM8 starts at
1.02 MΩ and is a distinct series. No packaging code was inferred for
`ERJP06F1200`, `ERJP06F8200`, `ERJP08F1004`, `ERJP08F3300` or
`ERJP08F4700`. All five are excluded. The first two also carried
±200 ppm/K in the comparison data, inconsistent with the F row.

Resistance is tested at 20 °C and TCR at +25/+155 °C (p. 5). P06 F
has ±300 ppm/K below 33 Ω and ±100 ppm/K from 33 Ω up. P08 F has
±100 ppm/K throughout. Only the 20 Ω order here uses ±300 ppm/K.

| Series | Full power | Rated ambient | Rated terminal | Limiting element voltage | 5 s overload test ceiling |
|---|---:|---:|---:|---:|---:|
| P06 | 500 mW | 70 °C | 115 °C | 400 V | min(1.77 × RCWV, 600 V) |
| P08 | 660 mW | 70 °C | 125 °C | 500 V | min(2 × RCWV, 1000 V) |

The two temperature methods describe one power allowance. Prefer terminal
temperature when in doubt (p. 2 notes 1–2). Keep the case below 155 °C
within the −55 to +155 °C category. Follow the selected p. 3 curve.
The solid P06/P08 ambient trace falls from full power at 70 °C through
about 50% at 125 °C to zero at 155 °C. The dotted extension belongs to
P14. Terminal curves fall from their respective rated points to zero at
155 °C. Verify self-heating and neighbouring heat sources on the board.

For p. 2 note 3 the part argument `V` sets `voltage_rating` to
`min(isqrt(power_mW × nominal_ohms × 1000), element_limit_mV)` in mV.
The integer square root rounds down. `operating_voltage_max` records the
element ceiling alone. At 330 kΩ the power term gives 466690 mV.
At 680 kΩ it gives 669925 mV before the 500000 mV cap. At that cap
the nominal load is about 368 mW, so 660 mW cannot be used at 680 kΩ.

D001 checks annotated net voltages individually. Check the actual drop,
minimum resistance including tolerance and drift, derated power, current
and unequal sharing in series or parallel separately. Neither power nor
voltage allowances can simply be added. These values provide no insulation,
creepage or clearance rating. Verify spacing under actual board and
environmental conditions. Note 4 and p. 5 describe overload tests only.
Page 4 ESD plots are reference data. Qualify pulses in the application
(p. 8).

| Order | Grid | Ω | ±ppm/K | mW | RCWV floor (mV) |
|---|---|---:|---:|---:|---:|
| `ERJP06F1001V` | E24/E96 | 1000 | 100 | 500 | 22360 |
| `ERJP06F1300V` | E24/E96 | 130 | 100 | 500 | 8062 |
| `ERJP06F1301V` | E24/E96 | 1300 | 100 | 500 | 25495 |
| `ERJP06F20R0V` | E24/E96 | 20 | 300 | 500 | 3162 |
| `ERJP06F2701V` | E24 | 2700 | 100 | 500 | 36742 |
| `ERJP06F4700V` | E24 | 470 | 100 | 500 | 15329 |
| `ERJP06F5100V` | E24 | 510 | 100 | 500 | 15968 |
| `ERJP06F75R0V` | E24/E96 | 75 | 100 | 500 | 6123 |
| `ERJP08F1001V` | E24/E96 | 1000 | 100 | 660 | 25690 |
| `ERJP08F1150V` | E96 | 115 | 100 | 660 | 8712 |
| `ERJP08F2001V` | E24/E96 | 2000 | 100 | 660 | 36331 |
| `ERJP08F2002V` | E24/E96 | 20000 | 100 | 660 | 114891 |
| `ERJP08F2003V` | E24/E96 | 200000 | 100 | 660 | 363318 |
| `ERJP08F2373V` | E96 | 237000 | 100 | 660 | 395499 |
| `ERJP08F2401V` | E24 | 2400 | 100 | 660 | 39799 |
| `ERJP08F2403V` | E24 | 240000 | 100 | 660 | 397994 |
| `ERJP08F2701V` | E24 | 2700 | 100 | 660 | 42213 |
| `ERJP08F3003V` | E24 | 300000 | 100 | 660 | 444971 |
| `ERJP08F3303V` | E24 | 330000 | 100 | 660 | 466690 |
| `ERJP08F4021V` | E96 | 4020 | 100 | 660 | 51509 |
| `ERJP08F6803V` | E24 | 680000 | 100 | 660 | 500000 |

## Reflow geometry in millimetres

AOA0000C331 pp. 3–4 show two interchangeable wraparound electrodes.
The following are package limits. Here a and b describe the electrodes.

| Series | L | W | T | Top a | Underside b |
|---|---|---|---|---|---|
| P06 | 1.80–2.20 | 1.15–1.35 | 0.50–0.70 | 0.05–0.45 | 0.20–0.60 |
| P08 | 3.00–3.25 | 1.45–1.65 | 0.50–0.70 | 0.20–0.60 | 0.30–0.70 |

**COL17 p. 1 uses different letters for the copper.** In the upper
rectangular example, a is the inner gap, b the outside span and c the
transverse pad width. The right-hand table explicitly includes ERJP.
Each rectangular pad measures (b − a)/2 × c. In top view, +y down,
the chip centre is the origin. At y = 0, assign required passive A/1
to x = −(a + b)/4 and B/2 to x = +(a + b)/4 by local convention.
No drill, exposed pad or polarity mark is needed.

| Land | Allowed a / b / c | Selected a / b / c | Pad | Absolute x | Courtyard |
|---|---|---|---|---:|---|
| `FP_PANASONIC_ERJP06` | 1.0–1.4 / 3.2–3.8 / 0.9–1.4 | 1.10 / 3.40 / 1.40 | 1.15 × 1.40 | 1.125 | 4.00 × 2.00 |
| `FP_PANASONIC_ERJP08` | 2.0–2.4 / 4.4–5.0 / 1.2–1.8 | 2.10 / 4.60 / 1.80 | 1.25 × 1.80 | 1.675 | 5.20 × 2.40 |

These are local selections within the example ranges. Small gaps preserve
contact on short chips, and the widest listed copper covers maximum W
when centred. On each end the minimum axial overlap is the lesser of
minimum underside b and (minimum L − gap)/2, giving 0.20 and 0.30.
The longest underside on the shortest chip can extend 0.25 inward past
the copper in both cases. Minimum toe beyond maximum L is 0.60 and
0.675. Centred transverse margin per side is only 0.025 and 0.075.
Check placement error, solder balance and tombstoning before production.

Local process choices include full-size paste and 0.05 mask expansion
per edge. Mask openings are 1.25 × 1.50 and 1.35 × 1.90, leaving
1.00 and 2.00 webs. Each courtyard adds 0.30 per copper edge and
0.25 beyond the mask. Reference-only silk at (0, −2.20) and
(0, −2.40) centres the text 1.45 beyond the mask edge. Check the final
text, mask registration and stencil with the fabricator. COL14 p. 1
gives at most two reflows. Its Sn/Ag/Cu example preheats at 150–180 °C
for 60–120 s, heats above 230 °C for 30–40 s and limits the peak to
260 °C for at most 10 s. Measure terminals and qualify the actual process.

Existing `RESC_0805` has a/b/c = 1.05/2.95/1.45 (span short, width
high). `RESC_1206` has 1.95/4.05/1.80 (gap and span short). Both
remain unchanged. Neither existing body record covers the 0.70 maximum
height for these orders. The [dedicated models](drawn-outline.evidence.md)
use this maximum and a nominal plan. The end colours show the nominal
top and bottom metallisation limits. They do not describe layer thickness.
Check the full tolerances and the board clearance before release.
