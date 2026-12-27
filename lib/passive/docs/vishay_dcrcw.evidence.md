# Vishay D/CRCW e3, standard operation

Document 20035, revision 14-Apr-2026, 13 PDF pages. Read the existing
`lib/passive/docs/vishay_d_crcw_e3_datasheet.pdf` (URL in README.md).
Local SHA-256
`efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd`.
No new PDF or CAD.

Pages 1–3. CRCW0603 = D11 and CRCW0805 = D12. M denotes millions
of ohms with the decimal point at M. 2M61, 4M70, 10M0, 4M32 and
4M53 give 2.61, 4.70, 10.0, 4.32 and 4.53 MΩ respectively.
F = ±1%, K = ±100 ppm/K. All lie in the 1 Ω to 10 MΩ E24/E96 row,
including the upper endpoint. EA = ET1, lead-free paper tape, 5000.
Use standard P70 of 100 and 125 mW at 75 and 150 V AC rms/DC
respectively. The larger 125 and 250 mW ratings on p. 1 refer to
extended operation (p. 2). Keep film temperature within 155 °C,
derate above 70 °C and check surface leakage at megohm values.

## Page 11, metric reflow recommendations

| Land | L × W × H, mm | T1 and T2, mm | G / Y / X / Z, mm |
|---|---|---|---|
| `FP_VISHAY_CRCW0603_REFLOW` | 1.55 +0.10/−0.05 × 0.85 ±0.10 × 0.45 ±0.05 | both 0.30 ±0.20 | 0.75 / 0.75 / 1.00 / 2.25 |
| `FP_VISHAY_CRCW0805_REFLOW` | 2.00 +0.20/−0.10 × 1.25 ±0.15 × 0.50 ±0.10 | 0.30 +0.20/−0.10 and 0.30 ±0.20 | 1.00 / 0.95 / 1.45 / 2.90 |

Pads Y × X at ±(G + Y)/2 give offsets 0.75 and 0.975.
The HP family happens to use these copper dimensions. Keep its
20043 models and evidence separate. D11 has a lower maximum height
(0.50 vs 0.55), and D12 has a different length interval
(1.90–2.20 vs 1.85–2.15). These records bind to 20035 only.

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
| `CRCW06032M61FKEA` | 2610000ohm | 100 | 100 | 75000 |
| `CRCW08054M70FKEA` | 4700000ohm | 100 | 125 | 150000 |
| `CRCW080510M0FKEA` | 10000000ohm | 100 | 125 | 150000 |
| `CRCW08054M32FKEA` | 4320000ohm | 100 | 125 | 150000 |
| `CRCW08054M53FKEA` | 4530000ohm | 100 | 125 | 150000 |
