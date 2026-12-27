# Vishay Dale IHLP-2525CZ-01

IHLP2525CZER1R0M01, Vishay 34104, revision 01-Oct-2026, 7 PDF pages.
Read pp. 1–2 of `inputs/phase3/doc/zvish-ihlp2525.pdf` (483,318 bytes).
The adjacent `.source.json` records the [register](README.md) URL on
2026-12-24. Local SHA-256
`85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e`.
Private copy under LIBRARY.md §2 condition 3. Redistribution rights
unconfirmed. No independent download, supply assertion or CAD input.

## Order and limits

Page 2 prints IHLP / 2525CZ / EK / 1R0 / M / 01 as the example.
Use the listed ER option (2,000 per 13-inch reel) in the package
field. Keep the 1.0 µH value, ±20% tolerance and 01 series.

Page 1, Standard Electrical Specifications, 1.0 µH row and notes.
L0 at 100 kHz, 0.25 V and zero DC. DCR at 25 °C is 9 mΩ typical,
10 mΩ maximum. Typical SRF is 55 MHz. At 25 °C ambient, typical
DC for about 40 °C temperature rise is 11 A. Typical DC for about
20% loss of L0 is 22 A. Neither is a guaranteed safe continuous
current. Check board copper, losses, airflow and ripple under load.
Operating range −55 to +125 °C, including self-heating. Apply the
75 V rating across the winding. CoHDL does not check differential
stress, heating or saturation.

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
