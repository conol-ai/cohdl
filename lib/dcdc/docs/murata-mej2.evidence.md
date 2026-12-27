# Murata Power Solutions MEJ2

Private offline copy `inputs/phase2/doc/zmur-mej-dk.pdf`, [DigiKey mirror](https://media.digikey.com/pdf/Data%20Sheets/Murata%20PDFs/MEJ2.pdf),
captured 2026-12-24 UTC, 1,132,655 bytes, SHA-256
`aac0310506f033c96d8130ae81e4864bb163ae7d5a9adfeebb2a0abc0c9d0075`.
Seven pages, KDC_MEJ2C.A01, ©2012, PDF modified 2012-04-27.
Release date unknown. Redistribution rights unestablished.
See [source limitations and hole budget](README.md#murata-power-solutions-sip-modules).

## Order table and continuous operating limits (p1)

Only a candidate maps to `MURATA_<MPN>` and `DCDC_MURATA_<MPN>`.
Currents and voltage magnitudes for dual units are per rail.
A hold row records a D001 conflict at rated output magnitude. It has no
exported declarations. See [restoration criteria](RELEASE-STATUS.md#028-unpublished-candidate).

| CERN | MPN | VIN min / typ / max V | Output V | Rated mA | Status |
|---|---|---|---|---|---|
| R05637 | MEJ2D0509SC | 4.5 / 5 / 5.5 | ±9 | 111 | hold |
| R05638 | MEJ2D0512SC | 4.5 / 5 / 5.5 | ±12 | 83 | hold |
| R05639 | MEJ2D0515SC | 4.5 / 5 / 5.5 | ±15 | 67 | hold |
| R05640 | MEJ2D1212SC | 10.8 / 12 / 13.2 | ±12 | 83 | candidate |
| R05641 | MEJ2D1215SC | 10.8 / 12 / 13.2 | ±15 | 67 | hold |
| R05642 | MEJ2D1515SC | 13.5 / 15 / 16.5 | ±15 | 67 | candidate |
| R05643 | MEJ2S0303SC | 2.97 / 3.3 / 3.63 | 3.3 | 606 | candidate |
| R05644 | MEJ2S0512SC | 4.5 / 5 / 5.5 | 12 | 167 | hold |

The p2 absolute VIN maxima in ascending input groups are 5, 7, 15 and
18 V. D001 uses the lower continuous limits above. Keep within **2 W
total** even when rounded current entries multiply to slightly more.
For R05639, R05641 and R05642, the p1 values give
2 × 15 V × 67 mA = 2.010 W. For R05644, 12 V × 167 mA = 2.004 W.
Budget the sum of actual rail powers against the p2 limit in all four cases.

The p2 free-air chart spans 0.2–2 W at −40 to +85 °C. The UL 60601
plot is pending/TBC. UL 60950 case limits conflict (155 °C p2 vs
130 °C p3). Resolve with the manufacturer before qualification.
The 5200 VDC one-second flash test (pp2–3) establishes no board rating.
No medical or dielectric qualification claimed. Check external anti-surge
input fusing (p3, 2 A for 3.3 and 5 V, 750 mA for 12 and 15 V).
Consult p3 for the two load regulation envelopes. P4 requires 10% load
for specification, warns of typically doubled voltage below 5% load
and recommends at most 10 µF output capacitance.

## Drawing and pin table (p7, mm)

The front view numbers from left. Flip the bottom view vertically so its
lower edge becomes the upper edge on the PCB. Both lands have 1 +VIN,
2 −VIN, 5 −VOUT and 7 +VOUT. Positions 3 and 4 are absent.
On `FP_MURATA_MEJ2D_SIP`, 6 is the secondary 0 V (COMMON) and 5 drives
the negative rail. On `FP_MURATA_MEJ2S_SIP`, 5 is the return and *6 is
absent*, including the hole. There are no NC terminals. Keep 2 isolated
from the secondary return.

Maximum envelope 19.65 × 9.95 × 12.65, including the feet. Centre the
envelope. Use the printed 2.95 to pin 1 and 2.5 ±0.5 to the row.
The drawing looks closer to two millimetres on X and the dashed
recommendation is schematic. Verify this datum against samples. Use
the dimension, never the picture scale. Pin 1 is (−6.875, −2.475).
Add (pin number − 1) × 2.54 on X. The 25 × 13 courtyard adds 2.675
and 1.525 per side to the maximum plan, allowing for offset uncertainty.
General ±0.25, leads 0.45–0.55 × 0.20–0.30, true position within
±0.25 as printed, tails 3.60–4.60. Check the stricter assembly budget
in the README. Review wave solder limits on pp2–3.
