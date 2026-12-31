# TPS3808G, DBV six-pin orders

TI SBVS050N, May 2004 revised August 2026, 39 pages.
`inputs/phase4/doc/ti-tps3808.pdf` recorded 2026-12-24 UTC from
<https://www.ti.com/lit/ds/symlink/tps3808.pdf>.
SHA-256 `b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83`.
Redistribution rights unverified. Page 3 Table 4-1 and exact rows
in the 16 July 2026 addendum give these Active, Production, -40..125 C,
250 small T&R orders. Materials pages dated 15 August 2026 show Q3.
Both reel sizes are retained where listed.

| Order | Nominal rail / trip (V) | Mark | Order / tape / box pages | Reel mm |
| --- | --- | --- | --- | --- |
| TPS3808G01DBVT | adjustable / 0.405 | AVW | 19 / 24 / 27 | 178, 180 |
| TPS3808G12DBVT | 1.2 / 1.12 | AVY | 20 / 25 / 28 | 178 |
| TPS3808G18DBVT | 1.8 / 1.67 | AVR | 21 / 25 / 28 | 178, 180 |
| TPS3808G33DBVT | 3.3 / 3.07 | AVO | 22 / 25 / 28 | 178 |
| TPS3808G50DBVT | 5 / 4.65 | AVN | 22 / 26 / 28 | 178 |

Pages 4-7 and 10-11 give DBV RESET1, GND2, MR3, CT4, SENSE5,
VDD6. Use 1.7..6.5 V VDD with local 0.1 uF ceramic. RESET sinks
on low SENSE or low MR and needs 10 kohm..1 Mohm pull-up. RESET,
MR and SENSE each permit up to 6.5 V. Use a divider for a higher
G01 rail. MR has an internal pull-up and may float. Delay begins
after recovery of both inputs. CT open gives 12/20/28 ms, CT via
40..200 kohm to VDD gives 180/300/420 ms. For custom timing use
a low-leakage capacitor to GND (at least 100 pF nominal), e.g.
130 pF for 1.25 ms typical. Keep CT within VDD.

Pages 36-38 give DBV0006A 4214840/G (08/2024). Use the dedicated
sot rounded NSMD variant, 1.45 mm maximum height. Six pads at
x ±1.30 on 0.95 pitch, 1 upper left, y down. The adjacent DRV
drawings and thermal pad have no application to DBV. See the
sot drawing record for stencil and derived clearances.
