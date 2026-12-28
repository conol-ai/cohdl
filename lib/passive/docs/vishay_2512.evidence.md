# Vishay 2512 order codes and reflow lands

Each symbol is `R_` followed by the exact order code below. One primary per
symbol. These codes follow the manufacturer's ordering tables. Availability,
individual SKU confirmation and board qualification remain separate checks.

## Source identity

- [Vishay D/CRCW e3](https://www.vishay.com/docs/20035/dcrcwe3.pdf) covers CRCW2512100KFKEG, CRCW251210K0FKEG, CRCW2512121RFKEG, CRCW2512150RFKEG, CRCW2512196KFKEG and CRCW25121K20JNEG.
  [The same sheet](https://www.vishay.com/docs/20035/dcrcwe3.pdf) covers CRCW251230R1FKEG, CRCW251249R9FKEG, CRCW251261R9FKEG, CRCW251266R5FKEG and CRCW251275K0FKEG.
  20035, 14-Apr-2026, 13 pages. Read the existing package copy
  `docs/vishay_d_crcw_e3_datasheet.pdf`, SHA-256
  `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd`.
- [Vishay WSL](https://www.vishay.com/docs/30100/wsl.pdf) covers WSL25125L000FEA, WSL2512R0100FEA, WSL2512R0200FEA, WSL2512R0300FEA, WSL2512R0500FEA and WSL2512R0700FEA.
  30100, 20-Nov-2026, 5 pages. Supplied `inputs/doc/vishay-wsl.pdf`,
  cache stamp 2026-12-24T13:09:40.126932Z, SHA-256
  `3edc90430580e47b09c77c70b47ac1afd876971e89b4783d243661e8ff6a1300`.
- Exclusion check only. [Vishay WSL....E source register](README.md#exact-additions-in-210),
  20033, 28-Feb-2018, 3 pages. Supplied `inputs/doc/vishay-wsle.pdf`,
  cache stamp 2026-12-24T11:54:46.617710Z, SHA-256
  `2622afcd461e19c1ed9b16e23abb90bc14f58839a5b5a195b714f2175bd69483`.
  Pages 1–2 cover the extended series (WSL2512E starts at 0.5 ohm,
  EOL Feb 2018). The EA in FEA is packaging. No 20033 dimensions apply.

Both supplied copies entered this project on 2026-12-26 UTC. Local hashes
match the adjacent `.pdf.source.json` records. URLs identify the upstream
sources recorded there. No live retrieval or authentication. Private reading
only, redistribution rights unestablished and LIBRARY.md §2 condition 3 applies.

## Electrical selection

| MPN | Resistance | Tolerance | P70 voltage screen | Land group |
|---|---:|---:|---:|---|
| CRCW2512100KFKEG | 100kohm | 1% | 314642mV | CRCW |
| CRCW251210K0FKEG | 10kohm | 1% | 99498mV | CRCW |
| CRCW2512121RFKEG | 121ohm | 1% | 10944mV | CRCW |
| CRCW2512150RFKEG | 150ohm | 1% | 12186mV | CRCW |
| CRCW2512196KFKEG | 196kohm | 1% | 440499mV | CRCW |
| CRCW25121K20JNEG | 1.2kohm | 5% | 33763mV | CRCW |
| CRCW251230R1FKEG | 30.1ohm | 1% | 5458mV | CRCW |
| CRCW251249R9FKEG | 49.9ohm | 1% | 7028mV | CRCW |
| CRCW251261R9FKEG | 61.9ohm | 1% | 7828mV | CRCW |
| CRCW251266R5FKEG | 66.5ohm | 1% | 8113mV | CRCW |
| CRCW251275K0FKEG | 75kohm | 1% | 272488mV | CRCW |
| WSL25125L000FEA | 5mohm | 1% | 70356uV | WSL low |
| WSL2512R0100FEA | 10mohm | 1% | 99498uV | WSL high |
| WSL2512R0200FEA | 20mohm | 1% | 140712uV | WSL high |
| WSL2512R0300FEA | 30mohm | 1% | 172336uV | WSL high |
| WSL2512R0500FEA | 50mohm | 1% | 222485uV | WSL high |
| WSL2512R0700FEA | 70mohm | 1% | 263248uV | WSL high |

**CRCW.** 20035 pp. 1–3. R is decimal, K scales by 1000. FK selects
±1%, ±100 ppm/K (E24 or E96). JN selects ±5%, ±200 ppm/K (E24),
so 1K20JNEG is 1200 ohms at 5%. EG = E67, lead-free, 2000 pieces,
12 mm blister tape, 8 mm pitch, 180 mm reel. The generated ED alternates
are different order codes. No generated row or source identity is changed.
The 2512 line gives 1 W at 70 °C and 500 V AC RMS/DC. Page 2's separate
standard/extended table covers only 0402 through 0805. Keep film at or
below 155 °C, derate linearly from 70 to 155 °C (p. 6). Check both
power and voltage (p. 8), including insulation separately (p. 1).

**WSL.** 30100 pp. 1–3. Below 10 milliohms use L for milliohms,
otherwise R is decimal in ohms. F = ±1%, EA = lead-free tape/reel,
2000 pieces on 178 mm reel. All six are in the 1 W P70 range. The extra
value derating starts above 0.1 ohm. Component TCR including terminals
is ±110 ppm/°C for 5 milliohms and ±75 for the five higher values.
Derate from 70 to 170 °C. Working voltage follows sqrt(P × R).

**Engineering screen.** With initial Rmin = Rnom × (1 − tolerance),
use sqrt(1 W × Rmin), also capped at 500 V for CRCW. Round down to mV
(CRCW) or µV (WSL). The test checks the floor with integer arithmetic.
These are derived limits at P70. D001 sees individual net annotations and
can flag common-mode voltage. It cannot check the differential drop,
actual current, pulse energy, hot resistance, ageing or PCB heat flow.
Recalculate under load at the actual temperature and resistance extremes.

## Geometry in mm

Top view, +y down, local A/1 left, B/2 right. Both terminals are required,
nonpolar. Rectangular top copper with the normal paste and mask projection.
No holes or pin-1 mark. The origin is the body centre. With pad length a
along x, width b along y and inner gap g, x = ±(a + g)/2 and y = 0.

| Group | Source row | a × b | g | abs(x) | Derived courtyard |
|---|---|---|---|---|---|
| CRCW | 20035 p. 11, reflow Y × X, G, Z = 7.65 | 1.45 × 3.50 | 4.75 | 3.10 | 8.15 × 4.00 |
| WSL low | 30100 p. 2, 0.005–0.0069 ohm, a × b, l | 2.11 × 3.68 | 3.18 | 2.645 | 7.90 × 4.18 |
| WSL high | 30100 p. 2, 0.007–0.5 ohm, a × b, l | 1.65 × 3.68 | 4.06 | 2.855 | 7.86 × 4.18 |

CRCW uses reflow. Existing RESC_2512 has 1.225 × 3.35 at ±2.9875.
Review trace ends, mask and stencil when changing footprints. WSL T is
1.19 ±0.254 low and 0.762 ±0.254 high. Put the two sense taps at the
inner edges as drawn on p. 2. Route separately from force current on the
board. Each tap shares its terminal's electrical node. Validate the copper
section, sense error and thermal path for the intended current.

Courtyard adds 0.25 per edge to the copper envelope. STEP uses the
nominal plan and upper height from the same rows. CRCW is 6.3 × 3.15 ×
0.70 (H = 0.6 ±0.10). Both WSL groups are 6.35 × 3.18 × 0.889
(H = 0.635 ±0.254). The existing generic 0.60-high body misses the CRCW
upper height. These boxes include terminations without modelling their shape.
