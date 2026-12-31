# Littelfuse SMCJ surface-mount TVS

[Manufacturer datasheet](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1), six pages,
JC.02/27/25 v.2, read on 2026-12-28. The older
[reading copy](https://datasheet.lcsc.com/datasheet/pdf/4ffc39069ef6aef3785dfbfda82b9e7d.pdf?productCode=C224048)
served by LCSC is six pages, 2015-11-20, 984,493 bytes.
SHA-256 `6e610db955ed876306999009c62b242f7de9bb05e2cd9717288a96586a5093ea`.
This hash describes the older printing. See the
[source policy](README.md#littelfuse-do-201-and-smc).

## Orders

Use the base order. Page 6 gives 3,000 per 13 inch reel on 16 mm tape.
No origin restriction or `-E` option is inferred. SMCJ440CA is excluded.
The older p. 2 lists 2.1 A and the current p. 2 lists 2.8 A with a
stacked-die annotation. The twelve included orders agree on both
sheets. Their code gives VR. All bidirectional entries here have VR
above 10 V.

The electrical values are from p. 2 at 25 °C. VR is the maximum reverse
standoff. VBR is the breakdown interval at IT. VC is the maximum
clamp at the listed IPP. IR is the maximum leakage at VR, with the
low-voltage footnote already applied. A denotes a unidirectional part,
CA a bidirectional one. The marking column gives the short top code
where one is listed.

| Order | Type | Mark | VR (V) | VBR (V) | IT (mA) | VC (V) | IPP (A) | IR (µA) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [SMCJ11A](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | uni | GDZ | 11.0 | 12.20–13.50 | 1 | 18.2 | 82.5 | 1 |
| [SMCJ12CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BEE | 12.0 | 13.30–14.70 | 1 | 19.9 | 75.4 | 1 |
| [SMCJ13A](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | uni | GEG | 13.0 | 14.40–15.90 | 1 | 21.5 | 69.8 | 1 |
| [SMCJ150A](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | uni | GHM | 150.0 | 167.00–185.00 | 1 | 243.0 | 6.2 | 1 |
| [SMCJ15CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BEM | 15.0 | 16.70–18.50 | 1 | 24.4 | 61.5 | 1 |
| [SMCJ18CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BET | 18.0 | 20.00–22.10 | 1 | 29.2 | 51.4 | 1 |
| [SMCJ28A](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | uni | GFG | 28.0 | 31.10–34.40 | 1 | 45.4 | 33.1 | 1 |
| [SMCJ28CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BFG | 28.0 | 31.10–34.40 | 1 | 45.4 | 33.1 | 1 |
| [SMCJ30CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BFK | 30.0 | 33.30–36.80 | 1 | 48.4 | 31.0 | 1 |
| [SMCJ33CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BFM | 33.0 | 36.70–40.60 | 1 | 53.3 | 28.2 | 1 |
| [SMCJ48CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BFX | 48.0 | 53.30–58.90 | 1 | 77.4 | 19.4 | 1 |
| [SMCJ58CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2) | bi | BGG | 58.0 | 64.40–71.20 | 1 | 93.6 | 16.1 | 1 |

Check the 10/1000 µs waveform, starting temperature, pulse count and
the mounting conditions on pp. 1 and 3–4. The 1500 W peak pulse
specification for these rows does not set a continuous dissipation
limit. Derate for temperature. The model checks only VR against each
annotated net (D001). Verify actual voltage between terminals, surge
energy, heating, required insulation distances and system clamp margin
separately.

## Connection and orientation

On the A land, as viewed from the component side, pad 1 on the left
connects to Cathode and pad 2 to Anode. The case band identifies
the cathode (p. 5). Pin numbers are a library convention. For a positive
shunt connect Cathode to the protected line and Anode to return.
The compiler's D002 can flag Anode on an annotated ground in this
circuit. Keep the polarity correct. Do not reverse it to silence D002.
The CA land assigns IO1 and IO2 to pads 1 and 2. The two ends are
interchangeable. There is no polarity bar on CA. The drawings do not
establish a feeder rotation for an assembly supplier.

## DO-214AB J-bend

Use the p. 5 table in millimetres. In order I/J/K/L, the required
y width is ≥3.30 mm, left pad length ≥2.40, inner gap ≤4.20,
and right pad length ≥2.40. The imperial K limit 0.165 inch converts
to 4.191 mm. The CERN 2.20 × 3.15 mm pads have a 4.80 mm gap. The
generic `do214::DIOM7959X261N` has a 4.40 mm gap and a polarity mark.
Neither full land meets the gap limit.

Both local patterns use 2.60 × 3.50 mm pads at X = ±3.30 mm. This
chooses 0.20 mm above both metric minima and 4.00 mm between pads.
Nominal outside span is 9.20 mm. On the metric drawing the toe
allowance is 4.60 − 8.13/2 = 0.535 mm, minimum heel allowance
7.75/2 − 1.52 − 2.00 = 0.355 mm and the side allowance is
(3.50 − 3.20)/2 = 0.15 mm. These are centred design values. The
10.8 × 7.6 mm courtyard also covers the polarity bar. Review process
tolerances, stencil, mask, thermal spreading and reflow separately.
The copper in the thermal test extends well beyond a solder pad.

The original envelope model uses G span 7.94, C width 5.905,
B moulding length 6.855, A terminal width 3.05, E foot length 1.14
and D seated maximum 2.62 mm. The earlier p. 5 D minimum is 2.060 mm
versus 0.079 inch (2.0066 mm). Do not derive a lower clearance
requirement from that row. D maximum is 0.103 inch (2.6162 mm) or
2.620 mm as printed, so the model rounds outwards to the metric
height. The squared folds, stand-off and flush stripe are visual
approximations. Check the controlling drawing before fabrication.

The land leaves mask expansion to the project. With default settings
the test exports use the full pad shape on copper, mask and paste.
Set process-specific openings with the assembler before manufacture.
