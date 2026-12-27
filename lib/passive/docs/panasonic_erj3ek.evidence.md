# Panasonic ERJ3EK, 0603

Precision Thick Film Chip Resistors, AOA0000C304, 29-May-25, 8 PDF pages.
Read the supplied `inputs/phase3/doc/pana-erj.pdf` offline. The adjacent
`.source.json` records the Panasonic URL in README.md and capture on
2026-12-24. Local SHA-256
`78825b819853a63f57cc18214f321d2f1da9dc205a7e58af7db18ae73563e378`.
Private evidence under LIBRARY.md §2 condition 3. Redistribution rights
unconfirmed. No independent live retrieval or CAD.

Pages 2–3 select 3EK, F (±1%) and V (punched carrier, 4 mm pitch,
5000 pieces). The first three digits give the significand, the fourth
the decimal exponent in ohms. Thus 1052 gives 10500, 1181 gives 1180,
1823 gives 182000, 3300 gives 330 and 7320 gives 732. All fit the
10 Ω to 1 MΩ E24/E96 row. The 6EN size is 0805 and does not apply.
The 150 V overload ceiling applies to a test (p. 4, 2.5 times rated
voltage for 5 s, subject to that ceiling). Keep the case below 155 °C
and derate linearly above 70 °C ambient to zero at 155 °C (p. 3).

## Local reflow selection

Page 4, ERJ3E, mm. L = 1.60 ±0.15, W = 0.80 +0.15/−0.05,
T = 0.45 ±0.10, top a = 0.30 ±0.20 and underside b = 0.30 ±0.15.
Page 1 refers land guidance elsewhere. These are derived process choices
for `FP_PANASONIC_ERJ3EK`, without a manufacturer land claim.

For a centred chip the innermost possible underside edge is
1.45/2 − 0.45 = 0.275 from centre. Start copper at 0.25 and extend
to 1.125 (0.25 beyond the longest body). Allow 0.075 each side
of maximum width. Thus 0.875 × 1.10 at x = ±0.6875. Check registration,
solder volume and tombstoning on the production line. The existing
RESC_0603 body height of 0.45 would understate the 0.55 maximum.

## Order and rating audit

Top view, +y down, origin midway between interchangeable ends.
Local A/1 on the left and B/2 on the right, both passive and required.
Use rectangular copper with matching mask and paste. The courtyard
adds 0.25 mm per copper edge. Verify stencil and mask margins.

Compute mV by integer square root of P70 in mW times nominal R in
mΩ, capped by the working voltage where specified. D001 compares
each annotated net to this limit. Verify actual differential voltage,
low-end tolerance, temperature and dissipated power separately.
The table decodes the order syntax and makes no stock claim.

| Order | Nominal | ±ppm/K | mW | mV |
|---|---|---:|---:|---:|
| `ERJ3EKF1052V` | 10500ohm | 100 | 100 | 32403 |
| `ERJ3EKF1181V` | 1180ohm | 100 | 100 | 10862 |
| `ERJ3EKF1823V` | 182000ohm | 100 | 100 | 75000 |
| `ERJ3EKF3300V` | 330ohm | 100 | 100 | 5744 |
| `ERJ3EKF7320V` | 732ohm | 100 | 100 | 8555 |
