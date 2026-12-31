# TE Connectivity YR1B axial precision resistors

These 85 complete ammo-pack orders have interchangeable leads. CoHDL assigns
A to pad 1 on the left and B to pad 2 on the right, seen from above.
The horizontal land needs a controlled forming operation. Specify and
qualify it with the assembler before using this candidate in a design.

## Order evidence

TE's linked number pages below give the exact order codes and values.
The older catalogue lists each pair in both directions. The final column
gives the PDF page for the alphabetic entry followed by the reverse lookup.
The source string for R11200 lacks the trailing CC on
TE number 1622795-5, so it has no entry.

- [TE Type R, 1773265](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=1773265&DocType=Data+Sheet&PartCntxt=1622796-1), issued 04-05 as printed,
  two pages. TE links the file as ENG_DS_1773265_B.pdf. Page 1 gives the
  YR1 electrical data, derating and R1 dimensions. Page 2 covers cutting,
  forming, packing and code construction. The sheet gives no formed pitch.
- The [reading copy](https://atta.szlcsc.com/upload/public/pdf/source/231023/ENG_DS_1773265_B.pdf-6dd905e6cda141a1ba518997c90e5de3.pdf) is 69,552 bytes, SHA-256
  `506903cf1d7b26e529acc10d2a0adf4895f599b6fa656feee480a7ac6d40e2e4`.
  It agrees in issue and relevant data with TE's online document. The
  first two pages of the [three-page cross-check](https://xonstorage.z8.web.core.windows.net/pdf/teconnectivity_yr1b110rcc_apr22_xonlink.pdf) matched both
  its extracted text and rendered pixels at 154 dpi. SHA-256 of that
  second file is `54d9d740c0443d45e154f6ca35ec7ccbd9d43fff4fdb1299893093fe81073344`.
- [Tyco resistor catalogue 1773442-9](https://www.acomee.com.mx/catalogos/catalogost/TYCO-ELECTRONICS%20PASSIVE%20COMPONENTS%20RESISTOR%20CATALOGUE.pdf), 06-06, 340 pages,
  SHA-256 `90b9baf4a0b0c6402314b36758f81f27d18e9482b0a3086c18cfef02088ab8d5`.
  See p. 21 for the series, p. 254 for E96, p. 257 for packing and the
  order index below. Use the TE pages for current identities.
- [Customer drawing C-1622795](https://www.y-ic.es/datasheet/8e/5332215.pdf), BA, 14 Sep 2010,
  one sheet, SHA-256 `7b5691d73cd387237241c2deedfb1c7a10f50a9c5aaefe6dc3e65b488ddc852a`.
  This example marks 25 mm minimum on each side. The two-place diameter
  callout 0.60 has no numerical two-place tolerance. Verify the actual
  drawing and lead stock for the order in hand. Seven different drawing
  numbers occur across the family.

Reviewed 2026-12-28 UTC. Direct binary retrieval from TE returned HTTP 403.
The hashes identify off-site reading copies only. See docs/README.md for
the source review and LIBRARY.md §2 condition 3. No third-party CAD used.

## Electrical limits

Use 250 mW at 70 °C and the 250 V limiting element voltage. Derate above
70 °C toward zero at 155 °C. The operating range starts at −65 °C. The
500 V overload and insulation test ratings do not permit continuous
500 V operation. All entries have ±0.1% initial tolerance and ±15 ppm/K
temperature coefficient.

For nominal resistance in milliohms, the declared limit in millivolts is
`min(250000, floor(sqrt(250 × R)))`. The low-R column repeats this at
0.999 × R for initial tolerance alone. D001 checks individual marked
net voltages using the nominal column. Independently check the actual
voltage across the resistor, ambient and self-heating, drift, overloads,
pulse energy, mounting, creepage and clearance.

## Local horizontal form FP_TE_YR1B_H1524

All dimensions below are mm. TE specifies L = 6.3 ±0.3, D = 2.3 ±0.2
and nominal wire diameter 0.60. The remaining limits are local process
requirements. Gauge the finished part, including coating, welds, transitions,
plating and burrs. A lot outside this window needs a fresh fit check.

- Support the body side and form both legs off board. Use round wire
  d = 0.55–0.70. Take the inner radius r = 1.10–1.20. A 90° bend then
  has centre-line radius R = r + d/2 = 1.375–1.55. Require at least 1.40
  straight after the last seal, weld or transition before each bend.
  This local screen uses twice the largest wire diameter. For background
  see [NASA-STD-8739.3 with Change 2](https://nepp.nasa.gov/docuploads/06AA01BA-FC7E-4094-AE829CE371A7B05D/NASA-STD-8739.3.pdf), Dec 1997,
  printed 8-2, PDF p. 40 of 84, SHA-256
  `514b961cd6a0fbe1eec5a7b6191a1096466a2e80cc6f59eeb24e1643590a8171`.
  This historical reference confers no process qualification.
- Centre the body to ±0.10 longitudinally between the nominal hole centres
  at x = ±7.62. Each vertical leg must be within 0.05 radially of its
  nominal centre through the board, including tilt. Allow at most 0.10
  for transition beyond the dimensioned end. For pitch P the projected
  end-to-leg distance h is (P−L)/2 ±0.15, here 4.17–4.77. The limiting
  free straight is h(min) − R(max) − 0.10. It is 2.52 at 15.24 pitch,
  1.25 at 12.70 and −0.02 at 10.16. Only the first meets this screen.
- Keep the lead axis H = 2.25 ±0.10 above the mounting face. The final
  vertical straight before the face is at least 0.60. Require the full
  body and caps within 1.30 radially of the axis, giving at least 0.85
  lift and a top height at most 3.65. With board thickness up to 1.70
  and 1.00–1.50 of tail, budget per end at least
  `h + H + (π/2 − 2) × R + board + tail`, up to 9.730 before process
  allowances. Check both usable lengths after de-taping.
- Specify a finished plated bore of 1.10 ±0.05, with radial centre error
  ≤0.05. Worst radial play after both error budgets is
  (1.05−0.70)/2 − 0.05 − 0.05 = 0.075. A 0.90 bore with the same budgets
  gives −0.025. Agree the drill compensation with the fabricator. Require
  pre-plate drill ≤1.25 and drill-to-land offset ≤0.05. With pad diameter
  2.20 ±0.05, the resulting minimum ring is 0.40.
- The centred courtyard is 19.24 × 5.00. Reserve both faces for solder and
  tails. Check hold-down, fill, thermal conditions and inspection access.
  The footprint carries no installed STEP pending a qualified form.

## Order register

| CERN ID | TE number | Order | mΩ | Initial tolerance | TCR magnitude (ppm/K) | Nominal limit (mV) | Low-R screen (mV) | Index pages |
|---|---|---|---:|---:|---:|---:|---:|---|
| R11137 | [1622796-1](https://www.te.com/en/product-1622796-1.html) | `YR1B100KCC` | 100000000 | 0.1% | 15 | 158113 | 158034 | 297/310 |
| R11138 | [1622796-2](https://www.te.com/en/product-1622796-2.html) | `YR1B100RCC` | 100000 | 0.1% | 15 | 5000 | 4997 | 297/310 |
| R11139 | [5-1676915-1](https://www.te.com/en/product-5-1676915-1.html) | `YR1B105KCC` | 105000000 | 0.1% | 15 | 162018 | 161937 | 297/335 |
| R11140 | [1622796-5](https://www.te.com/en/product-1622796-5.html) | `YR1B10K2CC` | 10200000 | 0.1% | 15 | 50497 | 50472 | 297/310 |
| R11141 | [5-1676915-4](https://www.te.com/en/product-5-1676915-4.html) | `YR1B10K5CC` | 10500000 | 0.1% | 15 | 51234 | 51209 | 297/335 |
| R11142 | [5-1676915-5](https://www.te.com/en/product-5-1676915-5.html) | `YR1B10K7CC` | 10700000 | 0.1% | 15 | 51720 | 51694 | 297/335 |
| R11143 | [1622796-6](https://www.te.com/en/product-1622796-6.html) | `YR1B10KCC` | 10000000 | 0.1% | 15 | 50000 | 49974 | 297/310 |
| R11144 | [1879026-4](https://www.te.com/en/product-1879026-4.html) | `YR1B10RCC` | 10000 | 0.1% | 15 | 1581 | 1580 | 297/323 |
| R11145 | [6-1676915-4](https://www.te.com/en/product-6-1676915-4.html) | `YR1B11K8CC` | 11800000 | 0.1% | 15 | 54313 | 54286 | 297/336 |
| R11146 | [4-1622796-3](https://www.te.com/en/product-4-1622796-3.html) | `YR1B121KCC` | 121000000 | 0.1% | 15 | 173925 | 173838 | 297/333 |
| R11147 | [1622796-8](https://www.te.com/en/product-1622796-8.html) | `YR1B12K1CC` | 12100000 | 0.1% | 15 | 55000 | 54972 | 297/310 |
| R11148 | [1879026-9](https://www.te.com/en/product-1879026-9.html) | `YR1B12R1CC` | 12100 | 0.1% | 15 | 1739 | 1738 | 297/323 |
| R11149 | [1-1879026-0](https://www.te.com/en/product-1-1879026-0.html) | `YR1B12R4CC` | 12400 | 0.1% | 15 | 1760 | 1759 | 297/328 |
| R11150 | [4-1622796-8](https://www.te.com/en/product-4-1622796-8.html) | `YR1B13K3CC` | 13300000 | 0.1% | 15 | 57662 | 57633 | 297/333 |
| R11151 | [7-1676915-8](https://www.te.com/en/product-7-1676915-8.html) | `YR1B13K7CC` | 13700000 | 0.1% | 15 | 58523 | 58494 | 297/337 |
| R11152 | [7-1676915-9](https://www.te.com/en/product-7-1676915-9.html) | `YR1B13KCC` | 13000000 | 0.1% | 15 | 57008 | 56980 | 297/337 |
| R11153 | [6-1622796-0](https://www.te.com/en/product-6-1622796-0.html) | `YR1B14KCC` | 14000000 | 0.1% | 15 | 59160 | 59131 | 297/336 |
| R11154 | [1-1879026-7](https://www.te.com/en/product-1-1879026-7.html) | `YR1B14R7CC` | 14700 | 0.1% | 15 | 1917 | 1916 | 297/328 |
| R11155 | [6-1622796-2](https://www.te.com/en/product-6-1622796-2.html) | `YR1B150RCC` | 150000 | 0.1% | 15 | 6123 | 6120 | 297/336 |
| R11156 | [6-1622796-5](https://www.te.com/en/product-6-1622796-5.html) | `YR1B158KCC` | 158000000 | 0.1% | 15 | 198746 | 198646 | 297/336 |
| R11157 | [1-1622796-0](https://www.te.com/en/product-1-1622796-0.html) | `YR1B15KCC` | 15000000 | 0.1% | 15 | 61237 | 61206 | 297/324 |
| R11158 | [6-1622796-9](https://www.te.com/en/product-6-1622796-9.html) | `YR1B162KCC` | 162000000 | 0.1% | 15 | 201246 | 201145 | 297/336 |
| R11159 | [7-1622796-3](https://www.te.com/en/product-7-1622796-3.html) | `YR1B169KCC` | 169000000 | 0.1% | 15 | 205548 | 205445 | 297/337 |
| R11160 | [7-1622796-5](https://www.te.com/en/product-7-1622796-5.html) | `YR1B16K5CC` | 16500000 | 0.1% | 15 | 64226 | 64194 | 297/337 |
| R11161 | [2-1879026-2](https://www.te.com/en/product-2-1879026-2.html) | `YR1B16R2CC` | 16200 | 0.1% | 15 | 2012 | 2011 | 297/331 |
| R11162 | [8-1622796-7](https://www.te.com/en/product-8-1622796-7.html) | `YR1B18K2CC` | 18200000 | 0.1% | 15 | 67453 | 67419 | 297/338 |
| R11163 | [2-1879026-9](https://www.te.com/en/product-2-1879026-9.html) | `YR1B19R1CC` | 19100 | 0.1% | 15 | 2185 | 2184 | 297/331 |
| R11164 | [1676913-8](https://www.te.com/en/product-1676913-8.html) | `YR1B1K21CC` | 1210000 | 0.1% | 15 | 17392 | 17383 | 297/322 |
| R11165 | [2-1676913-0](https://www.te.com/en/product-2-1676913-0.html) | `YR1B1K69CC` | 1690000 | 0.1% | 15 | 20554 | 20544 | 297/331 |
| R11166 | [2-1676913-2](https://www.te.com/en/product-2-1676913-2.html) | `YR1B1K78CC` | 1780000 | 0.1% | 15 | 21095 | 21084 | 297/331 |
| R11167 | [1-1622796-5](https://www.te.com/en/product-1-1622796-5.html) | `YR1B200KCC` | 200000000 | 0.1% | 15 | 223606 | 223494 | 297/324 |
| R11168 | [1-1622796-6](https://www.te.com/en/product-1-1622796-6.html) | `YR1B200RCC` | 200000 | 0.1% | 15 | 7071 | 7067 | 297/324 |
| R11169 | [3-1676913-0](https://www.te.com/en/product-3-1676913-0.html) | `YR1B20KCC` | 20000000 | 0.1% | 15 | 70710 | 70675 | 297/332 |
| R11170 | [3-1879026-2](https://www.te.com/en/product-3-1879026-2.html) | `YR1B20RCC` | 20000 | 0.1% | 15 | 2236 | 2234 | 297/333 |
| R11171 | [1-1622796-7](https://www.te.com/en/product-1-1622796-7.html) | `YR1B210KCC` | 210000000 | 0.1% | 15 | 229128 | 229014 | 297/324 |
| R11172 | [3-1676913-4](https://www.te.com/en/product-3-1676913-4.html) | `YR1B21K5CC` | 21500000 | 0.1% | 15 | 73314 | 73277 | 298/332 |
| R11173 | [3-1676913-7](https://www.te.com/en/product-3-1676913-7.html) | `YR1B221RCC` | 221000 | 0.1% | 15 | 7433 | 7429 | 298/332 |
| R11174 | [4-1676913-0](https://www.te.com/en/product-4-1676913-0.html) | `YR1B22K1CC` | 22100000 | 0.1% | 15 | 74330 | 74293 | 298/334 |
| R11175 | [4-1676913-7](https://www.te.com/en/product-4-1676913-7.html) | `YR1B23K7CC` | 23700000 | 0.1% | 15 | 76974 | 76935 | 298/334 |
| R11176 | [5-1622796-1](https://www.te.com/en/product-5-1622796-1.html) | `YR1B249KCC` | 249000000 | 0.1% | 15 | 249499 | 249374 | 298/334 |
| R11177 | [4-1879026-7](https://www.te.com/en/product-4-1879026-7.html) | `YR1B280KCC` | 280000000 | 0.1% | 15 | 250000 | 250000 | 298/334 |
| R11178 | [6-1676913-1](https://www.te.com/en/product-6-1676913-1.html) | `YR1B280RCC` | 280000 | 0.1% | 15 | 8366 | 8362 | 298/336 |
| R11179 | [6-1676913-4](https://www.te.com/en/product-6-1676913-4.html) | `YR1B28KCC` | 28000000 | 0.1% | 15 | 83666 | 83624 | 298/336 |
| R11180 | [7-1676913-9](https://www.te.com/en/product-7-1676913-9.html) | `YR1B2K0CC` | 2000000 | 0.1% | 15 | 22360 | 22349 | 298/337 |
| R11181 | [7-1676913-3](https://www.te.com/en/product-7-1676913-3.html) | `YR1B2K49CC` | 2490000 | 0.1% | 15 | 24949 | 24937 | 298/337 |
| R11182 | [5-1622796-2](https://www.te.com/en/product-5-1622796-2.html) | `YR1B2K74CC` | 2740000 | 0.1% | 15 | 26172 | 26159 | 298/334 |
| R11183 | [2-1622796-2](https://www.te.com/en/product-2-1622796-2.html) | `YR1B30K1CC` | 30100000 | 0.1% | 15 | 86746 | 86703 | 298/328 |
| R11184 | [8-1676913-5](https://www.te.com/en/product-8-1676913-5.html) | `YR1B31K6CC` | 31600000 | 0.1% | 15 | 88881 | 88837 | 298/338 |
| R11185 | [8-1676913-6](https://www.te.com/en/product-8-1676913-6.html) | `YR1B324RCC` | 324000 | 0.1% | 15 | 9000 | 8995 | 298/338 |
| R11186 | [2-1622796-3](https://www.te.com/en/product-2-1622796-3.html) | `YR1B332RCC` | 332000 | 0.1% | 15 | 9110 | 9105 | 298/328 |
| R11187 | [1676914-6](https://www.te.com/en/product-1676914-6.html) | `YR1B36K5CC` | 36500000 | 0.1% | 15 | 95524 | 95477 | 298/322 |
| R11188 | [1-1676914-1](https://www.te.com/en/product-1-1676914-1.html) | `YR1B392KCC` | 392000000 | 0.1% | 15 | 250000 | 250000 | 298/328 |
| R11189 | [1-1676914-2](https://www.te.com/en/product-1-1676914-2.html) | `YR1B392RCC` | 392000 | 0.1% | 15 | 9899 | 9894 | 298/328 |
| R11190 | [1622795-3](https://www.te.com/en/product-1622795-3.html) | `YR1B3K01CC` | 3010000 | 0.1% | 15 | 27431 | 27418 | 298/310 |
| R11191 | [5-1622796-6](https://www.te.com/en/product-5-1622796-6.html) | `YR1B3K32CC` | 3320000 | 0.1% | 15 | 28809 | 28795 | 298/334 |
| R11192 | [1-1676914-9](https://www.te.com/en/product-1-1676914-9.html) | `YR1B3K57CC` | 3570000 | 0.1% | 15 | 29874 | 29859 | 298/328 |
| R11193 | [2-1676914-0](https://www.te.com/en/product-2-1676914-0.html) | `YR1B3K65CC` | 3650000 | 0.1% | 15 | 30207 | 30192 | 298/331 |
| R11194 | [2-1676914-1](https://www.te.com/en/product-2-1676914-1.html) | `YR1B3K74CC` | 3740000 | 0.1% | 15 | 30577 | 30562 | 298/331 |
| R11195 | [2-1676914-4](https://www.te.com/en/product-2-1676914-4.html) | `YR1B402RCC` | 402000 | 0.1% | 15 | 10024 | 10019 | 298/331 |
| R11196 | [3-1676914-7](https://www.te.com/en/product-3-1676914-7.html) | `YR1B47K5CC` | 47500000 | 0.1% | 15 | 108972 | 108917 | 298/333 |
| R11197 | [3-1676914-9](https://www.te.com/en/product-3-1676914-9.html) | `YR1B48K7CC` | 48700000 | 0.1% | 15 | 110340 | 110285 | 298/333 |
| R11198 | [8-1879026-9](https://www.te.com/en/product-8-1879026-9.html) | `YR1B499KCC` | 499000000 | 0.1% | 15 | 250000 | 250000 | 298/338 |
| R11199 | [4-1676914-0](https://www.te.com/en/product-4-1676914-0.html) | `YR1B499RCC` | 499000 | 0.1% | 15 | 11169 | 11163 | 298/334 |
| R11201 | [4-1676914-4](https://www.te.com/en/product-4-1676914-4.html) | `YR1B4K32CC` | 4320000 | 0.1% | 15 | 32863 | 32846 | 298/334 |
| R11202 | [4-1676914-5](https://www.te.com/en/product-4-1676914-5.html) | `YR1B4K42CC` | 4420000 | 0.1% | 15 | 33241 | 33224 | 298/334 |
| R11203 | [4-1676914-7](https://www.te.com/en/product-4-1676914-7.html) | `YR1B4K87CC` | 4870000 | 0.1% | 15 | 34892 | 34875 | 298/334 |
| R11204 | [4-1676914-8](https://www.te.com/en/product-4-1676914-8.html) | `YR1B4K99CC` | 4990000 | 0.1% | 15 | 35319 | 35302 | 298/334 |
| R11205 | [5-1676914-0](https://www.te.com/en/product-5-1676914-0.html) | `YR1B511RCC` | 511000 | 0.1% | 15 | 11302 | 11297 | 298/335 |
| R11206 | [6-1676914-2](https://www.te.com/en/product-6-1676914-2.html) | `YR1B56K2CC` | 56200000 | 0.1% | 15 | 118532 | 118473 | 298/336 |
| R11207 | [3-1622796-2](https://www.te.com/en/product-3-1622796-2.html) | `YR1B5K11CC` | 5110000 | 0.1% | 15 | 35742 | 35724 | 298/331 |
| R11208 | [6-1676914-9](https://www.te.com/en/product-6-1676914-9.html) | `YR1B5K23CC` | 5230000 | 0.1% | 15 | 36159 | 36141 | 298/336 |
| R11209 | [7-1676914-1](https://www.te.com/en/product-7-1676914-1.html) | `YR1B5K9CC` | 5900000 | 0.1% | 15 | 38405 | 38386 | 298/337 |
| R11210 | [1-1879027-0](https://www.te.com/en/product-1-1879027-0.html) | `YR1B60R4CC` | 60400 | 0.1% | 15 | 3885 | 3883 | 298/328 |
| R11211 | [1-1879027-2](https://www.te.com/en/product-1-1879027-2.html) | `YR1B63R4CC` | 63400 | 0.1% | 15 | 3981 | 3979 | 298/328 |
| R11212 | [8-1676914-3](https://www.te.com/en/product-8-1676914-3.html) | `YR1B66K5CC` | 66500000 | 0.1% | 15 | 128937 | 128873 | 298/338 |
| R11213 | [9-1676914-0](https://www.te.com/en/product-9-1676914-0.html) | `YR1B66R5CC` | 66500 | 0.1% | 15 | 4077 | 4075 | 298/338 |
| R11214 | [8-1676914-5](https://www.te.com/en/product-8-1676914-5.html) | `YR1B681RCC` | 681000 | 0.1% | 15 | 13047 | 13041 | 298/338 |
| R11215 | [8-1676914-6](https://www.te.com/en/product-8-1676914-6.html) | `YR1B68R1CC` | 68100 | 0.1% | 15 | 4126 | 4124 | 298/338 |
| R11216 | [8-1676914-8](https://www.te.com/en/product-8-1676914-8.html) | `YR1B69K8CC` | 69800000 | 0.1% | 15 | 132098 | 132032 | 298/338 |
| R11217 | [3-1622796-7](https://www.te.com/en/product-3-1622796-7.html) | `YR1B6K19CC` | 6190000 | 0.1% | 15 | 39338 | 39318 | 298/331 |
| R11218 | [4-1622796-4](https://www.te.com/en/product-4-1622796-4.html) | `YR1B71K5CC` | 71500000 | 0.1% | 15 | 133697 | 133630 | 298/333 |
| R11219 | [1-1676915-0](https://www.te.com/en/product-1-1676915-0.html) | `YR1B750RCC` | 750000 | 0.1% | 15 | 13693 | 13686 | 298/328 |
| R11220 | [1-1676915-1](https://www.te.com/en/product-1-1676915-1.html) | `YR1B75KCC` | 75000000 | 0.1% | 15 | 136930 | 136862 | 298/328 |
| R11221 | [2-1676915-3](https://www.te.com/en/product-2-1676915-3.html) | `YR1B825KCC` | 825000000 | 0.1% | 15 | 250000 | 250000 | 298/331 |
| R11222 | [2-1676915-6](https://www.te.com/en/product-2-1676915-6.html) | `YR1B84K5CC` | 84500000 | 0.1% | 15 | 145344 | 145271 | 298/331 |
