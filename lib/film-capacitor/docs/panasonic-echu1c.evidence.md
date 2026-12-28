# Panasonic ECHU(X) 1C, 16 V DC

CW-H-802H, REFERENCE, established 1998-02-02, issue 12 dated 2022-04-01.
Read both rendered sheets of the two-page private capture
`inputs/phase3/doc/panasonic-echu1c.pdf` (54,094 bytes, 2026-12-24 UTC).
<https://industrial.panasonic.com/content/data/CP/PDF/HUX1C_X5_e.pdf>
SHA-256 `8990cfd64e05b6a4cd09ad8ba7819293fb6ba5c0c60e5fb3c166a53b1d1b9b3c`.
Redistribution permission unestablished. No current supply claim.

Sheet 1, item table and code key, capacitance at 1 kHz. G gives ±2%,
J gives ±5%. X is the suffix. Sheet 2 gives packing code 5 for a
180 mm reel, 8 mm plastic tape, 4 mm pitch, 4,000 K1 units.

| ID | Order | Table µF | pF | Tolerance |
|---|---|---:|---:|---:|
| R02336 | ECHU1C101JX5 | 0.0001 | 100 | ±5% |
| R02338 | ECHU1C122JX5 | 0.0012 | 1200 | ±5% |
| R02339 | ECHU1C221GX5 | 0.00022 | 220 | ±2% |
| R02340 | ECHU1C221JX5 | 0.00022 | 220 | ±5% |
| R02341 | ECHU1C222JX5 | 0.0022 | 2200 | ±5% |

Sheet 1 groups these rows under K1 (101 through 272). L × W × H is
1.6 ±0.2 × 0.8 ±0.15 × 0.7 ±0.15 mm. Two external electrodes wrap
the ends, e1 and e2 each 0.35 ±0.20 mm, g ≥0.4 mm. The stack uses
metallized plastic film. Neither PPS nor a plating composition is specified.
See [land calculations and terminal assignment](README.md#chip-land-derivation).

Sheet 1 properties include the issue 11 correction. Withstand is 150%
of rated voltage for 60 s (24 V test only). Insulation resistance
≥3,000 MΩ at 20 °C after 60 s at 10 V DC. Dissipation factor ≤0.6%
at 1 kHz and 20 °C. Category −55 to +125 °C includes surface temperature
rise. Verify derating with Panasonic before use.
