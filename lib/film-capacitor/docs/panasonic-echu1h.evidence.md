# Panasonic ECHU(X) 1H, 50 V DC

CW-H-A06H, REFERENCE, established 1999-10-21, issue 12 dated 2022-04-01.
Read both rendered sheets of the two-page private capture
`inputs/phase3/doc/panasonic-echu1h.pdf` (52,764 bytes, 2026-12-24 UTC).
<https://industrial.panasonic.com/content/data/CP/PDF/HUX1H_X5_e.pdf>
SHA-256 `e9b6532055b71793c06ba531f24fd31f05a62fd6afb2955ae2dc9f27855c12d4`.
Redistribution permission unestablished. No current supply claim.

Sheet 1, item table and code key, capacitance at 1 kHz. G gives ±2%,
J gives ±5%. X is the suffix. Sheet 2 gives packing code 5 for a
180 mm reel, 8 mm plastic tape, 4 mm pitch, 3,000 J1 units.

| ID | Order | Table µF | pF | Tolerance |
|---|---|---:|---:|---:|
| R02345 | ECHU1H102GX5 | 0.001 | 1000 | ±2% |
| R02346 | ECHU1H102JX5 | 0.001 | 1000 | ±5% |
| R02348 | ECHU1H271GX5 | 0.00027 | 270 | ±2% |
| R02349 | ECHU1H271JX5 | 0.00027 | 270 | ±5% |
| R02350 | ECHU1H331JX5 | 0.00033 | 330 | ±5% |

Sheet 1 groups these rows under J1 (101 through 272). L × W × H is
2.0 ±0.2 × 1.25 ±0.2 × 0.9 ±0.2 mm. Two external electrodes wrap
the ends, e1 and e2 each 0.45 ±0.25 mm, g ≥0.6 mm. The stack uses
metallized plastic film. Neither PPS nor a plating composition is specified.
See [land calculations and terminal assignment](README.md#chip-land-derivation).

Sheet 1 properties include the issue 11 correction. Withstand is 150%
of rated voltage for 60 s (75 V test only). Insulation resistance
≥3,000 MΩ at 20 °C after 60 s at 50 V DC. Dissipation factor ≤0.6%
at 1 kHz and 20 °C. Category −55 to +125 °C includes surface temperature
rise. Verify derating with Panasonic before use.
