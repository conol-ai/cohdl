# Murata NCP15 series evidence record

- Library coverage: `Thermistor_NTC`, the part `NTC_MURATA_NCP15XH103F03RC` and
  the land `FP_Murata_NCP15_1005`.
- Document identity: Murata Manufacturing, "チップ形 NTC サーミスタ /
  NTC Thermistor, NCP15series", Document No. `JEWB01BR-2900F`, 23 pages.
  The footer of every page states "AEC-Q200 Non Compliance"; the pages
  carry a "Reference Only" watermark.
- Manufacturer source:
  <https://www.murata.com/-/media/webrenewal/products/thermistor/ntc/ncp/ncp15.ashx>
  (`la=en`), answered 200 with `application/pdf`.
- Retrieved: 2026-12-03, 2,657,493 bytes.
- SHA-256: `1b5ed4a32294165048758db746485996f35126d84577cdef0c5ea5d037869eb1`.
- The copy is committed as `docs/murata-ncp15-series.pdf`.

## Facts used

- Part code (page 2, section 2.2 "F series"): `NCP15XH103F03RC` —
  resistance at 25°C 10kohm +/-1%, B constant (25/50) 3380K +/-1%,
  B constant (25/85) 3434K typ., maximum operating current 0.100mA,
  maximum voltage 5.00V, thermal dissipation constant 2.5mW/C, thermal
  time constant 1.0s, operating/storage temperature range -40 to +125°C.
  The table's last column points at graph 2-② for the maximum operating
  voltage.
- Body (page 6, section 3 "形状及び寸法 Dimensions"): L 1.0 +/-0.05mm,
  W 0.5 +/-0.05mm, T 0.5 +/-0.05mm, terminal band e 0.25 +/-0.10mm.
  Section 4 "表示 Marking": "表示は致しません / No Marking".
- Recommended land (page 19, notice 6.(2) "推奨ランド寸法 / Recommended
  Land Pattern"): gap a 0.40-0.60mm, land width b 0.40-0.50mm, land height
  c 0.50mm, for reflow soldering; cream solder thickness 150µm. The land
  in this library uses the midpoints, as the SOD and SOT lands do.
- The series letter in the code is the tolerance column's letter: the
  same 10kohm/3380K curve is sold as `NCP15XH103D03RC` at +/-0.5% on the
  D-series table, and that is a different part, not an alternate.
- The sheet gives no polarity and no designator; the two terminals are
  interchangeable.

## Verification

- Page 19's drawing is not to scale: measured at 600 dpi the two land
  rectangles are 151px wide, 208px tall and 149px apart, i.e. b:c:a =
  0.45:0.62:0.45 against the printed 0.45:0.50:0.50. The dimension arrows,
  not the drawn shapes, carry the numbers: `a` is drawn in the gap between
  the lands, `b` over the width of one land and `c` beside its height.
- The printed numbers close against the body: a 0.50mm gap meets the
  0.50mm printed gap between the terminal bands exactly, and each 0.45mm
  land reaches 0.20mm past the end of the 1.00mm body, which is the
  fillet the same page's solder-height note asks for.
