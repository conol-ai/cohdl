# KEMET KO-CAP polymer tantalum capacitors

T2076_T52X-530, 2026-12-03, 50 pages. The supplied reading copy
`inputs/phase2/doc/kem-t520.pdf` is 5,266,656 bytes, SHA-256
`3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac`.
Its adjacent `kem-t520.pdf.source.json` (SHA-256
`4030e425c0ab5b7659971cbaece5a85ea8d61938621610b93f422947ce40d3ec`)
records <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf>
as both requested and final URL on 2026-12-24 UTC. The byte count, digest,
page count and rendered revision agree. Verification was offline, with no
independent download or established right to redistribute the PDF.

## Ordering and limits

Page 3 gives tantalum class T, series 520 or 527, the case letter, capacitance
in pF (two digits and a decimal exponent), M for ±20%, rated VDC, A for
failure rate/design N/A and T for 100% matte tin. Table 1 note (3) admits T
at that position in each listed T520 row. The T527I row prints T explicitly.
E encodes maximum leakage of 0.1 CV in µA (µF and V), followed by ESR in mΩ.
Blank packaging suffix selects the 7-inch reel. A caret on the A and I rows
excludes the large reel.

| CERN | Order code | Table 1 page | Case | µF | VDC | Category | Steady V | ESR mΩ | Leakage µA | DF % | Ripple mA RMS | Hours |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R02202 | T520A476M004ATE070 | 15 | A | 47 | 4 | 3 | 3.6 | 70 | 18.8 | 8* | 1309 | 2000 |
| R02203 | T520B107M006ATE015 | 19 | B | 100 | 6.3 | 3 | 5.67 | 15 | 63 | 8 | 2900 | 2000 |
| R02204 | T520B337M006ATE040 | 21 | B | 330 | 6.3 | 3 | 5.67 | 40 | 207.9 | 8 | 1800 | 2000 |
| R02205 | T520B337M006ATE070 | 21 | B | 330 | 6.3 | 3 | 5.67 | 70 | 207.9 | 8 | 1350 | 2000 |
| R02206 | T520B337M2R5ATE015 | 13 | B | 330 | 2.5 | 3 | 2.25 | 15 | 82.5 | 8 | 2900 | 2000 |
| R02212 | T520V226M020ATE045 | 28 | V | 22 | 20 | 4 | 16 | 45 | 44 | 10 | 2000 | 2000 |
| R02213 | T520V337M2R5ATE009 | 13 | V | 330 | 2.5 | 3 | 2.25 | 9 | 82.5 | 10 | 4600 | 2000 |
| R02214 | T520V337M2R5ATE025 | 13 | V | 330 | 2.5 | 3 | 2.25 | 25 | 82.5 | 10 | 2700 | 2000 |
| R02219 | T527I107M006ATE070 | 19 | I | 100 | 6.3 | 3 | 5.67 | 70 | 63 | 8* | 1195 | 1000 |

All rows specify maximum 105 °C, MSL 3 at reflow ≤260 °C. Hours are endurance.
At 25 °C the maxima are ESR at 100 kHz, DC leakage at five minutes and DF
at 120 Hz. Starred DF uses 0.5 Vrms and 1.5 V DC bias. Ripple limits are at
45 °C and 100 kHz. Above 45 through 85 °C and above 85 through 105 °C apply
respectively 0.7 and 0.25 for T520, 1 and 0.70 for T527 (p. 34). Check peak
voltage with bias and avoid reverse operation. These checks remain with the designer.

Page 32 allows rated operation and recommends steady-state derating for
reliability. The library sets D001's voltage_rating to 90% of rated_dc
(category 3) or 80% (category 4) through 105 °C. **R02212** is documented
for existing designs. The T520 12–48 V new-design warning (p. 2) applies
even though the blue type on p. 28 marks the adjacent E090 row only.

## Mechanical interpretation (mm)

Pages 9–10 and Table 1 establish the metric cases. F is terminal width and
S its length along the bottom, distinct from the land gap labelled S on p. 37.

| Series/case | Metric | L | W | H | F | S |
|---|---|---|---|---|---|---|
| T520 A | 3216-18 | 3.2±0.2 | 1.6±0.2 | 1.6±0.2 | 1.2±0.1 | 0.8±0.3 |
| T520 B | 3528-20 | 3.5±0.2 | 2.8±0.2 | 1.9±0.1 | 2.2±0.1 | 0.8±0.3 |
| T520 V | 7343-19 | 7.3±0.3 | 4.3±0.3 | 1.8±0.1 | 2.4±0.1 | 1.3±0.3 |
| T527 I | 3216-10 | 3.2±0.2 | 1.6±0.2 | 0.9±0.1 | 1.2±0.1 | 0.8±0.2 |

The shared p. 37 land table calls B and V 3528-21 and 7343-21. Use its
unique family/case rows for XY. The dimensions and ordering rows control
height. Page 9's wider B tolerance applies to M/N terminations and the
wider V tolerance to T521. Neither applies here. T520 terminals wrap
around the ends (pp. 9, 40). T527 I uses the I/S facedown drawing (pp. 10,
41). Pages 40–44 identify the stripe as positive. In top view rotate the
stripe to the left. Locally assign A/1 to the striped anode and B/2 to the
cathode. The bottom drawings supply symmetric distances only. Both y
coordinates are zero in the centred CoHDL frame (+y down).

## Reflow land choices

Use p. 37 Table 2 density B, rectangular copper L × W with centres at
±(S+L)/2. For I use p. 38 Table 2, with G 1.00–1.65, Z 3.25–3.80,
X 1.10–1.30 and Y 0.80–1.40. Select G=1.20, Y=1.20 and X=1.30 to cover
maximum terminal width and give 0.10 toe beyond maximum centred body
length per end. Then Z=G+2Y=3.60. The I courtyard is a library choice.
All four courtyards allow at least 0.25 beyond maximum body and copper
and extend in x for the anode dot (0.75 beyond copper including stroke).
Reference centres sit 1 mm above the courtyard. Use standard same-side
mask and paste openings and qualify stencil and assembly processes locally.

| Land | Pad x × y | Gap | Centre magnitude | Span | Table V1 × V2 | Library courtyard |
|---|---|---:|---:|---:|---|---|
| KEMET_T520A | 1.80 × 1.23 | 0.82 | 1.31 | 4.42 | 4.92 × 2.30 | 6.10 × 2.30 |
| KEMET_T520B | 1.80 × 2.23 | 1.12 | 1.46 | 4.72 | 5.22 × 3.50 | 6.40 × 3.50 |
| KEMET_T520V | 2.37 × 2.43 | 3.87 | 3.12 | 8.61 | 9.12 × 5.10 | 10.30 × 5.10 |
| KEMET_T527I | 1.20 × 1.30 | 1.20 | 1.20 | 3.60 | — | 5.20 × 2.30 |
