# Vishay Dale IHLP-2525CZ-01

[Vishay 34104](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf),
revision 01-Oct-2026, 7 PDF pages. Checked the rendered pp. 1–2 of
`inputs/phase3/doc/zvish-ihlp2525.pdf` (483,318 bytes). The original
record cites the adjacent `.source.json` for the [register](README.md)
URL on 2026-12-24. Local SHA-256
`85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e`.
Private copy under LIBRARY.md §2 condition 3. Redistribution rights
unconfirmed. No independent download, supply assertion or CAD input.

## Orders and limits

The full order codes and nominal values come from the CERN `Inductors SMD`
fields `Manufacturer Part Number` and `Value`. Page 2, Global Part Number,
illustrates IHLP / 2525CZ / EK / 1R0 / M / 01 for 1.0 µH. It does not
enumerate the orders below. All six use the listed ER tape and reel
option (2,000 pieces per 13-inch reel). EK carries 2,500 pieces per
13-inch reel. M means ±20% and 01 identifies the series. The CERN
10uH row pairs the value code `100` with 10 µH.

Page 1, Standard Electrical Specifications, gives the following values
at 25 °C ambient. L0 is measured at 100 kHz, 0.25 V and 0 A DC.

| Order code | L0 (µH) | DCR typ (mΩ) | DCR max (mΩ) | Heat DC typ (A) | Saturation DC typ (A) | SRF typ (MHz) |
|---|---:|---:|---:|---:|---:|---:|
| IHLP2525CZER1R0M01 | 1.0 | 9 | 10 | 11 | 22 | 55 |
| IHLP2525CZER1R5M01 | 1.5 | 14 | 15 | 9 | 18 | 40 |
| IHLP2525CZER3R3M01 | 3.3 | 28 | 30 | 6 | 13.5 | 30 |
| IHLP2525CZER4R7M01 | 4.7 | 37 | 40 | 5.5 | 10 | 25 |
| IHLP2525CZER6R8M01 | 6.8 | 54 | 60 | 4.5 | 8 | 21 |
| IHLP2525CZER100M01 | 10 | 102 | 105 | 3 | 7.0 | 16 |

Page 1 notes (1) and (2) define the heat current by about 40 °C rise
and the saturation current by about 20% loss of L0. Neither is a
guaranteed safe continuous current. Check board copper, losses, airflow
and ripple under load. Operating range −55 to +125 °C. Keep ambient
plus self-heating at or below 125 °C under worst-case conditions.
Apply the 75 V rating across the winding. CoHDL does not check
differential stress, heating or saturation.

## Excluded order

CERN R07637, `IHLP2525CZERR82M01`, gives `0.82uH`, `13A` and
`Resistance` = `6.7R`. Page 1 gives 6.7 mΩ typical and 8 mΩ maximum
at 25 °C. Reading the source literally gives 6.7 Ω, 1,000 times the
typical DCR. The inductance and heat current agree but cannot resolve
that discrepancy. Leave this order out pending clarification.

## Land and clearance

Page 1, Dimensions, Typical Pad Layout (Min.). The three inch callouts
0.325, 0.135, 0.135 give 8.255 mm span, 3.429 mm gap and 3.429 mm
transverse width. Each pad is (span − gap)/2 = 2.413 mm along x,
centred at ±(span + gap)/4 = ±2.921 mm. Use two undrilled rectangles
with standard mask and paste. Review stencil and fillets with the assembler.
The separate 1.27 ±0.30 by 3.18 ±0.3 mm terminal dimensions describe
the component. Top view, +y down, origin at midpoint. A/1 left, B/2
right are local labels for two required passive ends. No polarity or
pin-one mark appears on the drawing.

Page 1 metric plan gives 6.47 ±0.254 mm square before terminations
and 6.86 ±0.381 mm overall across them. Height is 3.0 mm maximum.
The local 9 × 7.5 mm courtyard clears the copper by 0.3725 mm at
each end and the maximum body by 0.388 mm on either side. Reference
at (0, −4.75) mm. With no usable external model supplied, generate
a nominal-plan clearance box at maximum height, seated at z = 0.
Check against the maximum plan for enclosure work.
