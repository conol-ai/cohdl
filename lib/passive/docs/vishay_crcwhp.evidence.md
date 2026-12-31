# Vishay Draloric CRCW-HP e3

The supplied copy of document 20043 (17-Mar-2026) has 11 PDF pages,
including the final disclaimer. The local path is
`inputs/phase2/doc/vishay-crcwhp.pdf`, 153,511 bytes, SHA-256
`5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8`.
Its adjacent `.pdf.source.json` reports the
[manufacturer URL](https://www.vishay.com/docs/20043/crcwhpe3.pdf)
as both requested and final on 2026-12-24. The local digest agrees with
that record. This offline review used extracted text and rendered pages.
Live origin and current availability remain unverified. Keep the PDF
private under LIBRARY.md §2 condition 3 and because redistribution
permission has not been established. No external CAD was used.

## Order codes

The CERN inventory (`inputs/phase2/phase2.json`, lane `crcwhp`) gives
`VISHAY DRALORIC` throughout, matching the p. 1 masthead ignoring case.
The table preserves each original MPN. Pages 2–3 establish coverage by
ordering rule. CRCW + case + four value characters (R decimal, K thousands)
+ grade + tape + HP selects the pulse-proof high-power series. Keep HP
even for the link. The standard CRCW and SnPb families mentioned on p. 4
are outside this register. No stock, substitution or procurement claim.

* FK means ±1%, ±100 ppm/K, E24 or E96. 499 and 402 ohm use E96.
  JN means ±5%, ±200 ppm/K, E24. All finite values fall in 1 ohm to 1 Mohm.
* EA (ET1) uses 8 mm paper type 1a, 4 mm pitch, 5000 per reel.
  For 2512, EG (E67) uses 8 mm pitch and 2000 per reel, EH (E82)
  uses 4 mm pitch and 4000 per reel. Both use 12 mm blister type 2a.
  All selected reels are 180 mm.
* 0000 Z0 means a jumper. Page 2 limits this 0805 to 6 A and 5 mohm,
  with no TCR or percentage grade. At those limits the drop is 30 mV
  and loss 180 mW. Verify interconnect ampacity, joints and heating.
  The nominal zero is for identification. The separate link type carries
  both maxima and avoids the percentage requirement of `Resistor`.

| CERN | Order code | Case | Nominal ohm | Grade | Tape | D001 mV |
|---|---|---|---:|---|---|---:|
| R11391 | `CRCW060310R0FKEAHP` | 0603 | 10 | FK | EA | 1807 |
| R11392 | `CRCW06033K00FKEAHP` | 0603 | 3000 | FK | EA | 31306 |
| R11393 | `CRCW060347R0FKEAHP` | 0603 | 47 | FK | EA | 3918 |
| R11394 | `CRCW08050000Z0EAHP` | 0805 | 0 | Z0 | EA | link |
| R11395 | `CRCW08051K00FKEAHP` | 0805 | 1000 | FK | EA | 22248 |
| R11396 | `CRCW080547R0FKEAHP` | 0805 | 47 | FK | EA | 4823 |
| R11397 | `CRCW0805499RFKEAHP` | 0805 | 499 | FK | EA | 15716 |
| R11398 | `CRCW0805680RFKEAHP` | 0805 | 680 | FK | EA | 18346 |
| R11399 | `CRCW080568R0FKEAHP` | 0805 | 68 | FK | EA | 5801 |
| R11400 | `CRCW080582R0FKEAHP` | 0805 | 82 | FK | EA | 6371 |
| R11401 | `CRCW1206100RFKEAHP` | 1206 | 100 | FK | EA | 8616 |
| R11402 | `CRCW120610K0FKEAHP` | 1206 | 10000 | FK | EA | 86168 |
| R11403 | `CRCW120612K0FKEAHP` | 1206 | 12000 | FK | EA | 94392 |
| R11404 | `CRCW12061K00FKEAHP` | 1206 | 1000 | FK | EA | 27248 |
| R11405 | `CRCW12061K10FKEAHP` | 1206 | 1100 | FK | EA | 28578 |
| R11406 | `CRCW12061K20JNEAHP` | 1206 | 1200 | JN | EA | 29240 |
| R11407 | `CRCW1206220RFKEAHP` | 1206 | 220 | FK | EA | 12780 |
| R11408 | `CRCW12063K00FKEAHP` | 1206 | 3000 | FK | EA | 47196 |
| R11409 | `CRCW12064R70FKEAHP` | 1206 | 4.7 | FK | EA | 1868 |
| R11410 | `CRCW1206680RFKEAHP` | 1206 | 680 | FK | EA | 22469 |
| R11412 | `CRCW2512100RFKEHHP` | 2512 | 100 | FK | EH | 12186 |
| R11413 | `CRCW251215K0JNEGHP` | 2512 | 15000 | JN | EG | 146201 |
| R11414 | `CRCW2512200RFKEHHP` | 2512 | 200 | FK | EH | 17233 |
| R11416 | `CRCW251233R0FKEGHP` | 2512 | 33 | FK | EG | 7000 |
| R11418 | `CRCW2512402RFKEGHP` | 2512 | 402 | FK | EG | 24432 |
| R11419 | `CRCW2512430RFKEHHP` | 2512 | 430 | FK | EH | 25269 |
| R11420 | `CRCW25125R60FKEHHP` | 2512 | 5.6 | FK | EH | 2883 |
| R11421 | `CRCW251282R0FKEHHP` | 2512 | 82 | FK | EH | 11034 |
| R11422 | `CRCW2512910RFKEGHP` | 2512 | 910 | FK | EG | 36760 |

## Continuous and transient limits

Pages 1 and 6 give two distinct thermal references for the resistors.
The ambient curve sets `power_rating`. Use the separate terminal curve
only with a qualified terminal temperature measurement.

| Case | P70 W | W at terminal 105 °C | Umax V RMS/DC | 1 min insulation V |
|---|---:|---:|---:|---:|
| 0603 | 0.33 | 0.75 | 75 | 100 |
| 0805 | 0.50 | 1.50 | 150 | 200 |
| 1206 | 0.75 | 1.50 | 200 | 300 |
| 2512 | 1.50 | 2.00 | 500 | 300 |

The inventory history in batch 028 lists 100 V for R11391 and R11393.
Use 75 V as the working ceiling. R11395, R11399 and R11400 carry
0.33 W in the historical power field. The 0805 sheet gives 0.50 W
under its P70 conditions. Retain any stricter application limits.

From −55 °C through the applicable knee (ambient 70 °C or terminal
105 °C), use the corresponding plateau. Above the knee multiply by
(155 − T)/(155 − knee), reaching zero at 155 °C. For example, a 1206
at 100 °C ambient has at most 0.4853 W by that curve. The film must
stay at or below 155 °C. Verify the actual board copper area, thickness,
thermal paths, neighbouring heat and airflow. The assembled temperature
rise is approximately P × Rth. Page 1 note (3) requires Rth ≤ 110 K/W
for 1206 P70. At 70 °C and 0.75 W this gives up to 82.5 K rise and
152.5 °C film. The land alone establishes no board thermal resistance.

Page 7 uses the lesser of Umax and sqrt(P70 × R) for endurance.
The library screens steady voltage at initial low tolerance using
`floor(1000 × min(Umax, sqrt(P70 × Rnom × (1 − tolerance))))` mV.
D001 checks individual net annotations. Verify true differential voltage,
derated power, temperature coefficient and drift separately. Page 1 gives
up to 2% change after 1000 h and 4% after 8000 h at P70.

Page 8 overload *tests* cap each voltage at 2 × Umax. With
U = sqrt(P70 × R), the 5 s test uses 2.5 U, the ten 10/700 µs pulses
use 10 U and the 1000 periodic cycles (0.1 s on, 2.5 s off) use sqrt(15) U,
subject to that cap. For application pulses check both duration-dependent
load and voltage curves on pp. 5–6. Single pulses require negligible
average power and fewer than 1000 events. Repeated pulses must also
respect ambient-derated average power. No pulse envelope is encoded.

## Reflow geometry and body

Pages 3–4 identify pure matte tin over nickel and reflow compatibility.
Page 9 shows the unpolarized end contacts. Local numbering in top view
is A/1 left and B/2 right with +y down. Dimensions below are mm.
T1 and T2 are bottom and top wraps along L, each ±0.20 mm.

| Case | L | W | H | T1 | T2 | Reflow G | Y | X | Z | Centre magnitude |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0603 | 1.6±0.10 | 0.85±0.10 | 0.45±0.10 | 0.30 | 0.30 | 0.75 | 0.75 | 1.00 | 2.25 | 0.750 |
| 0805 | 2.0±0.15 | 1.25±0.15 | 0.50±0.10 | 0.40 | 0.35 | 1.00 | 0.95 | 1.45 | 2.90 | 0.975 |
| 1206 | 3.1±0.20 | 1.60±0.15 | 0.50±0.15 | 0.50 | 0.45 | 1.50 | 1.05 | 1.80 | 3.60 | 1.275 |
| 2512 | 6.3±0.20 | 3.15±0.15 | 0.60±0.10 | 0.60 | 0.60 | 5.00 | 1.25 | 3.35 | 7.50 | 3.125 |

Each `FP_VISHAY_CRCW<size>_HP` uses two rectangular surface lands
Y along x and X across, y = 0 and x = ±(G + Y)/2. Z = G + 2Y.
Even at minimum L each end reaches beyond G/2, and maximum L and W
fit inside Z and X. The generic lands and the standard CRCW2512
reflow land differ in pitch. Recheck placement and routing on migration.

Library choices are a rectangular courtyard 0.25 mm beyond copper on
each edge, reference 1 mm above it, no polarity mark or drill, same-side
paste and mask with no local adjustment. The sheet specifies no aperture
bias. Confirm mask registration, web, stencil and thermal balance with
fabrication and assembly. The supplied material includes no qualified
manufacturer, KiCad or distributor solid for these exact cases. Generated
boxes use nominal plan and maximum H at z = 0 for seating review. Allow
for plan tolerances and solder standoff in mechanical clearance checks.
