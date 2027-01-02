# Vishay BZX55C axial Zener diodes

## Sources

- [Vishay Semiconductors, BZX55-Series, Small Signal Zener Diodes](https://www.vishay.com/docs/85604/bzx55.pdf),
  document 85604, Rev. 2.0, 07-Nov-2024. The six-page PDF includes the
  separate disclaimer 91000 on the last page. Pages 1, 2, 4 and 5 cover
  ordering, electrical limits, thermal behavior and the package drawing.
  SHA-256 `f32a337b23a25f8ce84cdeec8a532ddeed894b7982848d1ed78be29fb7f34902`.
- [Vishay Semiconductors, SOD-57, SOD-64, DO-35, and DO-41 Trim and Form Process Recommendations](https://www.vishay.com/docs/86158/trimandformprocessrec.pdf),
  document 86158, revision 25-Apr-2018, two pages. See p. 1 Fig. 1 for
  cutting and p. 2 Fig. 2 for bending.
  SHA-256 `832aeaa5a8168cd78e2fd0021e12942e981e8670fac2c6a7d800a1b89ed6d48e`.

The hashes identify the reviewed files. See the [source manifest](README.md)
for the storage decision. The library uses `Vishay` for the manufacturer,
as for the SMBJ family. The document header reads Vishay Semiconductors.

## Ordering and voltage selection

Document 85604 p. 1 lists `BZX55-series-TR` for 10,000 taped units per
14-inch reel and a minimum order of 30,000 per box. It also lists `-TAP`
for ammopack. A CERN base type leaves packing unspecified. Each row selects
a separate reel option using the family rule. Page 2 lists only base types.
The links below identify the full order strings checked on distributor
pages on 2027-01-02. The electrical data comes from Vishay. Check stock
and lifecycle again at procurement.

Each code maps to `diode::D_VISHAY_<code>` with the hyphen replaced by
an underscore. The last four columns follow the argument order of
`diode::VISHAY_BZX55C`. The values come directly from the C rows of
Electrical Characteristics (p. 2), reordered from minimum, nominal,
maximum. The B rows on p. 3 have different windows.

| CERN ID | Base type | Reel order and listing | VZ (V) | VZ_MIN (V) | VZ_MAX (V) | IZ (mA) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| R06520 | BZX55C10 | [BZX55C10-TR](https://www.mouser.com/en/ProductDetail/Vishay-Semiconductors/BZX55C10-TR?qs=WLTup5mM6hgCQA4Es2rLjg%3D%3D) | 10 | 9.4 | 10.6 | 5 |
| R06521 | BZX55C12 | [BZX55C12-TR](https://www.digikey.in/en/products/detail/vishay-general-semiconductor-diodes-division/BZX55C12-TR/3104151) | 12 | 11.4 | 12.7 | 5 |
| R06522 | BZX55C15 | [BZX55C15-TR](https://www.digikey.com/en/products/detail/vishay-general-semiconductor-diodes-division/BZX55C15-TR/8564926) | 15 | 13.8 | 15.6 | 5 |
| R06523 | BZX55C18 | [BZX55C18-TR](https://www.mouser.co.uk/en/ProductDetail/Vishay-Semiconductors/BZX55C18-TR?qs=WLTup5mM6hi%252BGtbXzZkRfQ%3D%3D) | 18 | 16.8 | 19.1 | 5 |
| R06524 | BZX55C2V7 | [BZX55C2V7-TR](https://www.newark.com/vishay/bzx55c2v7-tr/zener-single-diode-2-7v-500mw/dp/18M1880) | 2.7 | 2.5 | 2.9 | 5 |
| R06525 | BZX55C33 | [BZX55C33-TR](https://www.arrow.com/en/products/bzx55c33-tr/vishay.html) | 33 | 31 | 35 | 5 |
| R06526 | BZX55C3V3 | [BZX55C3V3-TR](https://www.arrow.com/en/products/bzx55c3v3-tr/vishay.html) | 3.3 | 3.1 | 3.5 | 5 |
| R06527 | BZX55C4V7 | [BZX55C4V7-TR](https://www.arrow.com/en/products/bzx55c4v7-tr/vishay.html) | 4.7 | 4.4 | 5 | 5 |
| R06528 | BZX55C5V1 | [BZX55C5V1-TR](https://www.newark.com/vishay/bzx55c5v1-tr/zener-diode-5-1v-do-352-2/dp/56AJ9697) | 5.1 | 4.8 | 5.4 | 5 |
| R06529 | BZX55C5V6 | [BZX55C5V6-TR](https://www.arrow.com/en/products/bzx55c5v6-tr/vishay.html) | 5.6 | 5.2 | 6 | 5 |
| R06530 | BZX55C6V2 | [BZX55C6V2-TR](https://www.mouser.com/en/ProductDetail/Vishay-Semiconductors/BZX55C6V2-TR?qs=WLTup5mM6hjrfeg5SpiKxg%3D%3D) | 6.2 | 5.8 | 6.6 | 5 |
| R06531 | BZX55C8V2 | [BZX55C8V2-TR](https://www.newark.com/vishay/bzx55c8v2-tr/zener-diode-500mw-8-2v-do-35/dp/20H4383) | 8.2 | 7.7 | 8.7 | 5 |
| R06532 | BZX55C9V1 | [BZX55C9V1-TR](https://www.arrow.com/en/products/bzx55c9v1-tr/vishay.html) | 9.1 | 8.5 | 9.6 | 5 |

## Application limits

Use these parts only as reverse-biased shunts from a current-limited
positive rail to ground. Connect the banded cathode (K) to the rail and
the anode (A) to ground. Both passive pins are required. With the explicit
`ReverseBiased` implementation, D002 flags K on a `[gnd]` net. It cannot
establish rail voltage, current limiting or thermal suitability.

The VZ window applies at Tamb = 25 °C with pulsed current (pp. 1–2).
The generic `IZ` records IZT1 = 5 mA throughout this selection. IZT2 = 1 mA
is the second dynamic resistance test point. Neither current sets a
continuous operating limit. VZ gives no recommended maximum rail voltage,
so these devices omit `voltage_rating` and D001 cannot check that limit.

Page 1 gives an **absolute maximum** Ptot of 500 mW at lead length
l = 4 mm and lead temperature TL = 25 °C. The same table lists IZ as
Ptot/VZ, RthJA as 300 K/W at l = 4 mm with TL held constant, and a maximum
junction temperature of 175 °C. Check worst-case shunt current and power
over input, load and temperature, including the actual mounting conditions.
See p. 4 Figs. 1–2 for lead length and ambient derating and p. 5 Fig. 9
for typical transient thermal response. Hole spacing alone cannot establish
the stated lead temperature or thermal path.

## Package and orientation

Page 5 identifies the cathode band on the DO-35 (DO-204AH) drawing
SB-V-3906.04-031(4), Rev. 6, 19-Dec-2011. The glass body is 3.1–3.9 mm
long and 1.3–1.7 mm in diameter. Each lead is at least 26 mm long before
forming and 0.4–0.6 mm in diameter. The drawing leaves the leads unnumbered.
The library assigns pad 1 to K at −x and pad 2 to A at +x on the horizontal
`VISHAY_DO35_H1016` footprint. The 10.16 mm pitch is a library choice.

The source DO-35 land has 7.62 mm hole spacing. Use this option only on
a layout prepared for 10.16 mm. See the [forming limits](vishay-axial.evidence.md).
Keep stress off the glass during trimming and forming. Cut the leads in
separate steps and support them during bending with the tooling described
in 86158. Keep the bend more than 1.5 mm from the body. Verify the actual
bend radius and clamping clearance with the assembly process.
