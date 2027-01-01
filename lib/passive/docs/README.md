# Official source documents

This directory contains manufacturer documents and repository-authored evidence
records used to generate and audit the `passive` package. Evidence records retain
the upstream URL and PDF SHA-256 without redistributing that third-party file.
The 2.2.0 baseline contained 9,090 parts and 8,779 alternates.
`tools/gen_passive.py` owns the Yageo catalog. The manufacturer-specific
additions below live in separate hand-authored files.

The [ChipInductor source map](chip_inductor.md) lists all 28 order
codes, their terminal assignment, inductance, land and individual sources.
Each declaration shares the map and cites its own series record or PDF.

### TT Welwyn W22 kilohm ordering options

These [five W22 orders](tt_w20.evidence.md#five-w22-kilohm-orders) use
TT's uppercase `K` codes. The CERN Resistors THD records with lowercase
`k` remain separate. The [W20 Series, 09.26](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W20.pdf)
confirms the ratings on p. 1 and the ordering convention on p. 4.
The hashes below identify only the 10.19 PDF.

| Evidence | TT order code | Document and date | PDF SHA-256 |
|---|---|---|---|
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-12KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-2K0JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-2K2JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-2K4JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-4K7JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |

### SRR6038 power inductors

| Local record | Exact orders | PDF and revision | PDF SHA-256 |
|---|---|---|---|
| [SRR6038](bourns_srr6038.evidence.md) | `SRR6038-100Y`, `SRR6038-5R0Y`, `SRR6038-8R2Y` | [Bourns Rev. 03/18](https://www.bourns.com/docs/Product-Datasheets/SRR6038.pdf) p. 1 | `41015c6c7799b552f1d7a604f483e3c8ded2bbfa50204c581a022e96739383f7` |

Bourns served the PDF on 2026-12-28. The existing package size exceeds
the limit in LIBRARY.md §2 condition 3. Only the source record ships.
Check the current revision and availability before ordering. The 30 °C
rise at Irms and 35% inductance loss at Isat are typical. Check corner
clearance, mask and the full polygon paste opening with the assembler.

### Ohmite Slim-Mox radial resistors

| Local record | Exact orders | PDF and revision | PDF SHA-256 |
|---|---|---|---|
| [Slim-Mox](ohmite_slim_mox.evidence.md) | `SM102031005FE`, `SM102032004FE`, `SM102033005FE`, `SM102035004FE`, `SM102035005FE`, `SM102035006FE`, `SM104031005FE`, `SM104031006FE`, `SM104032005FE`, `SM104033005FE`, `SM104034005FE`, `SM104035004FE`, `SM104035005FE` | [Ohmite EC# 11564](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8915/Res-slimmox%20Datasheet.pdf) pp. 73, 77 | `b146cde4df7ccd29aa7fdfbb5d7f1db77bb40a0290ee0a3ecff88fca62203a18` |

Only use leads and finished boards that meet the documented gauge.
Apply voltage and power limits independently, and verify working
clearance and insulation on the actual board. Confirm the sheet revision,
mirror provenance, tolerance, packing and availability before release.
The source record gives both PDF hashes and the individual product links.
LIBRARY.md §2 condition 3 applies to both PDF copies.

### Bourns and Ohmite additions in 2.6.0

Five inductors and four Kelvin shunts increase the primary count from
9,212 to 9,221. The 8,779 alternates and 4,003 LCSC bindings are unchanged.
The new orders have no alternates or supplier bindings. Confirm the
current specification, packing and availability with the manufacturer.

| Local record | Exact orders | PDF and revision | PDF SHA-256 |
|---|---|---|---|
| [SRR1260](bourns_srr1260.evidence.md) | `SRR1260-1R5Y`, `SRR1260-221K`, `SRR1260-2R2Y` | [Bourns Rev. 03/26](https://www.bourns.com/docs/Product-Datasheets/SRR1260.pdf), pp. 1–3 of 4 | `63df6a6f7b86505210bf5ceb5a374ddbccfabf002331b3cc95877dc1b38b1e5f` |
| [SDR0302](bourns_sdr0302.evidence.md) | `SDR0302-271KL`, `SDR0302-4R7ML` | [Bourns Rev. 11/25](https://www.bourns.com/docs/product-datasheets/sdr0302.pdf), pp. 1–2 of 3 | `322191373cfe11ac77363846691a5cc5da69271de58fabb4b8ad6663b2900d70` |
| [LVK25](ohmite_lvk25.evidence.md) | `LVK25R003FER`, `LVK25R005DER`, `LVK25R005FER`, `LVK25R010FER` | [Ohmite rev 7/20-1 via LCSC](https://datasheet.lcsc.com/datasheet/pdf/62864922e72d928bf0818c5c7931586e.pdf?productCode=C2479058), printed pp. 12–14 (PDF pp. 1–3) | `013ef8bf6c2a25188bba1516c866a3bbc19931ef5306bbed7473b2c76d4284ec` |

All three copies were retrieved on 2026-12-28. Bourns served both inductor
sheets directly. The Ohmite-branded sheet came from a mirror. Its product
query identifies the download only. Verify the original URL, mirror
authorization and revision with Ohmite before release. LIBRARY.md §2
condition 3 keeps all three PDFs outside the package. The 2.5.0 files
already totalled 30,886,296 bytes against a limit of 27,288,503 bytes.
No redistribution rights are assumed.

#### Bourns test conditions and assembly

Use the p. 1 inductance conditions at 0.1 V. SRR1260-221K uses 1 kHz
and the other four orders use 100 kHz. Only nominal L enters the type.
For SRR1260, the rise at rated Irms is typically 40 °C and the drop in L
at Isat is typically 25%. For the 220 µH order this drop occurs at a
typical 1.30 A, below the 1.38 A thermal rating. For SDR0302 the rise
is 40 °C maximum and the drop is typically 10%. Both series specify
−40 to +125 °C including self-heating.

SRR1260 uses the p. 2 reference layout. For SDR0302 the p. 1 layout
has rounded outer corners of unspecified radius. Rectangular pads keep
the 0.8 mm gap but add copper at all four outer corners. Review copper,
mask openings and paste volume with the assembler.

#### LVK25 wiring and ratings

On the board in top view, I1 and V1 share the upper end, I2 and V2 the
lower end. Current runs along the short axis (p. 13). Route all four
contacts separately, including the low-side sense return. For current
from I1 to I2 read V1 minus V2. To reverse the end assignments, swap
both I/V pairs together. Swapping only the sense leads reverses the sign.

Pages 12 and 14 agree on 3, 5 and 10 mΩ at ±1% (F). E indicates RoHS
compliance and final R specifies tape and reel. TCR magnitudes are 200,
100 and 100 ppm/°C respectively. Derate 2 W at 70 °C ambient linearly
to zero at 125 °C. The library floors √(2 W × nominal R) to 77, 100 and
141 mV respectively for `voltage_rating`. Ohmite gives no independent
working voltage limit. D001 compares each annotated net voltage with
that threshold. High common mode can therefore cause a false positive
even when the shunt drop is small. Check differential voltage, resistance
extremes, board heating and derated power independently.

For 5 mΩ only, this package also includes R10859 at ±0.5% (D). The
manufacturer's product page and the table on p. 14 support this order
despite its omission from the p. 12 summary. Like R10860 at ±1% (F),
it has a TCR magnitude of 100 ppm/°C and a nominal 100 mV screen.

#### Excluded order

- R06952, `SDR0302-102KL`. CERN gives 8.6 Ω and Bourns p. 1 gives
  26.00 Ω maximum RDC. Resolve the discrepancy before selection.

### Coilcraft DO3316P additions in 2.5.0

Eight unbound 13-inch reel options bring this candidate to 9,212 parts
with 8,779 alternates. The [series record](coilcraft_do3316p.evidence.md)
covers each order, its nominal inductance, tests and geometry. The current
columns have different definitions. Neither is an absolute rating.
The primary source is [Document 179](https://www.coilcraft.com/getmedia/68efbd05-4ed7-4d0c-b638-adab500812f7/do3316p.pdf)
(revised 2019-02-26, retrieved 2026-12-28, pp. 1–2, SHA-256
`cee6ea25ed0aeecd4217359305762e515516041eaa43aada161d4cc848a3b63d`).
Condition 3 in LIBRARY.md §2 keeps the PDF outside the package.

### TE Connectivity additions in 2.4.0

The 85 [YR1B precision resistors](te_yr1b.evidence.md) and eight
[3522 power chips](te_3522.evidence.md) bring this candidate to 9,204
parts and 8,779 alternates. Each register links individual TE number
pages, identifies the reading copies by SHA-256 and gives the applicable
rating and geometry limits. No new bindings. The distribution test in
LIBRARY.md §2 condition 3 already excludes both PDFs by package size.
Confirm procurement drawings and the YR1B forming process before use.

The [TE Type R sheet](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=1773265&DocType=Data+Sheet&PartCntxt=1622796-1) for the 85 YR1B orders is 1773265,
issue 04-05. The [TE 3522 sheet](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=9-1773463-7&DocType=Data+Sheet&PartCntxt=1-2176230-0) for the eight power orders
is 9-1773463-7 Rev. H1, 09/2026. The relevant original fields were read
online on 2026-12-28. Direct binary retrieval returned 403. The following
hashes identify offline TE-branded copies. Their distributor status and
byte identity with TE's current files remain unconfirmed. Review these
exceptions before release. Both records use the drawings in the sheets,
with no third-party CAD.

| Local record | Reading copy | PDF SHA-256 |
|---|---|---|
| te_yr1b.evidence.md | [1773265 issue 04-05](https://atta.szlcsc.com/upload/public/pdf/source/231023/ENG_DS_1773265_B.pdf-6dd905e6cda141a1ba518997c90e5de3.pdf) | `506903cf1d7b26e529acc10d2a0adf4895f599b6fa656feee480a7ac6d40e2e4` |
| te_3522.evidence.md | [9-1773463-7 G 02/2025](https://285624.selcdn.ru/syms1/iblock/800/80028c3df9dee135badd037bab0c81a6/ENG_DS_9_1773463_7_G1.pdf) | `369f86d18b367fa5a5dcd9cc7e9be63c02c30cb018ce1c9d1495e7c26038fb60` |

For 3522 the current H1 electrical data on pp. 1–3 and land dimensions
on p. 7 agree with the cited G revision for these eight orders. The
[record](te_3522.evidence.md) distinguishes the G issues by date.

### Panasonic ERJP additions in 2.3.0

The [order register and reflow calculations](panasonic_erjp.evidence.md)
cover eight P06 and thirteen P08 orders, bringing the inventory to
9,111 parts with unchanged alternates. Each uses the four documents
below. See the register for page references, individual ratings and the
five incomplete codes excluded from the library. All four PDFs stay out
under LIBRARY.md §2 condition 3 because the package already exceeds
27,288,503 bytes. Redistribution rights remain unconfirmed.

| Panasonic source | Printed date | PDF SHA-256 |
|---|---|---|
| [AOA0000C331, ERJP](https://industrial.panasonic.com/cdbs/www-data/pdf/RDO0000/AOA0000C331.pdf) | 2026-03-28 | `ae9046912bbabace1851da64039cd4d426063ac0a4a9827eae52ae5fa04903ec` |
| [DMM0000COL17, lands](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL17.pdf) | 2025-12-24 | `fc707b230cce91d464bc3aaf1ed614fa5b412f40cbe7df7cab1541d2c164a882` |
| [DMM0000COL26, packaging](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL26.pdf) | 2026-05-28 | `2f9dadece46f54d40343dda99bde4ddf16cfd5d5cded51ce49f37c1b9f30cf4e` |
| [DMM0000COL14, soldering](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL14.pdf) | 2020-03-01 | `e45fce2af6de6c7145f0fc725e979ccbb69d586e004956b209d9f49d3a99490f` |

### Exact additions in 2.2.0

Eight additional TT Welwyn commercial orders use the
[W21 and W23 horizontal forms](tt_w21_w23.evidence.md).
The phase6 private copy of `tt-w2.pdf` matches the earlier W20 digest.
Both records use the rendered 10.19 pages and omit the PDF for the
same size and rights reasons.

Twenty-eight TT Welwyn commercial wirewound orders use two local
horizontal forms. The W20 Series 10.19 private capture `tt-w2.pdf`
stays out under LIBRARY.md §2 condition 3, with redistribution rights
unconfirmed. The source sidecar records the W215 URL. The sheet
covers W22 and W24 as well. Review the incoming wire gauge, bend,
hole and thermal conditions in the [mounting contract](tt_w20.evidence.md).

| Evidence | Exact MPN | Document and date | PDF SHA-256 |
|---|---|---|---|
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W21-0R12JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W21-0R18JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W21-0R68JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W21-1R00FI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W21-1R50FI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W23-0R68JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W23-10KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w21_w23.evidence.md](tt_w21_w23.evidence.md) | `W23-4K7JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-0R18JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-0R47JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-0R51JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-0R68JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-10KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-120RJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-1K0JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-1R0JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-1R5JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-2R2JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-2R7JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-3K3JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-3R3JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-3R9JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-470RJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-47RJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-4R7JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W22-5R6JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-10KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-15KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-20RJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-22KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-2R0JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-33KJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-3R3JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-470RJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-47RJI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |
| [tt_w20.evidence.md](tt_w20.evidence.md) | `W24-4K7JI` | [W20 Series, 10.19](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/W215.pdf) | `2dae9e9cab83394f3e78dba1318b79b03aad3114832fb372628368ef07043a3a` |


Eight power inductors share two lands. The private captures below
stay out under LIBRARY.md §2 condition 3 and lack confirmed redistribution
rights. The WE-TI archives are distributor copies, the only supplied
sources for these drawings. No direct manufacturer PDF URL was supplied
for either. See each evidence record for local filenames and test limits.

| Evidence | Exact MPN | Document and date | PDF SHA-256 |
|---|---|---|---|
| [vishay_ihlp2525cz_01.evidence.md](vishay_ihlp2525cz_01.evidence.md) | `IHLP2525CZER1R0M01` | [34104, 01-Oct-2026](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf) | `85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e` |
| [vishay_ihlp2525cz_01.evidence.md](vishay_ihlp2525cz_01.evidence.md) | `IHLP2525CZER100M01` | [34104, 01-Oct-2026](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf) | `85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e` |
| [vishay_ihlp2525cz_01.evidence.md](vishay_ihlp2525cz_01.evidence.md) | `IHLP2525CZER1R5M01` | [34104, 01-Oct-2026](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf) | `85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e` |
| [vishay_ihlp2525cz_01.evidence.md](vishay_ihlp2525cz_01.evidence.md) | `IHLP2525CZER3R3M01` | [34104, 01-Oct-2026](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf) | `85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e` |
| [vishay_ihlp2525cz_01.evidence.md](vishay_ihlp2525cz_01.evidence.md) | `IHLP2525CZER4R7M01` | [34104, 01-Oct-2026](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf) | `85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e` |
| [vishay_ihlp2525cz_01.evidence.md](vishay_ihlp2525cz_01.evidence.md) | `IHLP2525CZER6R8M01` | [34104, 01-Oct-2026](https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf) | `85f5256c875b198d8e68ae72c0a2c60362687b1b2a59f26d40d61860f50aa24e` |
| [we_ti_8095.evidence.md](we_ti_8095.evidence.md) | `744772022` | [008.000, 2017-05-02, DigiKey mirror](https://media.digikey.com/pdf/Data%20Sheets/Wurth%20Electronics%20PDFs/744772022_DS.pdf) | `153ff9641e9363f4731cee6796b3a6f91b8d17c11c559b594513ad49fede7675` |
| [we_ti_8095.evidence.md](we_ti_8095.evidence.md) | `744772033` | [008.000, 2017-05-02, DigiKey mirror](https://media.digikey.com/pdf/Data%20Sheets/Wurth%20Electronics%20PDFs/744772033.pdf) | `a8e1ec591b89e092f2fa907cc925c801ad9b2738f1d8d92a2f40b715025c96f7` |

Twenty additional ±1% resistors use six family lands. The three supplied
PDFs stay private under LIBRARY.md §2 condition 3. Redistribution rights
are unconfirmed. Source sidecars provide the URLs below and local bytes
provide the hashes. The existing 20035 PDF stays in this package.
The records distinguish rated voltage from overload, forming choices
from factory dimensions and mechanical clearance from thermal approval.

| Evidence | Exact MPN | Document and date | PDF SHA-256 |
|---|---|---|---|
| [panasonic_erj3ek.evidence.md](panasonic_erj3ek.evidence.md) | `ERJ3EKF1052V` | [AOA0000C304, 29-May-2025](https://industrial.panasonic.com/cdbs/www-data/pdf/RDA0000/AOA0000C304.pdf) | `78825b819853a63f57cc18214f321d2f1da9dc205a7e58af7db18ae73563e378` |
| [panasonic_erj3ek.evidence.md](panasonic_erj3ek.evidence.md) | `ERJ3EKF1181V` | [AOA0000C304, 29-May-2025](https://industrial.panasonic.com/cdbs/www-data/pdf/RDA0000/AOA0000C304.pdf) | `78825b819853a63f57cc18214f321d2f1da9dc205a7e58af7db18ae73563e378` |
| [panasonic_erj3ek.evidence.md](panasonic_erj3ek.evidence.md) | `ERJ3EKF1823V` | [AOA0000C304, 29-May-2025](https://industrial.panasonic.com/cdbs/www-data/pdf/RDA0000/AOA0000C304.pdf) | `78825b819853a63f57cc18214f321d2f1da9dc205a7e58af7db18ae73563e378` |
| [panasonic_erj3ek.evidence.md](panasonic_erj3ek.evidence.md) | `ERJ3EKF3300V` | [AOA0000C304, 29-May-2025](https://industrial.panasonic.com/cdbs/www-data/pdf/RDA0000/AOA0000C304.pdf) | `78825b819853a63f57cc18214f321d2f1da9dc205a7e58af7db18ae73563e378` |
| [panasonic_erj3ek.evidence.md](panasonic_erj3ek.evidence.md) | `ERJ3EKF7320V` | [AOA0000C304, 29-May-2025](https://industrial.panasonic.com/cdbs/www-data/pdf/RDA0000/AOA0000C304.pdf) | `78825b819853a63f57cc18214f321d2f1da9dc205a7e58af7db18ae73563e378` |
| [vishay_dcrcw.evidence.md](vishay_dcrcw.evidence.md) | `CRCW06032M61FKEA` | [20035, 14-Apr-2026](https://www.vishay.com/docs/20035/dcrcwe3.pdf) | `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd` |
| [vishay_dcrcw.evidence.md](vishay_dcrcw.evidence.md) | `CRCW08054M70FKEA` | [20035, 14-Apr-2026](https://www.vishay.com/docs/20035/dcrcwe3.pdf) | `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF310K000FKE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF315K000FKE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF31R0000FKE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF320K000FKE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF328K000FKE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF36R8000FKE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF38R0000FEE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_cpf3.evidence.md](vishay_cpf3.evidence.md) | `CPF38R2000FHE14` | [31021, 26-May-2025](https://www.vishay.com/docs/31021/cpf.pdf) | `039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51` |
| [vishay_dcrcw.evidence.md](vishay_dcrcw.evidence.md) | `CRCW080510M0FKEA` | [20035, 14-Apr-2026](https://www.vishay.com/docs/20035/dcrcwe3.pdf) | `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd` |
| [vishay_dcrcw.evidence.md](vishay_dcrcw.evidence.md) | `CRCW08054M32FKEA` | [20035, 14-Apr-2026](https://www.vishay.com/docs/20035/dcrcwe3.pdf) | `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd` |
| [vishay_dcrcw.evidence.md](vishay_dcrcw.evidence.md) | `CRCW08054M53FKEA` | [20035, 14-Apr-2026](https://www.vishay.com/docs/20035/dcrcwe3.pdf) | `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd` |
| [vishay_wsl.evidence.md](vishay_wsl.evidence.md) | `WSL1206R0400FEA` | [30100, 20-Nov-2026](https://www.vishay.com/docs/30100/wsl.pdf) | `3edc90430580e47b09c77c70b47ac1afd876971e89b4783d243661e8ff6a1300` |
| [vishay_wsl.evidence.md](vishay_wsl.evidence.md) | `WSL25123L000FEA` | [30100, 20-Nov-2026](https://www.vishay.com/docs/30100/wsl.pdf) | `3edc90430580e47b09c77c70b47ac1afd876971e89b4783d243661e8ff6a1300` |

The [CRCW-HP e3 register](vishay_crcwhp.evidence.md) covers four reflow
lands, 28 resistors and one jumper. The supplied local PDF stays private
under LIBRARY.md §2 condition 3. Redistribution rights are unconfirmed.
The URLs come from its source record and the hashes from the local bytes.
No upstream CAD or supplier binding is included.

| Evidence | Vishay Draloric MPN | Datasheet | PDF SHA-256 |
|---|---|---|---|
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW060310R0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW06033K00FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW060347R0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW08050000Z0EAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW08051K00FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW080547R0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW0805499RFKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW0805680RFKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW080568R0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW080582R0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW1206100RFKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW120610K0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW120612K0FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW12061K00FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW12061K10FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW12061K20JNEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW1206220RFKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW12063K00FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW12064R70FKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW1206680RFKEAHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW2512100RFKEHHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW251215K0JNEGHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW2512200RFKEHHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW251233R0FKEGHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW2512402RFKEGHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW2512430RFKEHHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW25125R60FKEHHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW251282R0FKEHHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |
| [vishay_crcwhp.evidence.md](vishay_crcwhp.evidence.md) | `CRCW2512910RFKEGHP` | [20043, 17-Mar-2026](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | `5d53139a59e9b37a4ea5eec033d759caef9704cb3fdaaa1c457f572b43c7a5f8` |

| Evidence | EPCOS MPN | SIMID 0805-F source | PDF SHA-256 |
|---|---|---|---|
| [epcos_b82498f.evidence.md](epcos_b82498f.evidence.md) | `B82498F1222J000` | [DigiKey mirror, 2004-11-11](https://media.digikey.com/pdf/Data%20Sheets/Epcos%20PDFs/B82498F.pdf) | `41718c2204676ccfaaa701706637bb7e721ef643f4f0d8dbab22d052079a6847` |
| [epcos_b82498f.evidence.md](epcos_b82498f.evidence.md) | `B82498F3151J000` | [DigiKey mirror, 2004-11-11](https://media.digikey.com/pdf/Data%20Sheets/Epcos%20PDFs/B82498F.pdf) | `41718c2204676ccfaaa701706637bb7e721ef643f4f0d8dbab22d052079a6847` |
| [epcos_b82498f.evidence.md](epcos_b82498f.evidence.md) | `B82498F3331J000` | [DigiKey mirror, 2004-11-11](https://media.digikey.com/pdf/Data%20Sheets/Epcos%20PDFs/B82498F.pdf) | `41718c2204676ccfaaa701706637bb7e721ef643f4f0d8dbab22d052079a6847` |
| [epcos_b82498f.evidence.md](epcos_b82498f.evidence.md) | `B82498F3470J000` | [DigiKey mirror, 2004-11-11](https://media.digikey.com/pdf/Data%20Sheets/Epcos%20PDFs/B82498F.pdf) | `41718c2204676ccfaaa701706637bb7e721ef643f4f0d8dbab22d052079a6847` |

Before release, verify the original sheet, distribution authority and current revision.
No manufacturer URL was supplied. The evidence record identifies the local
copy, hash, page checks and unresolved reel diameter. The PDF stays private
under LIBRARY.md §2 condition 3 and because redistribution rights are unknown.
The model record uses the local mirror hash. No supplier binding is added.

### Exact additions in 2.1.0

| Parts | Record and ordering scope |
|---|---|
| 11 CRCW2512 and 6 WSL2512 | [Vishay inventory](vishay_2512.evidence.md), including 20035, 30100 and the 20033 exclusion. Three different lands. |
| CV201210-330K | [Bourns Rev. 04/21](cv201210.evidence.md), 33 µH, 5 mA. Check narrow lands and solder profile. |
| 0402DC-15NXGRW | [Coilcraft 1153](coilcraft_0402dc.evidence.md), 15 nH, G tolerance and W reel. |
| 0805CS-151XGLC and 0805CS-470XGLC | [Coilcraft 100](coilcraft_0805cs.evidence.md), separate 0805CS land. |

[Vishay 20033](https://www.vishay.com/docs/20033/wsle.pdf) covers WSL2512E.
It is retained solely for the exclusion check, dated 2018-02-28, SHA-256
`2622afcd461e19c1ed9b16e23abb90bc14f58839a5b5a195b714f2175bd69483`.

The linked records give URLs, local hashes, pages and revisions. The new
external PDFs remain private under LIBRARY.md §2 condition 3 and because
redistribution rights have not been established. The source identities
come from supplied files. In the generated STEP records the served hashes
refer to those local bytes. No new CAD was imported. The new lands use
the 0.075 mm minimum gap decision in `tools/passive_data/fab_profile.json`.
The smallest gap here is 0.61 mm on the new 15NXGRW land. New courtyards
allow at least 0.25 mm per copper edge. Reference positions are library
choices outside the courtyard. Check them after layout.

## Series coverage and earlier catalog snapshots

| Inventory | Count | Official coverage |
|---|---:|---|
| Yageo RC_L resistor primaries | 7,744 | `yageo_rc_series_datasheet_en.pdf`; 7,736 non-zero MPNs were accepted by Yageo's official specsheet endpoint, and the eight 5% zero-ohm jumpers use the documented `0R` value code with each size's existing reel packing. |
| Vishay CRCW resistor alternates | 7,736 | `vishay_crcw0201_e3_datasheet.pdf` for 0201 and `vishay_d_crcw_e3_datasheet.pdf` for 0402 through 2512. |
| Yageo CC MLCC primaries | 1,225 | The NP0/C0G, X5R, and X7R family documents below; every emitted MPN was accepted by Yageo's official specsheet endpoint. |
| Samsung CL MLCC alternates | 716 | `samsung_mlcc_catalog_2025-12.pdf` plus the exact-MPN product-database snapshot in `tools/passive_data/samsung_cl.json`. |
| Murata GRM MLCC alternates | 2 | One part-specific reference sheet for each exact base MPN; the packaged `D` ordering suffix is listed in each sheet. |
| Power/RF inductors | 8 | One official detailed specification or evidence record per series (Murata, Sunlord, Coilcraft and Abracon). |
| Ferrite beads | 1 | Murata exact BLM15PD121SN1D reference specification and recommended land. |

The exact-MPN validation snapshots are dated 2026-07-25. The Samsung snapshot
contains only CL-series, mass-production entries with the size, voltage,
dielectric, capacitance, and tolerance represented by the CoHDL part. The
Yageo snapshot records 9,723 official endpoint checks and rejects unknown
part-number combinations rather than emitting them.

The audit removed two stale Murata MLCC alternates: the current Murata catalog
no longer contains `GRM188R61A106KE69D`, and
`GRM155R61A105KE15D` is marked for discontinuation without a current detailed
specification. Their Samsung alternates remain. It also replaced the
nonexistent `DFE201612E-3R3M` with the in-production
`LQH2MCN3R3M52L` and gave that part its own official land pattern.

## Lands (passive 1.0.0)

From 1.0.0 the chip lands are split by component class (RFC-035; RFC-021 as
amended): every resistor lands on `RESC_<EIA>`, every capacitor on
`CAPC_<EIA>`, named by the **imperial** EIA code. The one exception is
`C_470n_10V_X5R_0201`, the only 0201 MLCC whose Yageo dimension code (X5R
`BC`, ±0.09 mm) needs its own gap: it lands on `CAPC_0201_BC`, a name for that
geometry, not for the part.

Derivation: IPC-7351B density N, F = P = 0.1 mm, envelope over every part that
can mount (alternates included). Pad is length (along the pitch axis) ×
width; Z is the outer extent; all values in mm.

| Land | Imperial | Metric | Pad | Pitch | Gap | Z | Courtyard |
|---|---|---|---|---|---|---|---|
| `RESC_0201` | 0201 | 0603 | 0.46 × 0.42 | 0.66 | 0.2 | 1.12 | 1.42 × 0.72 |
| `RESC_0402` | 0402 | 1005 | 0.59 × 0.62 | 0.93 | 0.34 | 1.52 | 1.82 × 0.92 |
| `RESC_0603` | 0603 | 1608 | 0.875 × 1 | 1.575 | 0.7 | 2.45 | 2.96 × 1.5 |
| `RESC_0805` | 0805 | 2012 | 0.95 × 1.45 | 2 | 1.05 | 2.95 | 3.46 × 1.96 |
| `RESC_1206` | 1206 | 3216 | 1.05 × 1.8 | 3 | 1.95 | 4.05 | 4.56 × 2.3 |
| `RESC_1210` | 1210 | 3225 | 1.1 × 2.75 | 3 | 1.9 | 4.1 | 4.6 × 3.26 |
| `RESC_2010` | 2010 | 5025 | 1.2 × 2.7 | 4.7 | 3.5 | 5.9 | 6.4 × 3.2 |
| `RESC_2512` | 2512 | 6332 | 1.225 × 3.35 | 5.975 | 4.75 | 7.2 | 7.7 × 3.86 |
| `CAPC_0201` | 0201 | 0603 | 0.48 × 0.42 | 0.64 | 0.16 | 1.12 | 1.42 × 0.72 |
| `CAPC_0201_BC` | 0201 | 0603 | 0.53 × 0.44 | 0.61 | 0.08 | 1.14 | 1.44 × 0.74 |
| `CAPC_0402` | 0402 | 1005 | 0.69 × 0.72 | 0.93 | 0.24 | 1.62 | 1.92 × 1.02 |
| `CAPC_0603` | 0603 | 1608 | 1.025 × 1 | 1.475 | 0.45 | 2.5 | 3 × 1.5 |
| `CAPC_0805` | 0805 | 2012 | 1.15 × 1.45 | 1.75 | 0.6 | 2.9 | 3.4 × 1.96 |
| `CAPC_1206` | 1206 | 3216 | 1.35 × 1.9 | 2.85 | 1.5 | 4.2 | 4.7 × 2.4 |

CAPC_0201 is sized from the Yageo primaries; the Samsung CL03A alternates it also serves have no citable termination-band data, so their fit is unproven.

These lands carry frame evidence only by the RFC-035 carry-over rule (a): 4,001 of the 4,007 LCSC supplier bindings of 0.2.12 return, six do not (see "RESC/CAPC split (passive 1.0.0)").

Evidence recorded before this release refers to the retired `CHIP_<EIA>` names, which are `RESC_<EIA>`/`CAPC_<EIA>` from this version on.

## Files

| Local file | Coverage and document identity | Official URL | SHA-256 |
|---|---|---|---|
| `yageo_rc_series_datasheet_en.pdf` | RC_L general-purpose chip resistors, sizes 0075 through 2512; product specification 2025-11-14 V.14. | [Yageo RC_L datasheet](https://yageogroup.com/component-documentation/download/datasheet/RC0201FR-071RL?lang=en) | `7b6f0ae72708ca4b38126f84b5407a3e970a94cb60bc1a0afdaeb25a23d839bb` |
| `vishay_crcw0201_e3_datasheet.pdf` | CRCW0201 e3; revision 2022-09-21, document 20052. | [Vishay CRCW0201 e3](https://www.vishay.com/docs/20052/crcw0201e3.pdf) | `8b0c7e26a78b492136705ca23acdcbda247e7732037a365384ea88b29c953d5c` |
| `vishay_d_crcw_e3_datasheet.pdf` | D/CRCW e3, sizes 0402 through 2512; revision 2026-04-14, document 20035. | [Vishay D/CRCW e3](https://www.vishay.com/docs/20035/dcrcwe3.pdf) | `efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd` |
| `yageo_cc_series_datasheet_en.pdf` | General-purpose class-1 NP0/C0G, 16 V to 250 V; product specification 2025-05-14 V.21. | [Yageo NP0/C0G datasheet](https://yageogroup.com/component-documentation/download/datasheet/CC0402JRNPO0BN100?lang=en) | `d1c53cd79d37157ff17a277cfd323e305eac3fa99e01652faef28b808ee190b2` |
| `yageo_x5r_4v_to_50v_datasheet_en.pdf` | General-purpose/high-capacitance class-2 X5R, 4 V to 50 V; product specification 2025-10-08 V.31. | [Yageo X5R datasheet](https://yageogroup.com/component-documentation/download/datasheet/CC0201KRX5R4BB224?lang=en) | `c0e9d28a0f3330167f57b232b8b159e4b3b22c46ec58fedaa12261af22099486` |
| `yageo_x7r_6v3_to_250v_datasheet_en.pdf` | General-purpose/high-capacitance class-2 X7R, 6.3 V to 250 V; product specification 2026-03-06 V.27. | [Yageo X7R datasheet](https://yageogroup.com/component-documentation/download/datasheet/CC0402KRX7R5BB101?lang=en) | `3aa10c5d01fbea28f638f1e4bca56a14b9b3342f593d68641830b1cbdb3720e6` |
| `samsung_mlcc_catalog_2025-12.pdf` | Samsung CL commercial/industrial MLCC catalog, December 2025 edition; the manufacturer-served PDF was retrieved 2026-07-30. | [Samsung MLCC catalog](https://weblib.samsungsem.com/resources/file/product-catalog/MLCC_2512.pdf) | `99f87a705209ab4e097df75e0bdaf61cb7abd162b60e88fdb376d121f952e0b7` |
| `murata_grm1555c1h150ja01_datasheet.pdf` | `GRM1555C1H150JA01D`, 15 pF, 50 V, C0G, 0402; reference sheet `GRM1555C1H150JA01-01A`, specifications dated 2025-07-22. | [Murata detailed specification](https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GRM1555C1H150JA01-01A-EN_PDF_CERAMICCAPACITORSMD?lastModifiedDatetime=20250813143512) | `72ecc2fb72e20f14d0917e43662866803665b4da955bf13493af796fc3698427` |
| `murata_grm155r71c104ka88_datasheet.pdf` | `GRM155R71C104KA88D`, 100 nF, 16 V, X7R, 0402; reference sheet `GRM155R71C104KA88-01A`, specifications dated 2025-07-23. | [Murata detailed specification](https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GRM155R71C104KA88-01A-EN_PDF_CERAMICCAPACITORSMD?lastModifiedDatetime=20250813144737) | `92344eadf5b053ce450f42708439606724b71884c6dedfbfe92c591c0c698015` |
| `murata_dfe201612e_detailed_specification.pdf` | `DFE201612E-2R2M=P2`; reference specification `J(E)TE243A-0006D-01`, created 2024-11-20. | [Murata DFE201612E specification](https://pim.murata.com/asset/pim4/inductor/J%28E%29TE243A-0006_PDF_INDUCTOR?lastModifiedDatetime=20250708072023) | `6fbbdccedc9f58904a3e60d7e9c0e33917a03b7dd0d96716821988e89e4fb8ad` |
| `murata_lqh2mcn_detailed_specification.pdf` | `LQH2MCN3R3M52L`; reference specification `JELF243A-0060P`, created 2025-03-25. | [Murata LQH2MCN specification](https://pim.murata.com/asset/pim4/inductor/JELF243A-0060_PDF_INDUCTOR?lastModifiedDatetime=20250708072043) | `44845e110a0fb7a56ab90e9f72ac93a7dc022022aa05d4554ac6979b32978bae` |
| `sunlord_wpn_series.pdf` | `WPN201610U4R7MT`, 4.7 uH, 1.30 A minimum saturation current, 0.288 ohm maximum DCR; WPN series catalog revised 2022-05-15. | [Sunlord WPN series](https://www.sunlordinc.com/uploads/files/20221122/WPN%C2%A0series%C2%A0of%C2%A0SMD%C2%A0Power%C2%A0Inductor.pdf) | `8885516070f2b85f5e57fa7a3fe390441f488912065e7b4f2f317e6d27d3f72d` |
| `murata_blm15pd121sn1d.evidence.md` | `BLM15PD121SN1D`, 120 ohm at 100 MHz, 1.3 A rated current, 0.09 ohm max DCR; reference specification JENF243A-0018AJ-01. | [LCSC C76891 manufacturer document](https://datasheet.lcsc.com/datasheet/pdf/f85b01b3a1a015a5ec4a9f03876e0063.pdf?productCode=C76891) | `72584e2b0fad42b4fd0fc45b175151fa42acab38f373431d3f726f55317918aa` (upstream PDF) |
| `panasonic_6svpc220m.evidence.md` | `6SVPC220M`, 220 µF / 6.3 V OS-CON, 27 mΩ max ESR and 2320 mA RMS ripple at 100 kHz / 105 °C; C6 land pattern. | [Panasonic product page](https://industrial.panasonic.com/ww/products/pt/os-con/models/6svpc220m) | `1c506b7474c011582460982e9a7ab23e71224007e79a6e85ebb8ee578060db17` (datasheet) |
| [coilcraft_0805cs.evidence.md](coilcraft_0805cs.evidence.md) | `0805CS-151XGLC` and `0805CS-470XGLC`, 150 and 47 nH. Evidence only under LIBRARY.md §2 condition 3 (package size). | [Coilcraft Document 100, 2022-08-05](https://www.coilcraft.com/getmedia/dd5f20e4-1ff7-43df-8317-b693eb2dce3e/0805cs.pdf) | `fccf2b1840d888222bd553cb4d73ef84a9d1a66a9f641e66c53fc11da2dd09fe` (upstream PDF) |
| `coilcraft_0402dc.evidence.md` | `0402DC-2N0XJRW`, `0402DC-3N0XJRW`, `0402DC-15NXGRW`, 2.0/3.0/15 nH, pp. 1–3. | [Coilcraft 0402DC Document 1153, 2023-11-09](https://www.coilcraft.com/pdfs/0402dc.pdf) | `a61dfff73ba0e33a63a83459cd443709c438faadd488e11cfcaac0ffdf3bd682` (upstream PDF) |
| `coilcraft_0402dc.evidence.md` | `0402DC-2N0XJRW`, `0402DC-3N0XJRW`, `0402DC-15NXGRW`, same revision and digest. | [Coilcraft 1153, supplied copy recorded 2026-12-24](https://www.coilcraft.com/getmedia/b3553702-9a56-4386-b513-fcddf8709240/0402dc.pdf) | `a61dfff73ba0e33a63a83459cd443709c438faadd488e11cfcaac0ffdf3bd682` |
| `cv201210.evidence.md` | `CV201210-330K`, final electrical row p. 1 and layout p. 2. | [Bourns CV201210, Rev. 04/21](https://www.bourns.com/docs/product-datasheets/cv201210.pdf) | `a3a0de6cf07f7c8083777dbe23c13c62e60e6eb91cbe8d8dd5a9e588fc1889e7` |

The vendored 3D bodies are in `../models/`, each beside its own provenance
record (`<land>.step.md`), under the KiCad licence in `../LICENSE.kicad.md`;
see "3D models (passive 1.1.0)".

## Footprint audit (retired `CHIP_*` lands, passive 0.2.x)

This section records the lands of passive 0.2.x, retired in 1.0.0 (see "Lands (passive 1.0.0)").
`CHIP_0201` through `CHIP_2512` were the nominal
`KiCad/Resistor_SMD.pretty/R_<EIA>_<metric>Metric` reflow lands established by
RFC-021 for both resistors and MLCCs. They were checked dimension by dimension
against:

- Vishay document 20052 page 2 for CRCW0201;
- Vishay document 20035 page 11 for CRCW0402 through CRCW2512; and
- Samsung's catalog page 48 for the metric-equivalent MLCC packages.

The sources intentionally do not prescribe identical lands: the shipped
patterns retain KiCad's general-purpose nominal geometry between the
manufacturer recommendations instead of claiming to reproduce either vendor's
process-specific optimum. Pad count is two, numbering is non-polar, every
pattern is referenced by real parts, and the unused `CHIP_01005` placeholder
was removed.

`FP_L_0806_2016Metric` is the IPC-7351 nominal land for the official
DFE201612E 2.0 x 1.6 mm body and terminal drawing. The new
`FP_L_LQH2MCN_2016Metric` transcribes section 11.1 of `JELF243A-0060P`
directly: 2.6 mm outer copper span, 0.8 mm inner gap, and 1.0 mm pad width,
giving 0.9 x 1.0 mm pads at x = ±0.85 mm. Both have exactly two numbered pads
and are exercised by their corresponding parts.

`FP_L_WPN201610U_2016Metric` directly transcribes Sunlord's page-164
recommended land: 0.7 mm inner gap, two 0.7 x 1.7 mm pads, and pad centres at
x = ±0.7 mm. Page 166 supplies the exact 4.7 uH ordering code and ratings.

Relevant manufacturer pages and package drawings were rendered and visually checked
on 2026-07-30 and 2026-08-05. Temporary render artifacts are not shipped.

`FP_Murata_BLM15PD_1005Metric` transcribes the manufacturer recommendation
for BLM15P parts at up to 1.5 A: 0.4 mm inner gap, nominal 1.3 mm outer span,
and 0.45 × 0.50 mm lands centred at x = ±0.425 mm. It is exercised by the exact BLM15PD121SN1D part.

`FP_PANASONIC_OSCON_C6` transcribes Panasonic's C6 OS-CON recommendation:
2.1 mm inner gap, 9.1 mm total copper span and 1.6 mm land width, producing
two 3.5 x 1.6 mm pads centred at x = ±2.8 mm. Pad 2 carries the negative
polarity mark.

`FP_COILCRAFT_0402DC` (2.0 and 3.0 nH) and `FP_COILCRAFT_0402DC_15NXGRW`
(15 nH only) use the copper from Coilcraft Document 1153. Two 0.36 x 0.66 mm
pads separated by a 0.61 mm gap have centres at x = ±0.485 mm. The
[courtyards differ](RELEASE-STATUS.md) to preserve existing placements.


## RP2350 orientation-marked inductor (passive 0.2.3)

`IND_3U3_AOTA_B201610S3R3_101_T` uses its own exact manufacturer land and named DOT/UNDOTTED pins. Read [the application note](abracon-aota-application.md) for source hashes, electrical-table caveats, the explicit pad-number convention and RP2350 reference orientation. Original Abracon and Raspberry Pi PDFs are bundled unchanged. Existing generated resistor/MLCC declarations and other inductor definitions are unchanged.

## LCSC bindings (passive 0.2.4)

33 entries carry a `supplier lcsc` binding: 25 resistors and 8 MLCCs, from 0201 to 2512 (31 Yageo primaries and two Vishay CRCW alternates). Each part number was placed on the assembler's preview of 2026-11-05 (`tools/sourcing_data/jlc_previews/2026-11-05-c2-board-3/`) and read along its land, so each binding has a zero map. A chip part is not polarised, so its frame is known mod 180 only; that makes no difference to the copper. `tools/gen_passive.py` writes the clauses from `tools/sourcing_data/lcsc_map.json` and `jlc_frames.json`, and an entry without both a confirmed identity and a frame row for this version gets none.

A binding changes no connection, no geometry and no verdict, and no land changed from 0.2.3. A plain `build` writes the same neutral BOM and CPL. The KiCad netlist gains an `LCSC` field for each instance whose primary entry is bound (31 of the 33; the two Vishay bindings are on alternates). `cohdl build DIR --supplier lcsc` adds the LCSC BOM, map and CPL, which carry these part numbers. There an instance takes its bound primary, else its first bound alternate: `R_1K58_F_0402` takes the Vishay C3009257, while `R_820R_J_0402` takes its Yageo primary C137837, so its Vishay C482239 is not selected.

## LCSC bindings (passive 0.2.5)

0.2.5 keeps the 33 bindings of 0.2.4 and adds three. Their part numbers entered `tools/sourcing_data/lcsc_map.json` when the B2 full run was promoted (`lcsc_backfill/2026-11-06-full-aliases/`), and each already had a frame row from an earlier preview:

| Part | Entry | LCSC | Land | Preview |
|---|---|---|---|---|
| `C_100n_16V_X7R_0402` | alt Samsung `CL05B104KO5NNNC` | C1525 | `CHIP_0402` | C2 frame board 1, 2026-10-30 |
| `C_27p_50V_C0G_0603` | primary Yageo `CC0603JRNPO9BN270` | C107045 | `CHIP_0603` | C1 bottom preview, 2026-10-29 |
| `C_15p_50V_C0G_0805` | primary Yageo `CC0805JRNPO9BN150` | C107110 | `CHIP_0805` | C1 bottom preview, 2026-10-29 |

All three have a zero map. That makes 36 bindings: 25 resistors and 11 MLCCs, with 33 Yageo primaries, two Vishay alternates and one Samsung alternate. No land changed: `pads.cohdl` and `footprints.cohdl` are byte for byte those of 0.2.4, and every `passive` frame row now names 0.2.5. The KiCad netlist gains an `LCSC` field for two more instances' primaries (33 of the 36). With `--supplier lcsc`, `C_100n_16V_X7R_0402` takes the Samsung alternate C1525, since its Yageo primary is not bound.

## Stocked Samsung alternates (passive 0.2.6)

0.2.6 adds 37 Samsung CL alternates to existing MLCC parts: 9 on 0402 parts, 22 on 0603 and 6 on 0805. Each is a part number JLCPCB stocks as Basic or Preferred in the B1 snapshot (`tools/sourcing_data/jlc_catalog/2026-10-30/`).
- **How they were chosen.** `tools/samsung_b1_alternates.py` decodes every Samsung CL number in that snapshot with the part-numbering rules of `samsung_mlcc_catalog_2025-12.pdf` (pp. 6–7), and writes `tools/passive_data/samsung_b1.json`. That table holds 39 numbers: 32 Basic, 7 Preferred. A number is kept only when it decodes to a part this package emits, with the tolerance the package pairs with its dielectric: C0G ±5%, X7R and X5R ±10%. Two of the 39 were already alternates: `CL05B104KO5NNNC` (C1525) and `CL10A106KP8NNNC` (C19702).
- **How they are added.** `gen_passive.py` appends each one after the part's existing alternates. Most of these parts already carry a Samsung alternate from `samsung_cl.json`, so the stocked number is a second Samsung entry for the same combination.
- **The 28 not added.** The table lists them with the reason:
  - 10 match a combination whose Yageo primary Yageo will not confirm, so the package emits no part;
  - 9 have ±20% tolerance;
  - 8 decode to a combination the package does not offer;
  - 1 has a rated-voltage code this package has no voltage for.

  (Corrected in 0.2.7. 0.2.6 counted 16 and 3, because the tolerance check ran after the Yageo one: six ±20% numbers were listed under the Yageo reason, as Tony noted on #83.)
- **One new binding.** `C_10u_25V_X5R_0805` binds its new alternate `CL21A106KAYNNNE` to C15850, with a zero map. That part number already had a frame row (`c2b1-c0805-c15850`, C2 frame board 1). That makes 37 bindings.
- **What else changed.** Nothing: no land and no part. The other new alternates have no frame evidence yet, so they are not bound. Their identities are in `lcsc_map.json` (12,321 rows), from the run `lcsc_backfill/2026-11-07-samsung-b1/`. Every `passive` frame row now names 0.2.6.

## Sampled bindings: 0402 Yageo RC (passive 0.2.7)

0.2.7 binds 842 more Yageo `RC` 0402 resistors, for 879 bindings in all. Two kinds of evidence carry them, and they are listed apart:

- **Previewed: 44.** Each is a W3 pilot sample with its own frame row from the assembler's preview of 2026-11-07 (`tools/sourcing_data/jlc_previews/2026-11-07-w3-pilot-0402/`). The rows are those archived in that record's `frames.json`, unchanged apart from the version.
- **Inferred: 798.** No part number among these was previewed itself. Each is inferred under the W3 rule (`docs/library-supplier-w3-sampling.md`, accepted for chip R/C on 2026-11-09) from the group record `tools/sourcing_data/w3_records/2026-11-10-chip0402-yageo-rc.json`. Its frame row cites that record through `sampled`.

**The group and its samples.** The group is `CHIP_0402` / `ChipResistor` / Yageo / `RC`, with 969 members. Its record lists 49 samples, all with a zero map within the rule's sample limits: the 44 pilot samples and 5 rows from C2 frame board 3 already bound since 0.2.4.

**Members with no stock.** The 122 members with no stock on the confirmed pages (`lcsc_backfill/2026-11-07-samsung-b1/confirmed.json`) are not bound. A member gets a binding once it has stock and is inferred from a later record, or once it is previewed itself.

**Lands.** No land changed: `pads.cohdl` and `footprints.cohdl` are byte for byte those of 0.2.6, and the record pins their SHA-256. Editing either file lapses every inferred row in CI. Every `passive` frame row now names 0.2.7.

**What changes in a build.** A plain `build` writes the same neutral BOM and CPL. The KiCad netlist gains an `LCSC` field for each instance whose primary entry is bound. `cohdl build DIR --supplier lcsc` selects these part numbers as for any other binding.

## Bindings read on preview board 4 (passive 0.2.8)

0.2.8 adds seven bindings, for 886 in all. Each part number was placed with no mapping on preview board 4 on 2026-11-11, four copies each: top and bottom, at 0° and 37°. On every copy the drawn body lies along its land and is centred on it. The record is `tools/sourcing_data/jlc_previews/2026-11-11-board-4/`: the exports, the readings, which reproduce from the exports, and what they are limited to. Each frame row cites it directly, with a zero map.

| LCSC | Part | Entry | Land | Copies | Axis, mod 180 | Largest centre offset (limit) | Reading |
|---|---|---|---|---|---|---|---|
| C107039 | `C_1n5_50V_C0G_0603` | primary Yageo `CC0603JRNPO9BN152` | `CHIP_0603` | C1–C4 | −0.7…+0.1° | 0.030 mm (0.206) | method 2 |
| C113780 | `C_1n_50V_C0G_0402` | primary Yageo `CC0402JRNPO9BN102` | `CHIP_0402` | C5–C8 | −1.1…+1.6° | 0.026 mm (0.127) | method 2 |
| C107006 | `C_330p_50V_C0G_0402` | primary Yageo `CC0402JRNPO9BN331` | `CHIP_0402` | C17–C20 | −1.9…+0.8° | 0.026 mm (0.127) | method 2 |
| C19666 | `C_4u7_16V_X5R_0603` | alt Samsung `CL10A475KO8NNNC` | `CHIP_0603` | C25–C28 | −0.5…+0.4° | 0.024 mm (0.206) | method 2 |
| C106255 | `C_470n_10V_X5R_0402` | primary Yageo `CC0402KRX5R6BB474` | `CHIP_0402` | C21–C24 | −2.9…+0.4° | 0.019 mm (0.127) | method 2 |
| C97018 | `IND_4U7_WPN201610U` | primary Sunlord `WPN201610U4R7MT` | `FP_L_WPN201610U_2016Metric` | L5–L8 | −0.3…+0.5° | 0.014 mm (0.175) | model alone |
| C337893 | `IND_2U2` | primary Murata `DFE201612E-2R2M=P2` | `FP_L_0806_2016Metric` | L1–L4 | −0.9…+3.0° | 0.035 mm (0.237) | model alone |

- **Which reading.** The five MLCCs are read by `measure_preview.py`'s body method 2 (the record's `remeasure-2026-11-11-method-2.json`); all 20 copies pass its body check. `measure_preview.py measure` reads a body on `CHIP_*` lands only, so the two inductors are read by the record's own `body_model.py` (`body-model.json`): the drawn model alone, on the same exports and calibration.
- **Which entry.** A part number is bound on the entry `tools/sourcing_data/lcsc_map.json` gives it by manufacturer and exact part number.
- **Orientation.** None of these parts is polarised, and a body reading is blind to a half turn, so each frame is known mod 180 only. That makes no difference to the copper.
- **The inductors are the first bindings in `inductors.cohdl`,** which is written by hand. They are judged by the drawn body alone, as chip parts are. Decided 2026-11-13 (Tony): a non-polar part may be bound on a body reading, and the per-part rule in `docs/library-supplier-plan.md` now names non-polar two-terminal inductors beside bidirectional TVS parts: axis along the pads mod 180, and centred, on every copy, per part number. It is not sampled inference, which stays chip resistors and MLCCs. C337893's model shows a terminal on each pad. C97018's is one block over both pads (2.0 × 1.6 mm): its reading shows the block's long side along the pads and its centre on them, and no more.
- **The W3 group is as it was.** `tools/w3_record.py` rebuilt the record of `CHIP_0402` / `ChipResistor` / Yageo / `RC` at 0.2.8 (`tools/sourcing_data/w3_records/2026-11-10-chip0402-yageo-rc.json`): 969 members, 49 samples, 122 with no stock and 798 inferred rows, as in 0.2.7. None of the seven is a chip resistor. The five MLCCs were already among the members the rule judges on this record; a direct row changes no group's outcome (`w3_sampling/2026-11-18b/`).
- **Lands.** No land changed: `pads.cohdl`, `footprints.cohdl` and the two inductor footprints are those of 0.2.6, which the board pinned. Every `passive` frame row now names 0.2.8.
- **What changes in a build.** A plain `build` writes the same neutral BOM and CPL. The KiCad netlist gains an `LCSC` field for each instance whose primary entry is newly bound.

**Read on the same board, not bound here.** C52923 (`CL05A105KA5NQNC`, an alternate of `C_1u_25V_X5R_0402`) and C23630 (`CL10A225KO8NNNC`, an alternate of `C_2u2_16V_X5R_0603`) read along their lands on all four copies too. They have an identity and an entry and are left for a change of their own. The three ICs on the board read a quarter or half turn off and are not `passive` parts: their bindings wait for a re-verify board that places them with the candidate rotations.

## UNI-ROYAL 0402 resistors in 0.2.9

The 58 new LCSC bindings are alternates of existing 0402 resistors. Primary parts and land geometry are unchanged. Eight have four method-2 body measurements each on board 4, C25744 has its own board 1 frame, and 49 use the 0402WG W3 sample record. Orientation is known modulo 180°. The 886 earlier bindings remain available (944 total).

The F-lettered jumper C17168 is an alternate of `R_0R_J_0402`. UNI-ROYAL rates its 0402 jumper at <50 mΩ, 1 A rated and 2 A overload. Its datasheet gives no jumper tolerance. The part name retains the primary manufacturer's ordering convention. C25760, the Extended 180 kΩ order line, is outside this B1 alternate set.

[Group record](../../../tools/sourcing_data/w3_records/2026-11-18-chip0402-uniroyal.json) · [Datasheet evidence](../../../tools/passive_data/uniroyal_chip_series.evidence.md)

## UNI-ROYAL 0603, 0805 and 1206 resistors in 0.2.10

This release adds 230 LCSC bindings on alternate entries of existing resistors. All 944 prior bindings carry forward, for 1,174 total. Each new entry has a confirmed manufacturer and part number in the formal map and positive stock on its archived page.

| Series | Direct evidence | Inferred by W3 | Total |
|---|---:|---:|---:|
| 0603WA | 7 | 109 | 116 |
| 0805W8 | 6 | 91 | 97 |
| 1206W4 | 4 | 13 | 17 |

Board 6 supplied six, five and three distinct samples respectively. Each passed method 2 on both sides at 0° and 37°. Each group also has one earlier direct frame. The group records pin the same pads and footprints used on the preview board at 0.2.8. For these nonpolar bodies the measured axis is known modulo 180°.

The jumpers C21189 (0603), C17477 (0805) and C17888 (1206) are rated below 50 mΩ. Rated and overload currents are 1/2 A, 2/5 A and 2/10 A respectively. UNI-ROYAL specifies no tolerance for its jumpers.

[Board 6 evidence](../../../tools/sourcing_data/jlc_previews/2026-11-19-board-6/README.md) · [W3 group report](../../../tools/sourcing_data/w3_sampling/2026-11-19/groups.md)

## Yageo CC 0402 and Samsung CL capacitors in 0.2.11

This release adds 207 LCSC bindings on existing MLCCs: 169 on Yageo CC 0402 primaries and 38 on Samsung CL alternates. All 1,174 prior bindings carry forward, for 1,381 in all. Each new entry has a confirmed manufacturer and part number in the formal map and positive stock on its archived page. No land changed: the boards used to read the new bindings pinned the `pads.cohdl` and `footprints.cohdl` of 0.2.6 and 0.2.8, and the W3 report checks both files against their hashes.

| Group | Direct evidence | Inferred by W3 | New bindings |
|---|---:|---:|---:|
| Yageo CC 0402 | 7 | 162 | 169 |
| Samsung CL 0402 | 10 | 0 | 10 |
| Samsung CL 0603 | 2 | 21 | 23 |
| Samsung CL 0805 | 5 | 0 | 5 |

- **Yageo CC 0402.** The group record has 199 members and 12 samples, two more than the rule's minimum of 10. Five of the samples were already bound, and seven gain a binding from their own rows. C113781 passed by body method 2 on the W3 pilot and on board 4; method 1 had read it at 10.5°, so the pilot archived no row for it, and its row now cites both readings. Not bound: 24 members with no stock, and C576731, whose model a preview did not draw.
- **Samsung CL.** Board 7 placed every mapped Samsung CL 0402 and 0805 member, plus the 0603 sample C19702. Each was placed four times (top and bottom, 0° and 37°), and every copy passed method 2, within 6.2° and 0.041 mm. All members of the 0402 and 0805 groups were read directly, so those groups need no inference. They bind from their own rows (`pb7-`), except C1525 and C15850, which board 1 had already bound. For the 0603 group, C19702 joins C19666 and C23630 from board 4, giving the three samples the group needs. C23630 passed on all four copies there (−1.2° to +0.5°, within 0.040 mm). It was not bound at the time because it had no map row; its map row dates from 2026-11-18, and its row (`pb4-chip0603-c23630`) is new in this release. The other 21 members are inferred.
- **Records.** The group records for this release are `w3_records/2026-11-21-chip0402-yageo-cc.json` and `w3_records/2026-11-22-chip0603-samsung-cl.json`. The five resistor records were rebuilt at 0.2.11 with unchanged outcomes. For these nonpolar bodies the axis is known modulo 180°.

[Board 7 evidence](../../../tools/sourcing_data/jlc_previews/2026-11-21-board-7/README.md) · [W3 group report](../../../tools/sourcing_data/w3_sampling/2026-11-22/groups.md)

## Yageo RC 0603, 0805 and 1206 resistors in 0.2.12

This release adds 2,628 LCSC bindings on existing parts: 2,617 on Yageo RC 0603, 0805 and 1206 primaries and 11 on Yageo CC 0603 primaries. All 1,381 prior bindings carry forward, for 4,009 in all. Each new entry has a confirmed manufacturer and part number in the formal map and positive stock on its archived page. No land changed: boards 11 and 12 pinned the `pads.cohdl` and `footprints.cohdl` of 0.2.8, and the W3 report checks both files against their hashes.

| Group | Direct evidence | Inferred by W3 | New bindings |
|---|---:|---:|---:|
| Yageo RC 0603 | 45 | 837 | 882 |
| Yageo RC 0805 | 44 | 823 | 867 |
| Yageo RC 1206 | 45 | 823 | 868 |
| Yageo CC 0603 | 11 | 0 | 11 |

- **Yageo RC.** Boards 11 and 12 (2026-11-23) each carried half of every group's sample. With the four or five each group had passed before, every group reaches its 49 required samples; each sample was placed four times (top and bottom, 0° and 37°) and every copy passed method 2, within 5.7° and 0.080 mm. The samples bind from their own rows (`pb11-`, `pb12-`); the other members are inferred under rule `w3-2026-11-12`. Not bound: the members with no stock (83, 97 and 95).
- **Yageo CC 0603.** The eleven samples that passed on boards 11 and 12 bind from their own rows. The group itself is paused: two of its 14 judged members, C576830 and C576858, were not drawn on either board, above the rule's 10%, so nothing in it is inferred.
- **Records.** The new group records are `w3_records/2026-11-23-chip0603-yageo-rc.json`, `2026-11-23-chip0805-yageo-rc.json` and `2026-11-23-chip1206-yageo-rc.json`. The seven earlier records were rebuilt at 0.2.12; their controls gained the board 11 and 12 readings and their outcomes are unchanged. For these nonpolar bodies the axis is known modulo 180°.

[Board 11 evidence](../../../tools/sourcing_data/jlc_previews/2026-11-23-board-11/README.md) · [Board 12 evidence](../../../tools/sourcing_data/jlc_previews/2026-11-23-board-12/README.md) · [W3 group report](../../../tools/sourcing_data/w3_sampling/2026-11-23c/groups.md)

## RESC/CAPC split (passive 1.0.0)

Breaking release. The eight shared `CHIP_<EIA>` lands are retired and replaced
by the fourteen class lands in "Lands (passive 1.0.0)": every resistor now
references `RESC_<EIA>`, every capacitor `CAPC_<EIA>`, and
`C_470n_10V_X5R_0201` references `CAPC_0201_BC`. A design pinned to 0.2.12
keeps the old lands and its bytes (RFC-029).

Evidence recorded before this release refers to the retired `CHIP_<EIA>` names, which are `RESC_<EIA>`/`CAPC_<EIA>` from this version on.

**The `RESC_*`/`CAPC_*` lands carry their LCSC bindings by the RFC-035
carry-over rule (a), decided on #149: 4,001 of the 4,007 bindings the
generated resistors and capacitors carried in 0.2.12 return in 1.0.0.**
`tools/sourcing/carry_rule.py` accepts a 0.2.12 `CHIP_<EIA>` frame row for the
1.0.0 land its part now names only when that land keeps the old land's seating
invariants, read from both `footprints.cohdl` files (the pinned 0.2.12 tree and
`src/footprints.cohdl`): pad order (pad 1 at -x, pad 2 at +x), pad axis (mod
180) and origin (the centre of the pad pair). No row fails one. The offset
tolerance is re-derived from the new pad spacing,
`min(0.25, 0.25 x half the pad-centre distance)` mm, and where it shrank
(0402, 0603, `CAPC_0805`) every recorded reading was re-judged against it; none
fails, the closest being the UNI-ROYAL 0402 group's residual at 0.95 of its
`RESC_0402` allowance. Each carried row in `tools/sourcing_data/jlc_frames.json`
names its source row and states the old land, the new land, the invariants and
the limit; the source rows stay as measured, and their W3 land hashes are
checked against the pinned 0.2.12 tree.

Not carried, listed by part number in `tools/sourcing_data/carry_rule.json`:
six rows from the two earliest preview boards that never read a body, so
nothing could be re-judged against the smaller limit (C107045, C107110, C1525,
C15850, C25744, C25804: unmeasured, not refused); and two rows whose part
numbers no 0.2.12 entry binds (C13585, C15849). The hand-written inductors'
two bindings — `IND_2U2` (C337893) on `FP_L_0806_2016Metric` and
`IND_4U7_WPN201610U` (C97018) on `FP_L_WPN201610U_2016Metric` — ship as before,
their lands unchanged. The library test `shipped_version_frame_evidence_is_as_declared`
pins this state, so this paragraph changes only together with the evidence.

## 3D models (passive 1.1.0)

Minor release: four lands gain a vendored 3D body through RFC-035's
footprint `model` clause. No land, pad, part or binding changes, so a design
on 1.0.0 moves to 1.1.0 with identical copper; only its 3D outputs gain the
bodies.

| Land | Model | Upstream body (KiCad) | Body L x W x H (mm) | Max part height on the land (mm) |
|---|---|---|---|---:|
| `CAPC_0201` | `models/CAPC_0201.step` | `Capacitor_SMD.3dshapes/C_0201_0603Metric.step` | 0.60 x 0.30 x 0.30 | 0.35 |
| `CAPC_0402` | `models/CAPC_0402.step` | `Capacitor_SMD.3dshapes/C_0402_1005Metric.step` | 1.00 x 0.50 x 0.50 | 0.70 |
| `CAPC_0805` | `models/CAPC_0805.step` | `Capacitor_SMD.3dshapes/C_0805_2012Metric.step` | 2.00 x 1.25 x 1.25 | 1.45 |
| `RESC_0402` | `models/RESC_0402.step` | `Resistor_SMD.3dshapes/R_0402_1005Metric.step` | 1.00 x 0.50 x 0.35 | 0.40 |

Each file is byte-identical to the KiCad 3D model library
(<https://gitlab.com/kicad/libraries/kicad-packages3D>) at commit
`706ebf838bc436fbfd8ff19ad9da44e89574bc11`, bound with no transform, and
recorded in `models/<land>.step.md` with its sha256, the file's last upstream
change, the datasheet row it represents, the land's maximum part height and
how that was established. `CAPC_0805` carries the tallest 0805 body
(1.25 mm, owner ruling 2026-12-02) — conservative on assembly clearance, and
taller than every part on the land whose nominal is lower.
`tools/check_models.py` (run by the tool tests) holds every vendored body to
its record and its land: sha256, millimetre units, seated at z = 0, measured
size equal to the recorded datasheet body, height within the land's maximum,
inside the courtyard, on both pads, and along the pads' axis.

**Licence change.** The package licence is now `MIT AND CC-BY-SA-4.0`, as
`soic`'s already is: the four models are KiCad library files, CC-BY-SA-4.0
with the KiCad library exception (`LICENSE.kicad.md`, attributed to the KiCad
project and contributors), and every other file keeps its MIT terms. KiCad's
exception lets designs and their generated files use the models freely, but
it does not cover redistributing the library files as a collection: a
redistributed collection must stay under CC-BY-SA-4.0 with attribution. These
models are therefore only ever vendored inside their own land package, each
beside the land it is bound to, never as a model collection. Passive 1.0.0
was never published to the registry (the newest published version is
0.2.12), so no published version's licence is rewritten; the change lands in
this minor.

Height coverage is declared, not assumed. Each land's
`models/<land>.step.heights.json` (generated by `tools/gen_model_heights.py`)
holds one row per part entry, primary and alternate, with its maximum height
and source or `null`. Entries without height evidence: `CAPC_0201` 13 of 286,
`CAPC_0402` 26 of 478, `CAPC_0805` 123 of 327, `RESC_0402` 58 of 1,995.
They are the Samsung thickness codes the catalog does not define (`S` on 0201;
`6`, `9`, `Y` on 0805), the UNI-ROYAL resistors (datasheet not vendored), the
two Murata GRM155 alternates and one Samsung low-profile `3` (tolerance not
on record), and Yageo grid cells the extraction did not resolve. The guard
counts them and neither passes nor fails them.

Eleven entries allow more height than their body represents, each named in a
`- Deviation:` line the guard requires: nine Yageo X5R 0402 parts with
dimension codes `CB`, `CC` and `CD` (0.5 mm nominal, up to 0.70 mm) on the
0.50 mm `CAPC_0402` body, and two Yageo X5R 0201 parts with code `BB` (up to
0.35 mm) on the 0.30 mm `CAPC_0201` body. Each record's review line names
Tony Huang and is unsigned; `tools/check_models.py --release` fails until it
is signed.

## 3D models, batch 1 (passive 1.2.0)

Minor release: five more lands gain a vendored KiCad body, by the same
method as 1.1.0. Each is byte-identical to `kicad-packages3D` at
`706ebf838bc436fbfd8ff19ad9da44e89574bc11`, bound with no transform, and
recorded beside itself; no land, pad, part or binding changes.

| Land | Upstream body (KiCad) | Body L x W x H (mm) | Datasheet row | Entries without height evidence |
|---|---|---|---|---:|
| `CAPC_0201_BC` | `Capacitor_SMD.3dshapes/C_0201_0603Metric.step` | 0.60 x 0.30 x 0.30 | Yageo `BC` | 0 of 2 |
| `CAPC_0603` | `Capacitor_SMD.3dshapes/C_0603_1608Metric.step` | 1.60 x 0.80 x 0.80 | Yageo NP0 / `DA` | 75 of 612 |
| `CAPC_1206` | `Capacitor_SMD.3dshapes/C_1206_3216Metric.step` | 3.20 x 1.60 x 1.60 | Yageo `FC` (tallest) | 140 of 275 |
| `RESC_0201` | `Resistor_SMD.3dshapes/R_0201_0603Metric.step` | 0.60 x 0.30 x 0.23 | Yageo RC0201 | 0 of 1,937 |
| `RESC_0603` | `Resistor_SMD.3dshapes/R_0603_1608Metric.step` | 1.60 x 0.80 x 0.45 | Yageo RC0603 | 116 of 2,053 |

`CAPC_1206` carries the tallest 1206 body, as `CAPC_0805` does. Ten Yageo
0603 parts with dimension codes `DB`/`DC` (0.8 mm nominal, up to 1.00 mm)
allow more height than the 0.8 ±0.10 body represents; each is named in a
`- Deviation:` line, the `CAPC_0402` precedent.

Five resistor lands stay without a body: KiCad's `R_0805`, `R_1206`,
`R_1210`, `R_2010` and `R_2512` bodies measure differently from the Yageo
RC_L rows the lands carry (for example `R_1206` is 3.2 x 1.6 x 0.55 mm
against RC1206's 3.10 x 1.60 x 0.55), and a body that measures differently is
never substituted. They wait for generated bodies.

The height evidence now covers 0603 and 1206 (`tools/passive_data/yageo_mlcc_thickness.json`,
re-extracted with the same parser, which reproduced the earlier 0201/0402/0805
cells byte for byte) and the Yageo/Vishay 0201 and 0603 resistor heights. The
X7R 1206 grid crosses a page break the extraction does not follow, so those
cells are recorded as unresolved, not guessed.

## 3D models, tolerance re-score (passive 1.3.0)

Minor release. The datasheet check is now each datasheet's own tolerance
(RFC-035 library rules): a body passes when it lies inside the datasheet's
stated min..max in every dimension, with its deviation from nominal
recorded; a bare nominal allows 0.02 mm. Re-scored under it, the five
resistor lands left without a body in 1.2.0 now take KiCad's file, each
inside its datasheet row:

| Land | KiCad body (mm) | Datasheet row | Deviation from nominal (L, W, H, mm) |
|---|---|---|---|
| `RESC_0805` | 2.00 x 1.20 x 0.45 | Yageo RC0805 2.00 ±0.10 x 1.25 ±0.10 x 0.50 ±0.10 | 0, −0.05, −0.05 |
| `RESC_1206` | 3.20 x 1.60 x 0.55 | Yageo RC1206 3.10 ±0.10 x 1.60 ±0.10 x 0.55 ±0.10 | +0.10, 0, 0 |
| `RESC_1210` | 3.20 x 2.50 x 0.55 | Yageo RC1210 3.10 ±0.10 x 2.60 ±0.15 x 0.55 ±0.10 | +0.10, −0.10, 0 |
| `RESC_2010` | 5.00 x 2.50 x 0.60 | Vishay CRCW2010 5.0 ±0.15 x 2.5 ±0.15 x 0.6 ±0.10 | 0, 0, 0 |
| `RESC_2512` | 6.30 x 3.20 x 0.60 | Vishay CRCW2512 6.3 ±0.20 x 3.15 ±0.15 x 0.6 ±0.10 | 0, +0.05, 0 |

The nine earlier bodies now carry their datasheet ranges too; each sits on
its nominal, so none moved. Every chip land in the package now has a body.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-07.

| Digest | Document | Status |
|---|---|---|
| `samsung_mlcc_catalog_2025-12.digest.md` | `samsung_mlcc_catalog_2025-12.pdf` | draft |
| `vishay_crcw0201_e3_datasheet.digest.md` | `vishay_crcw0201_e3_datasheet.pdf` | draft |
| `vishay_d_crcw_e3_datasheet.digest.md` | `vishay_d_crcw_e3_datasheet.pdf` | draft |
| `yageo_cc_series_datasheet_en.digest.md` | `yageo_cc_series_datasheet_en.pdf` | draft |
| `yageo_rc_series_datasheet_en.digest.md` | `yageo_rc_series_datasheet_en.pdf` | draft |
| `yageo_x5r_4v_to_50v_datasheet_en.digest.md` | `yageo_x5r_4v_to_50v_datasheet_en.pdf` | draft |
| `yageo_x7r_6v3_to_250v_datasheet_en.digest.md` | `yageo_x7r_6v3_to_250v_datasheet_en.pdf` | draft |
