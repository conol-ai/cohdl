# WIMA MKS 4

Main Catalogue pp. 40–42, 44–45, 131, 133–136. Metallized polyester (PET),
−55 to +125 °C. **At +125 °C, operation is limited to 1,000 h total
over the entire operating life**, even after derating (p. 40, Reliability).
The listed life of over 300,000 h does not extend that allowance.

Page 40 requires 1.25% per K off the DC rating from +85 °C and off
the AC RMS rating from +75 °C. At +125 °C this leaves 50% of VDC
and 37.5% of VAC. The 1.6 × Ur test lasts only 2 s.
Use VAC only for f = 50 Hz (pp. 41, 42, 44). With DC bias, also require
1.4 × Urms + UDC ≤ Ur using the temperature-adjusted DC limit for Ur.
Even U0 starts at only 400 V RMS. For R02747 at +75 °C, 63 V RMS
leaves at most 100 − 1.4 × 63 = 11.8 V DC. Check pulses and heating
separately. The frequency curves on p. 45 are guides for a 10 K internal rise.

Page 44 specifies 00 for two pins.

R02745 uses the 3C row on pp. 41, 131 and 135. H is 9 mm. The
historical 9.5 mm envelope corresponds in height to 3D. No legacy
footprint equivalence is claimed.

R02747 uses B00. Page 135 lists 360 pieces for 5G in AMMO B
(490 × 370, H16.5). Page 133 diagram 3 gives H = 16.5 ±0.5 from feed
hole centre to case bottom, wire 0.8 +0.08/-0.05 and F = 22.5 ±0.8
at the tape edge. The 00 tail encodes no untaped cut length. Form
and trim after detaping, verifying ±0.4 pitch at insertion. All other
orders use S with SD leads, TPS for 7H and bulk for the smaller cases.

| CERN | MPN | Page | C | ± | VDC | VAC | Box | L x W x H | PCM | Wire Ø | Fields 13–18 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R02741 | `MKS4C051005F00KSSD` | 41 | 10uF | 10% | 63 | 40 | 5F | 26.5 x 8.5 x 18.5 | 22.5 | 0.8 | 00KSSD |
| R02745 | `MKS4D023303C00KSSD` | 41 | 33nF | 10% | 100 | 63 | 3C | 13 x 4 x 9 | 10 | 0.6 | 00KSSD |
| R02747 | `MKS4D044705G00MB00` | 41 | 4.7uF | 20% | 100 | 63 | 5G | 26.5 x 10.5 x 19 | 22.5 | 0.8 | 00MB00 |
| R02749 | `MKS4F036804D00MSSD` | 42 | 680nF | 20% | 250 | 160 | 4D | 18 x 7 x 14 | 15 | 0.8 | 00MSSD |
| R02750 | `MKS4F041004F00KSSD` | 42 | 1uF | 10% | 250 | 160 | 4F | 18 x 8 x 15 | 15 | 0.8 | 00KSSD |
| R02751 | `MKS4F041005B00KSSD` | 42 | 1uF | 10% | 250 | 160 | 5B | 26.5 x 6 x 15 | 22.5 | 0.8 | 00KSSD |
| R02752 | `MKS4F053307H00MSSD` | 42 | 33uF | 20% | 250 | 160 | 7H | 41.5 x 24 x 45.5 | 37.5 | 1 | 00MSSD |
| R02754 | `MKS4U014704B00MSSD` | 44 | 4.7nF | 20% | 2000 | 400 | 4B | 18 x 5 x 11 | 15 | 0.8 | 00MSSD |
| R02755 | `MKS4U021004D00MSSD` | 44 | 10nF | 20% | 2000 | 400 | 4D | 18 x 7 x 14 | 15 | 0.8 | 00MSSD |

All dimensions in mm. See [source register and process limits](README.md)
for URLs, hashes and packaging. Offline capture, March 2026 edition.
Redistribution permission unconfirmed. The 140-page catalogue and
any supplementary PDFs remain outside this package.
