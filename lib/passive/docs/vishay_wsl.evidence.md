# Vishay Dale WSL current shunts

Document 30100, 20-Nov-2026, 5 PDF pages. Read the supplied
`inputs/phase3/doc/vishay-wsl.pdf` offline. The adjacent `.source.json`
records the Vishay URL in README.md and capture on 2026-12-24.
Local SHA-256
`3edc90430580e47b09c77c70b47ac1afd876971e89b4783d243661e8ff6a1300`.
Private evidence under LIBRARY.md §2 condition 3. Redistribution rights
unconfirmed. No independent live retrieval or CAD.

Pages 1–3. R0400 = 0.0400 Ω, 3L000 = 3.000 mΩ (L below 0.01 Ω).
F = ±1%, EA = lead-free tape/reel (4000 for 1206, 2000 for 2512).
The 1% ranges are 1–200 and 0.5–500 mΩ respectively. The 2512 power
reduction above 0.1 Ω does not apply here. Derate above 70 °C per
p. 3. Component TCR including terminals, measured −55 to +155 °C,
is ±75 ppm/°C at 40 mΩ and ±150 at 3 mΩ. Element TCR alone is
insufficient. Operating range −65 to +170 °C. Use only the WSL table.

## Page 2, solder pad dimensions in printed mm

| Land | L × W × H | Electrode T | a / b / l | x offset |
|---|---|---|---|---|
| `FP_VISHAY_WSL1206_6M_200M` | 3.20 × 1.60 × 0.635 | 0.508 | 1.65 / 1.93 / 1.80 | 1.725 |
| `FP_VISHAY_WSL2512_1M_4M9` | 6.35 × 3.18 × 0.635 | 2.21 | 3.05 / 3.68 / 1.27 | 2.16 |

L, W, H and T each have ±0.254 mm tolerance. Select 0.006–0.20 Ω
and 0.001–0.0049 Ω respectively. In the latter row a and l span
two rows, while T changes. Place a × b at ±(a + l)/2. These are
two-terminal shunts. Take separate symmetric sense traces from the
inner edges as illustrated. Check trace and solder resistance, thermal
spreading, pulse energy and actual current. D001 cannot assess those.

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
| `WSL1206R0400FEA` | 40mohm | 75 | 250 | 100 |
| `WSL25123L000FEA` | 3mohm | 150 | 1000 | 54 |
