# LDO source manifest

Retrieved and audited on 2026-07-30. The PDF is stored byte-for-byte as
downloaded; no PDF was regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `diodes-ap2112.pdf` | `AP2112K-3.3TRG1` | Diodes Incorporated AP2112 datasheet, document DS39724 Rev. 2-2, June 2017 | <https://www.diodes.com/datasheet/download/AP2112.pdf> | `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f` |
| `ti-lp5912.pdf` | `LP5912-3.3DRVT`, `LP5912-3.3DRVR`, `LP5912-1.8DRVR`, `LP5912-5.0DRVR` | Texas Instruments LP5912, SNVSA77D, December 2015, revised November 2016, 38 pages | <https://www.ti.com/lit/ds/symlink/lp5912.pdf> (retrieved 2026-11-25) | `4266eef05203d0d90b7824cd7445df5a857bf95922df68274aef4a6f8c122d88` |
| `ti-tlv755p.pdf` | `TLV75533PDRVR`, `TLV75512PDRVR`, `TLV75525PDRVR` | Texas Instruments TLV755P, SBVS320D, November 2017, revised September 2024, 51 pages | <https://www.ti.com/lit/ds/symlink/tlv755p.pdf> (retrieved 2026-11-25) | `f9e676918d1af7144e55835616108def097b48fb5784bd0084ae77a418c64fbf` |

## Coverage and geometry

- The ordering table covers the exact fixed-3.3-V tape-and-reel MPN.
- Page 1 supplies the SOT25 top-view pin map: 1 VIN, 2 GND, 3 EN, 4 NC,
  and 5 VOUT.
- Page 14 supplies both the package outline and the suggested pad layout.
  `SOT5P95X290X160N` uses the specified 0.55 x 0.80 mm lands, 0.95 mm
  pitch, 2.40 mm row-centre separation, and an explicit pin-1 mark.
- No separate manufacturer CAD file was used; the footprint is derived from
  the dimensioned manufacturer land-pattern drawing.

The PDF passed `pdfinfo`, Poppler text extraction, and full-page rendering.
Pages 1 and 14 were visually inspected for identity, pin map, package
orientation, and land dimensions.

## RT9193 (Richtek, TSOT-23-5)

| Local file | Covered item | Document version/date | Official source | SHA-256 |
|---|---|---|---|---|
| `rt9193.pdf` | `LDO_RT9193_15PB` / `LDO_RT9193_28PB` | DS9193-18, June 2022 | [Richtek](https://www.richtek.com) | `bbab3a6dcb12085e8b2988d10d25f34a9fad4b3a5e1cdbcdb7b4314efc55f43f` |

BP pin requires 22nF (or larger) noise-bypass cap per DS9193 p2; OUT needs
1uF per p3 test conditions. Suffix PB = auto discharge + TSOT-23-5.

## Application contract — added 2026-10-16

[AP2112K-3.3TRG1 application contract](ap2112-application.md) summarizes the
pinned source's limits, capacitors, enable/discharge behavior and power-isolation
limitations. It is attached to the part and device for exact registry lookup.

## LP5912 small reel (ldo 0.2.7 candidate)

`LDO_LP5912_3V3_DRVT` selects `LP5912-3.3DRVT` (250 per small reel).
The 8 November 2026 addendum lists `LP5912-3.3DRVR` separately (3000 per
large reel). Both use `LP5912_3V3` and `son::TI_DRV0006A` (SNVSA77D,
PDF pp. 27, 31, 33). The pin table and limits below apply to both.
Allow input headroom for regulation (pp. 4–5). Use 1 µF ceramic capacitors
at IN and OUT with short ground returns (pp. 1, 24). Pull up the open-drain
PG output if used (p. 18).

Electrical isolation and thermal attachment are separate requirements.
Page 3 permits ground or a floating pad only. Solder pad 7 to the board
(p. 35, note 3). For heat removal, connect it through thermal vias to an
adequately sized internal ground plane (pp. 22, 24). Provide these in
board layout. The shared land has no drills. TI shows two 0.2 mm vias
1.1 mm apart (p. 36). Qualify via treatment under paste with the assembler.

Drawing 4222173/D (09/2026, pp. 35–37) shows 0.45 × 0.30 mm lands on
0.65 mm pitch, rows 1.95 mm apart, and 1 × 1.6 mm exposed copper.
The shared pattern uses 0.07 mm mask expansion and two 1 × 0.7 mm paste
windows centred at y = ±0.45 mm, following the 0.125 mm stencil example.

## LP5912 family (ldo 0.1.3)

Added 2026-11-25. A family is modelled as one device per pin table and
one part per stocked member; a fixed output voltage is part of what the
OUT pin is, so each voltage is its own device.

| Family | Device | Output | Member included (part: MPN, LCSC candidate, snapshot stock) |
|---|---|---|---|
| LP5912, WSON-6 (DRV) | `LP5912_3V3` | 3.3 V | `LDO_LP5912_3V3`: `LP5912-3.3DRVR`, C524780, 27,200 |
| LP5912, WSON-6 (DRV) | `LP5912_1V8` | 1.8 V | `LDO_LP5912_1V8`: `LP5912-1.8DRVR`, C2876234, 5,133 |
| LP5912, WSON-6 (DRV) | `LP5912_5V0` | 5.0 V | `LDO_LP5912_5V0`: `LP5912-5.0DRVR`, C2761351, 2,638 |

- **Pins read.** p3, "Pin Functions": OUT 1, NC 2, PG 3, EN 4, GND 5,
  IN 6, exposed thermal pad. NC may be left open or grounded; PG needs an
  external pull-up and is `optional`; EN has an internal 3 MOhm
  pull-down; the pad is to be grounded or left floating and is the
  `optional` pin `PAD` on pad 7. Checked from the table to the model and
  back.
- **Values used.** VIN 1.6 V to 6.5 V, IOUT up to 500 mA (p4); fixed
  outputs from 0.8 V to 5.5 V (section 5, p3).
- **Left out.** `LP5912-1.5DRVR`, `-1.2DRVR`, `-2.8DRVR`, `-3.0DRVR`,
  `-0.9DRVR`, `-1.0DRVR` and the `DRVT` reels: under 400 pieces each in
  the snapshot. Adding one is a new device with its `output_voltage` and
  one part; the pin table and land do not change.

## TLV755P family (ldo 0.1.3)

Added 2026-11-25. Table 4-1 (p3) gives each package its own pin numbers,
so each package is a pin table; only the DRV table is modelled.

| Family | Device | Output | Member included (part: MPN, LCSC candidate, snapshot stock) |
|---|---|---|---|
| TLV755P, WSON-6 (DRV) | `TLV75533P_DRV` | 3.3 V | `LDO_TLV75533PDRVR`: `TLV75533PDRVR`, C2861750, 15,654 |
| TLV755P, WSON-6 (DRV) | `TLV75512P_DRV` | 1.2 V | `LDO_TLV75512PDRVR`: `TLV75512PDRVR`, C2866903, 1,528 |
| TLV755P, WSON-6 (DRV) | `TLV75525P_DRV` | 2.5 V | `LDO_TLV75525PDRVR`: `TLV75525PDRVR`, C544744, 1,202 |

- **Pins read.** p3, Figure 4-4 and the DRV column of Table 4-1: OUT 1,
  NC 2 and 5, GND 3, EN 4, IN 6; "The thermal pad is internally connected
  to GND", so pad 7 is listed with pin 3 under `GND`. Checked from the
  table to the model and back.
- **`voltage_rating` is 5.5 V**, the recommended operating maximum of VIN
  (1.45 V to 5.5 V, section 5.3 on p4; the feature list on p1 says the
  same). Until 2026-11-25 the devices carried 6 V, which is the absolute
  maximum (section 5.1 on p4), so D001 would have passed a 5.8 V rail.
- **Values used.** Absolute maximum supply 6.0 V (p4); 1 uF or larger on
  IN and on OUT (p3).
- **Not the LP5912.** Both families use the same land, but pin 3 is GND
  here and PG there, and pin 5 is NC here and GND there. They are two
  families and never alternates.
- **Left out.** The DBV (SOT-23-5), DQN (X2SON-4) and DYD members are
  other pin tables on other lands. `TLV75533PDBVR` (C404027) has the
  deepest stock of the family, 116,994 in the snapshot; it needs a
  `TLV75533P_DBV` device and the DBV0005A land of pp44-46, which this
  package does not have. DRV members under 500 pieces (`TLV75530PDRVR`,
  `TLV75518PDRVR`, `TLV75515PDRVR`) are also left out.

## Land and LCSC part numbers for both families

All six parts use `son::TI_DRV0006A` (`son` 0.1.0, a new dependency),
TI drawing 4222173/D, printed on LP5912 pp35-37 and TLV755P pp48-50; see
`lib/son/docs/README.md` for the land, its coordinates and its paste
apertures.

No part here carries a `supplier lcsc` clause: a binding needs a row in
`tools/sourcing_data/lcsc_map.json` and a frame row with reviewed evidence
in `tools/sourcing_data/jlc_frames.json`, and neither exists. The candidate
numbers and stock are from the local jlcparts snapshot of 2026-11-25, which
has no manufacturer field; the part pages were not read. The preview board
input and build for these candidates is `tools/frame_boards/demand-batch-2/`;
it has not been previewed.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `diodes-ap2112.digest.md` | `diodes-ap2112.pdf` | draft |

## ADP150 source checked 2026-12-17

| Evidence | Ordering codes | Edition and pages | Document | SHA-256 |
|---|---|---|---|---|
| [adi-adp150.evidence.md](adi-adp150.evidence.md) | `ADP150AUJZ-3.3-R7` | Current publisher link | [Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/ADP150.pdf) | Revision may change |
| [adi-adp150.evidence.md](adi-adp150.evidence.md) | `ADP150AUJZ-3.3-R7` | Rev. D, August 2020, 19 pages | [LCSC](https://datasheet.lcsc.com/datasheet/pdf/564bce851d4b7319dbfc8b10ed5b0798.pdf?productCode=C658749) | `65e03524399787163c36e92c857c5d77e4ecdfd637d2a235b54185f94a02daf6` |

Direct manufacturer PDF retrieval failed. The technical source is
the Analog Devices ADP150 data sheet distributed by LCSC. Its title,
revision, pin table, package drawing and ordering rows were checked.
The [ADI terms, section 2.3(a)](https://www.analog.com/en/who-we-are/legal-and-risk-oversight.html) restrict redistribution.
LIBRARY.md section 2 condition 1 applies. No third-party CAD is used.

## Candidate evidence received 2026-12-26 UTC

The linked records identify the local reading copies, publisher links,
editions, applicable pages, hashes and land decisions. PDF redistribution
rights have not been established, so only the records are included.

- [MIC5219-3.3YM5](micrel-mic5219.evidence.md) · M0371-061809 pp. 2, 13 · <https://ww1.microchip.com/downloads/en/DeviceDoc/mic5219.pdf> SHA-256 `b36f990c91d40c48f6ed8e7c29a200860419471fc635a6632ddd58208075aede`

## SOT23-5L candidate

[st-ld3985.evidence.md](st-ld3985.evidence.md) LD3985M33R · DocID9587 Rev 17 · <https://www.st.com/resource/en/datasheet/ld3985.pdf> · d909f94a6b4df434f9590fe0ffe423f9ad8fe9c877c95327e0fa6e651e75ddb6

Private reading copy only, redistribution rights unverified.
Check output capacitor stability and obtain corrected lead thickness.

## Additional exact orders in the local 0.2.7 candidate

Reading copies for the TI additions are private inputs. Redistribution
rights have not been established. This is an explicit departure from the
PDF size defaults. Each record cites physical pages and source metadata.
URLs identify the documents reported by the supplied records. No live
verification, stock, substitution, assembly or lifecycle guarantee is
implied. The existing Diodes PDF remains unchanged.

For all these orders drive pin 3 high to enable and low to shut down.
Budget VIN above VOUT by worst-case dropout at load and temperature.
Derate the current for dissipation. Estimate P = (VIN - VOUT) IOUT +
VIN IGND and TJ = TA + P thetaJA using the actual board. Treat the
quoted thermal data as reference conditions. Check capacitance after
DC bias, tolerance, ageing and temperature. Use short returns and
verify startup, output prebias, discharge and loss of input. D001
does not check these constraints or enforce floating pins. The DBV
drawings share a top view with 1 upper left, y down, 0.95 pitch,
2.60 between rows, 1.10 by 0.60 metal and R0.05. Use the rounded
sot lands with 0.05 mm NSMD expansion, a process choice. Reserve
1.45 mm height for both DBV5 and DBV6.
No external CAD was used.

- ap2112k-1v8.evidence.md and diodes-ap2112.pdf cover AP2112K-1.8TRG1, DS39724 Rev. 2-2 June 2017 <https://www.diodes.com/datasheet/download/AP2112.pdf> SHA-256 `ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f`.
- ti-lp2980-n.evidence.md covers LP2980AIM5-3.3/NOPB, SNOS733R February 2025 <https://www.ti.com/lit/ds/symlink/lp2980-n.pdf> SHA-256 90963cebfc469733dcd1e906c4aa8d3226ea183862f2c04f29cdf9d870977af0.
- ti-lp2992.evidence.md covers LP2992AIM5-2.5/NOPB, LP2992ILD-5.0/NOPB, SNVS171L February 2025 <https://www.ti.com/lit/ds/symlink/lp2992.pdf> SHA-256 2c240dff2d391d67c23cd56246f9f7e9b0c2b9c8a387cf9d96c47f23b4d09ed1.
- ti-tps721.evidence.md covers TPS72118DBVR, SLVS352C March 2006 <https://www.ti.com/lit/ds/symlink/tps721.pdf> SHA-256 aa610b678cccff29432cc8359b0a0bf791d17069c965512db328b6238dbfad26.
- ti-tps730.evidence.md covers TPS73001DBVT, TPS73018DBVT, TPS73033DBVT, SBVS054K June 2025 <https://www.ti.com/lit/ds/symlink/tps730.pdf> SHA-256 ba08deb68c80cc8708f9b93430fd088490cea7b5c8da5579e334552edd7adbd0.
- ti-tps731.evidence.md covers TPS73125DBVR, SBVS034P April 2026 <https://www.ti.com/lit/ds/symlink/tps731.pdf> SHA-256 b1e63111fa3c1bb1de65ce4872f484dc96f4a2d280ae225d8484313404db19fb.
- ti-tps760.evidence.md covers TPS76030DBVT, SLVS144D May 2001 <https://www.ti.com/lit/ds/symlink/tps760.pdf> SHA-256 0307a6a83756359ffebd86eb1df3027ddc14ca959d27857180d13eab1a148dd8.
- ti-tps763.evidence.md covers TPS76301DBVT, SLVS181K December 2025 <https://www.ti.com/lit/ds/symlink/tps763.pdf> SHA-256 127f071e72d70ec459d088a1d420c8c9ccbb96741ab76a3e2f6501efc9f2d01f.
- ti-tps7a24.evidence.md covers TPS7A2430DBVR, SBVS386E September 2022 <https://www.ti.com/lit/ds/symlink/tps7a24.pdf> SHA-256 b641cd52f4f5f0337e2d606fbbcc1bf4e4c36c928eb7f9abbf6f0e6a3468eb3d.

### Mechanical and thermal limits for layout

- Reserve 1.40 mm plus assembly margin for both AP2112K orders.
  DS39724 p. 14 gives stand-off J and mould thickness K separately.
  The 1.8 V land uses their stacked maxima. The 3.3 V order retains
  SOT5P95X290X160N. Its historical outline and generated height
  records misread K as total height. The STEP depicts 0.05 + 1.25 =
  1.30 mm and understates worst-case clearance by 0.10 mm. Disregard
  its maximum-envelope claim pending separate review.
- Reserve 1.45 mm plus assembly margin for TPS73001DBVT. Its 1.20 mm
  model illustrates the 1.10 mm reference moulding.
- LP2992ILD-5.0/NOPB requires a board-level plated via array in the
  grounded DAP copper to other ground planes (SNVS171L p. 23).
  The footprint omits the array. Qualify vias and stencil before use.
