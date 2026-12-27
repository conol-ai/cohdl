# STMicroelectronics SM6T in SMB

DS0684 Rev 15, April 2026, 12 pages. The offline copy
`inputs/phase2/doc/st-sm6ta.pdf` matches the SHA-256 in
`st-sm6ta.pdf.source.json`, which records retrieval on 2026-12-24 UTC from
<https://www.st.com/resource/en/datasheet/sm6t12a.pdf>.
SHA-256 `32ee1ff8300e6eb51e1a48fbabd9e6e5988ddb66a182e1b295f8fa4f835b4e6e`.
No redistribution rights established. Only the evidence is included.

## Ordering and limits

Page 10 Tables 5 and 6 specify the exact codes, SMB tape and reel (2500),
A unidirectional and CA bidirectional. Page 7 Figs. 15 and 16 show the K
bar on A only. Neither the marking nor the direction in the pocket defines
a new order. See the source manifest for connections.

Page 3 Table 2, ambient 25 C unless indicated. The suffix follows nominal
breakdown. The voltage field uses the lower VRM. Leakage is measured at VRM.
Each waveform (us) has its own maximum clamp, pulse current and dynamic
resistance. Use the row-specific leakage even where it exceeds the cover
summary. The SM6T56CA row has a dash in the agency column.

| MPN | Mark | VRM V | VBR min/typ/max V | IBR mA | IRM max uA 25/85 C | VCL V / IPP A / RD ohm 10/1000 | VCL V / IPP A / RD ohm 8/20 | alpha T (1e-4/K) |
|---|---|---|---|---|---|---|---|---|
| SM6T10A | DP | 8.55 | 9.5/10.0/10.5 | 1 | 20/50 | 14.5 / 41 / 0.098 | 18.6 / 215 / 0.038 | 7.3 |
| SM6T12A | DT | 10.2 | 11.4/12/12.6 | 1 | 0.2/1 | 16.7 / 36 / 0.114 | 21.7 / 184 / 0.049 | 7.8 |
| SM6T15CA | LX | 12.8 | 14.3/15/15.8 | 1 | 0.2/1 | 21.2 / 28 / 0.193 | 27.2 / 147 / 0.078 | 8.4 |
| SM6T22CA | MK | 18.8 | 20.9/22/23.1 | 1 | 0.2/1 | 30.6 / 20 / 0.375 | 39.3 / 102 / 0.159 | 9.2 |
| SM6T24CA | MM | 20.5 | 22.8/24/25.2 | 1 | 0.2/1 | 33.2 / 18 / 0.444 | 42.8 / 93 / 0.189 | 9.4 |
| SM6T30CA | MR | 25.6 | 28.5/30/31.5 | 1 | 0.2/1 | 41.5 / 14.5 / 0.690 | 53.5 / 75 / 0.293 | 9.7 |
| SM6T33CA | MT | 28.2 | 31.4/33/34.7 | 1 | 0.2/1 | 45.7 / 13.1 / 0.840 | 59.0 / 68 / 0.357 | 9.8 |
| SM6T39CA | MX | 33.3 | 37.1/39/41.0 | 1 | 0.2/1 | 53.9 / 11.1 / 1.16 | 69.7 / 57 / 0.504 | 10.0 |
| SM6T56CA | NL | 47.6 | 53.2/56/58.8 | 1 | 0.2/1 | 76.6 / 7.8 / 2.28 | 100 / 40 / 1.030 | 10.0 |
| SM6T68A | FQ | 58.1 | 64.6/68/71.4 | 1 | 0.2/1 | 92 / 6.5 / 3.17 | 121 / 33 / 1.503 | 10.4 |
| SM6T68CA | NQ | 58.1 | 64.6/68/71.4 | 1 | 0.2/1 | 92 / 6.5 / 3.17 | 121 / 33 / 1.503 | 10.4 |
| SM6T6V8CA | LE | 5.80 | 6.45/6.8/7.14 | 10 | 20/50 | 10.5 / 57 / 0.059 | 14.4 / 275 / 0.027 | 5.7 |

Pages 1, 2 and 4 (Figs. 3 and 4) give 600 W peak for 10/1000 us at
initial Tj = 25 C, declining to 350 W at 150 C. Check pulse duration and
initial junction temperature separately. Page 3 notes 1 and 3 scale VBR
and VCL by 1 + alpha T times (Tj - 25 C). Note 5 covers surge capability
in both directions even on A. Its forward path still conducts as a diode.

## Land decision in mm

Page 6 Fig. 13 and Table 3 give SMB E 5.10..5.60, D 3.30..3.95,
b 1.95..2.20 and L 0.75..1.50. Use p. 7 Fig. 14 as drawn, with
1.62 by 2.07 pads, gap 2.60 and span 5.84. The library SMB pattern uses
2.10 by 2.26 with gap 2.74. Neither the outline class nor the series
power implies the same solder pattern. Centred on the body, the toe margin
at E max is 0.12. At E min and L max the heel reaches 1.05 from centre,
0.25 inside the pad edge. At b max a lead can overhang each side by
0.065. Preserve the recommendation and review these limits with assembly.
The 7.20 by 5.00 courtyard covers copper and maximum body.

The end view separates the moulding height A1 (1.90..2.45) from the
gap A2 (0.05..0.20) to the bottom of the lead. The model uses the
conservative stacked limit of 2.65 above the seating plane.
