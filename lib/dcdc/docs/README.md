# DCDC source manifest

Audited on 2026-08-05. The PDF is stored byte-for-byte as downloaded; it
was not regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `jw5033s.pdf` | `JW5033S` / `DCDC_JW5033S` | Joulwatt JW5033S, SOT-23-6, 3.8V/2A sync buck — datasheet from Joulwatt | Joulwatt (via authorized distributor SZLCSC, part C324577) | `a391630b450176f2280eb662e152ba28ecd1ee9ed39da7fa5b0270b467b3e3f0` |
| `sgm6029.pdf` | `SGM6029` / `DCDC_SGM6029C` | SGMICRO SGM6029, WLCSP-0.74x1.09-6B, Rev. A.1 (November 2022) | <https://www.sg-micro.com/product/SGM6029> | `79d7e25abc3acfd18ab9c394e082663e07dc169151b4bfe0314c13510ced63e0` |
| `ti-lmr33640.pdf` | `LMR33640` / `DCDC_LMR33640ADDAR` | TI LMR33640, SNVSB99C, 8-pin HSOIC (DDA), Oct 2019, revised Nov 2020, 44 pages | <https://www.ti.com/lit/ds/symlink/lmr33640.pdf> | `d167da6e9f16f5fa3f32b0eded19c2aaa7617461128d162c9ab9cb8d3a78ee44` |
| `ti-lmr51610.pdf` | `LMR51610` / `DCDC_LMR51610YFDBVR` | TI LMR51606 and LMR51610, SLUSEY1B, 6-pin SOT-23 (DBV), Jun 2023, revised Dec 2023, 35 pages | <https://www.ti.com/lit/ds/symlink/lmr51610.pdf> (retrieved 2026-12-10) | `3bcfb87d2af56a0962d3ec02850836579d2c979086282d793800cf60f1ed3567` |
| `ti-tps54560.pdf` | `TPS54560` / `DCDC_TPS54560DDA` | TI TPS54560, SLVSBN0C, 8-pin HSOP (DDA), Mar 2013, revised 2025, 51 pages | <https://www.ti.com/lit/ds/symlink/tps54560.pdf> | `b415db3f04e3f68133fcba4ea14b03fb2b2c37d2829babbd01b0563c223f87b3` |
| `ti-tps563201.pdf` | `TPS563201` / `DCDC_TPS563201DDCR` | TI TPS563201 and TPS563208, SLVSD90B, 6-pin SOT-23 (DDC), Dec 2015, revised Sep 2024, 30 pages | <https://www.ti.com/lit/ds/symlink/tps563201.pdf> (retrieved 2026-12-10) | `febf49b5db77946430756d8031787d51da635899ac73c150beb0e69a0c12930d` |

SHA-256 checksums:

```text
a391630b450176f2280eb662e152ba28ecd1ee9ed39da7fa5b0270b467b3e3f0  jw5033s.pdf
79d7e25abc3acfd18ab9c394e082663e07dc169151b4bfe0314c13510ced63e0  sgm6029.pdf
d167da6e9f16f5fa3f32b0eded19c2aaa7617461128d162c9ab9cb8d3a78ee44  ti-lmr33640.pdf
3bcfb87d2af56a0962d3ec02850836579d2c979086282d793800cf60f1ed3567  ti-lmr51610.pdf
b415db3f04e3f68133fcba4ea14b03fb2b2c37d2829babbd01b0563c223f87b3  ti-tps54560.pdf
febf49b5db77946430756d8031787d51da635899ac73c150beb0e69a0c12930d  ti-tps563201.pdf
```

## Retrieval notes

Both TI documents added on 2026-12-10 (`ti-lmr51610.pdf`, `ti-tps563201.pdf`)
carry a `/CreationDate` later than the revision their sheet prints — 2025-11-02
and 2026-12-10 respectively, against "revised December 2023" and "revised
September 2024" — because TI re-renders its PDFs with iText on download. The
revision in the table is the one printed in the page header, not the file's
creation stamp.

Joulwatt's site does not serve the datasheet at a stable public URL. The
manufacturer-authored document (R0.88, 2019-03-19) was retrieved from the
authorized distributor SZLCSC (part C324577).

The SGM6029 document was downloaded from the official SGMICRO product-page
asset on 2026-08-07:
<https://www.sg-micro.com/rect/assets/3323f5dc-718f-4b81-b820-398ddb702989/SGM6029.pdf>.
The access token appended by the product page is intentionally omitted because
it is transient; the asset UUID and checksum identify the retrieved document.
Its package page specifies the 2x3, 0.35 mm-pitch WLCSP and a 0.217 mm nominal
solder-ball diameter. The recommended PCB land is 0.17 to 0.19 mm; the public
footprint uses a 0.19 mm drawn land. The datasheet top view was preserved
without mirroring: row A is above row C and A1 is the upper-left land.

## LMR36520 family (dcdc 0.1.2)

Added 2026-11-25 from `ti-lmr36520.pdf`: Texas Instruments LMR36520,
SNVSBF0C, September 2019, revised November 2025, 41 pages, retrieved from
<https://www.ti.com/lit/ds/symlink/lmr36520.pdf> on 2026-11-25, SHA-256
`c5be6bd4f8a480f1dc9a6bea9469e7ab8867a0c83341c1a1f9c153bc015db09b`.

| Family | Device | Members included (part: MPN, LCSC candidate, snapshot stock) |
|---|---|---|
| LMR36520, HSOIC-8 (DDA) | `LMR36520` | `DCDC_LMR36520ADDAR`: `LMR36520ADDAR`, C2879422, 2,519; `DCDC_LMR36520FADDAR`: `LMR36520FADDAR`, C1858395, 7,970 |

- **Membership.** The Device Comparison Table (p3) lists exactly these
  two orderable members: both 2 A and 400 kHz, the "F" member with forced
  PWM. The pin table is the same and no pin changes function, so they are
  two parts of one device.
- **Pins read.** p4, Figure 5-1 and Table 5-1: PGND 1, VIN 2, EN 3, PG 4,
  FB 5, VCC 6, BOOT 7, SW 8, thermal pad. EN must not float; PG may be
  left open (`optional`); FB must not float or be grounded; VCC takes a
  1 uF capacitor and no load; BOOT takes 100 nF to SW. The thermal pad
  must go to a ground plane and is not an electrical interconnect: it is
  the `required` pin `PAD` on pad 9. Checked from the table to the model
  and back.
- **Values used.** VIN 4.2 V to 65 V (p5).
- **Land.** `TI_DDA0008B`, in this package: TI drawing 4214849/B
  (09/2025), outline p38, board layout p39, stencil p40. 8X 1.55 x 0.6 mm
  lands, 1.27 mm pitch, 5.4 mm between row centres. Pin 1 is at the upper
  left, (-2.7, -1.905) mm; the drawing's +y is negated.
- **Thermal pad land, recorded deviation.** TI draws a solder-mask-defined
  pad: 2.95 x 4.9 mm metal (note 9: the metal size may vary) under a
  2.71 x 3.4 mm mask opening. The land is the 2.71 x 3.4 mm opening as
  copper with no mask expansion, so the exposed metal and the paste (the
  2.71 x 3.4 mm aperture, 100% at 0.125 mm) are TI's, and the copper under
  the mask is left to layout. The optional 0.2 mm vias are not in the
  land.
- **Courtyard.** 7.5 x 5.5 mm: 0.25 mm beyond the 6.95 mm copper across
  the rows and beyond the 5.0 mm maximum body length.
- **Left out.** `TPS62933DRLR` (C3200405) was on the same demand list at one
  design and is not modelled yet. `LMR33640ADDAR` was listed here as
  undecided because its sheet prints two DDA drawings; that is settled in
  the LMR33640 section below — the lead lands are identical in both and only
  the thermal-pad mask opening differs — and the part is now modelled.

### LCSC part numbers (not bound)

No part here carries a `supplier lcsc` clause: a binding needs a row in
`tools/sourcing_data/lcsc_map.json` and a frame row with reviewed evidence
in `tools/sourcing_data/jlc_frames.json`, and neither exists. The candidate
numbers and stock are from the local jlcparts snapshot of 2026-11-25, which
has no manufacturer field; the part pages were not read. The preview board
input and build for these candidates is `tools/frame_boards/demand-batch-2/`;
it has not been previewed.

## LMR33640 family (dcdc 0.1.3)

Added 2026-12-04 from `ti-lmr33640.pdf`: Texas Instruments LMR33640,
SNVSB99C, October 2019, revised November 2020, 44 pages, 2,626,223 bytes,
retrieved from <https://www.ti.com/lit/ds/symlink/lmr33640.pdf> on
2026-12-04, SHA-256
`d167da6e9f16f5fa3f32b0eded19c2aaa7617461128d162c9ab9cb8d3a78ee44`.

| Family | Device | Members included |
|---|---|---|
| LMR33640, HSOIC-8 (DDA) | `LMR33640` | `DCDC_LMR33640ADDAR`: `LMR33640ADDAR` (400 kHz) |

- **Membership.** p3 lists two orderable members, LMR33640ADDAR and
  LMR33640DDDAR, identical except that the "A"/"D" letter fixes the
  switching frequency at 400 kHz or 1 MHz (p3, p34). The frequency is not
  pin-selectable and no pin changes function, so they are two parts of one
  device. Only the 400 kHz member is modelled.
- **Pins read.** p4, Figure 6-1 and Table 6-1: PGND 1, VIN 2, EN 3, PG 4,
  FB 5, VCC 6, BOOT 7, SW 8, thermal pad. Same order and same semantics as
  the LMR36520 in this package; the pin table was checked row by row rather
  than assumed from that resemblance. PG is open drain and may be left
  open; EN must not float; VCC takes 1 uF and no load; BOOT takes the
  bootstrap capacitor to SW; the pad must reach a ground plane and is not
  an electrical interconnect, so it is `passive` on pad 9.
- **Values used.** VIN 3.8 V to 36 V, VOUT 1 V to 24 V, IOUT 0 to 4 A,
  junction temperature -40 to 125 C for recommended operation (p5).
- **Land, and the two drawings that delayed this part.** The sheet carries
  DDA0008B (4214849/B, 09/2025) on pp41-44 and DDA0008J on the
  addendum pages. Read side by side, the lead lands are identical in both:
  8X 1.55 x 0.6 mm on a 1.27 mm pitch, 5.4 mm between row centres, the same
  body and the same 1.7 mm maximum height. They differ in one number only:
  the solder-mask opening over the thermal pad, 2.71 x 3.4 mm in B against
  2.6 x 3.1 mm in J, over the same 2.95 x 4.9 mm metal (note 9). The shared
  footprint `TI_DDA0008B` encodes B, so a part from a J-revision lot gets
  slightly more exposed thermal metal than its drawing asks for and the
  lead joints are unaffected. That is recorded rather than papered over.
- **Reuse.** No new footprint: `TI_DDA0008B` is the drawing both parts
  print and it is in this package.

## TPS54560 (dcdc 0.1.3)

Added 2026-12-04 from `ti-tps54560.pdf`: Texas Instruments TPS54560,
SLVSBN0C, March 2013, revised 2025, 51 pages, 2,472,508 bytes, retrieved
from <https://www.ti.com/lit/ds/symlink/tps54560.pdf> on 2026-12-04,
SHA-256 `b415db3f04e3f68133fcba4ea14b03fb2b2c37d2829babbd01b0563c223f87b3`.

| Family | Device | Members included |
|---|---|---|
| TPS54560, HSOP-8 (DDA) | `TPS54560` | `DCDC_TPS54560DDA`: `TPS54560DDA` |

- **Pins read.** p4: BOOT 1, VIN 2, EN 3, RT/CLK 4, FB 5, COMP 6, GND 7,
  SW 8, thermal pad. This is a different pin map from the LMR33640 in the
  same package — no PG, no VCC, and a COMP output instead — so it is its
  own device, not a member of that one. The pad must be electrically
  connected to GND for proper operation (p4), which is why it is
  `power_in` here and `passive` on the LMR33640.
- **Values used.** VIN 4.5 V to 60 V, IOUT 0 to 5 A, junction temperature
  -40 to 150 C (p5). Switching frequency is set by a resistor on RT/CLK and
  spans 100 kHz to 2.5 MHz; the same pin takes an external clock above the
  PLL threshold, so no pin is optional and no variant is implied.
- **Land.** pp49-51 print the same package drawing as the other two parts
  here, 4214849/B (09/2025): 8X 1.55 x 0.6 mm lands, 1.27 mm pitch, 5.4 mm
  between row centres, thermal pad 2.95 x 4.9 mm metal under a 2.71 x 3.4 mm
  mask opening. `TI_DDA0008B` is reused unchanged, and the drawing number
  is the evidence that it is the right copper rather than a same-pin-count
  guess.

## LMR51610 and TPS563201 (dcdc 0.2.7)

Added 2026-12-10 from `ti-lmr51610.pdf` (SLUSEY1B, June 2023, revised
December 2023, 35 pages, retrieved from
<https://www.ti.com/lit/ds/symlink/lmr51610.pdf>, SHA-256
`3bcfb87d2af56a0962d3ec02850836579d2c979086282d793800cf60f1ed3567`) and
`ti-tps563201.pdf` (SLVSD90B, December 2015, revised September 2024, 30 pages,
retrieved from <https://www.ti.com/lit/ds/symlink/tps563201.pdf>, SHA-256
`febf49b5db77946430756d8031787d51da635899ac73c150beb0e69a0c12930d`).

| Family | Device | Members included (part: MPN) |
|---|---|---|
| LMR51606 and LMR51610, SOT-23-6 (DBV) | `LMR51610` | `DCDC_LMR51610YFDBVR`: `LMR51610YFDBVR` |
| TPS563201 and TPS563208, SOT-23-6 (DDC) | `TPS563201` | `DCDC_TPS563201DDCR`: `TPS563201DDCR` |

- **Membership.** The LMR516xx Device Comparison Table (p3) lists eight
  order codes: 0.6 A or 1 A, 400 kHz or 1.1 MHz, and PFM or FPWM, all
  adjustable and all in DBV with the same pin numbers. One device serves
  the table; the code this design asks for, `LMR51610YFDBVR`, is 1 A at
  1.1 MHz in FPWM. The other seven are not alternates: frequency and
  light-load mode change ripple and light-load efficiency, which are design
  choices, not sourcing substitutions. TPS563208 is the same story — the
  TPS563201 sheet documents both, pin- and land-identical, differing only in
  forced continuous conduction — and is likewise not an alternate.
- **Pins read.** LMR51610 p3: CB 1, GND 2, FB 3, EN 4, VIN 5, SW 6 with the
  0.8 V reference (p13). TPS563201 p3, Table 4-1: GND 1, SW 2, VIN 3, VFB 4,
  EN 5, VBST 6 with a 0.1 uF bootstrap capacitor. Both differ from the
  JW5033S in this package only in pin names, but different limits and output
  currents (17 V / 3 A against 18 V / 2 A) keep them separate devices.
- **Values used.** LMR51610: VIN 4 V to 65 V, 1 A, junction temperature
  -40 to 150 C (p4). TPS563201: VIN 4.5 V to 17 V, 3 A, -40 to 125 C (p4).
- **Land, TPS563201.** pp25-27 print DDC0006A, drawing 4214841/E (08/2024),
  whose own EXAMPLE BOARD LAYOUT (p26) is 6X 1.1 x 0.6 mm lands on a 0.95 mm
  pitch with the rows (2.7) mm apart and a 1.1 mm maximum body height.
  `FP_TI_DDC0006A` follows it, and `models/FP_TI_DDC0006A.step` is the
  drawing's own body. Measured on the rendered page at 600 dpi, the six lands
  are 311 x 171 px on a 265 px pitch with 753 px between the row centres, and
  the pitch fixes the scale at 278.8 px/mm — 1.10 x 0.60 mm, 0.95 mm and
  2.70 mm, which is what the callouts print.
- **Land, LMR51610.** pp32-34 print DBV0006A, drawing 4214840/G (08/2024) —
  the drawing the `load-switch` package lands the TPS22918 on: 6X 1.1 x
  0.6 mm, 0.95 mm pitch, rows 2.6 mm apart, 1.45 mm maximum height. The land
  is declared here (`FP_TI_DBV0006A`) rather than referenced from that
  package, because a dependency on `load-switch` does not resolve: its own
  sources name `son`'s footprints, and a dependent's declaration check reads
  the dependency's sources without the further package in scope, so
  `every_shipped_component_library_has_consistent_part_footprints` fails with
  three `E202 unknown footprint son::TI_DRV0006A`. The land, its pad and its
  body are what the drawing prints, and the body file is byte-identical to
  the one in `load-switch`.
- **Courtyard.** `FP_TI_DDC0006A`: 4.2 x 3.05 mm — 0.20 mm beyond the 3.80 mm
  copper across the rows; y is the sheet's body-length maximum (DDC0006A
  4214841/E, p25: 3.05 max / 2.75 min). `FP_TI_DBV0006A`: 4.1 x 3.05 mm —
  0.20 mm beyond the 3.70 mm copper; y is likewise the body-length maximum
  (DBV0006A 4214840/G, p32: 3.05 max / 2.75 min).
- **Left out.** The TPS563201 sheet documents only TPS563208 beside it (p1,
  Device Information: ECO against FCCM), so no third member is implied. The
  LMR516xx codes not declared are listed above under membership; none of them
  is a sourcing substitution for `LMR51610YFDBVR`. `TPS563201DDCT` (250-piece
  SMALL T&R) is not declared: same DDC die as DDCR, packing only; whether to
  add it as a second part or an alt is left to the package owner.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `jw5033s.digest.md` | `jw5033s.pdf` | draft |
| `sgm6029.digest.md` | `sgm6029.pdf` | draft |
| `ti-lmr33640.digest.md` | `ti-lmr33640.pdf` | draft |
| `ti-tps54560.digest.md` | `ti-tps54560.pdf` | draft |

## TRACO Power modules (dcdc 0.3.0 candidate)

The exact order tables, local filenames, distributor URLs, manufacturer
reference URLs, printed revisions, hashes, pin maps and drawing derivations
are in the linked records. The copies were checked offline. Current
manufacturer binaries and distributor authorization were not verified.
The PDF shipping exception here is a private-review restriction because
redistribution rights are unestablished. No prohibition by the manufacturer
is inferred. No vendor CAD was supplied or redistributed.

- [TMR 6](traco-tmr6.evidence.md) covers seven isolated variants on
  `FP_TRACO_TMR6`. The [2023 sheet](https://datasheet.octopart.com/TMR6-2411-Traco-Power-datasheet-181400475.pdf)
  supplies the centre datum and height limits on p4. The [2022 sheet](https://static.chipdip.ru/lib/063/DOC027063802.pdf)
  confirms lead orientation. Remote (3) refers to −Vin (1), open for on,
  2–4 mA for off, internal 1 kΩ (2023 p3). Keep NCs open and input and
  output returns separate. Check row fit and the 1.40 ±0.05 mm finished
  hole budget. The package excludes 0512, 0513 and 0523 because their
  rated secondary voltages trigger D001. The generated model omits end
  support detail.
- [TSR 1](traco-tsr1.evidence.md) covers nine common-ground variants on
  `FP_TRACO_TSR1`. The generated model covers the portion above the board.

For both families keep unrelated routing out from under the body, following
a separate report of the 2026-10-08 sheets p4. The historical drawings give
no layer-specific exclusion polygon. Neither courtyard enforces routing.
Hole and annulus choices need fabrication review. No substitution between
these families or supplier bindings are implied.

## TRACO Power link coverage

The manufacturer's reference locations come from the existing records.
Only the historical mirror copies have recorded checksums. A checksum here
belongs to the named copy, never to the current endpoint.

- `traco-tmr6.evidence.md` TMR 6-0511, TMR 6-1222, TMR 6-2411, TMR 6-2413, TMR 6-2415, TMR 6-2419, TMR 6-2422 — [family reference](https://www.tracopower.com/sites/default/files/products/datasheets/tmr6_datasheet.pdf)
- `traco-tmr6.evidence.md` TMR 6-0511, TMR 6-1222, TMR 6-2411, TMR 6-2413, TMR 6-2415, TMR 6-2419, TMR 6-2422 — [2023 copy](https://datasheet.octopart.com/TMR6-2411-Traco-Power-datasheet-181400475.pdf) `86980c7f01de4151778a5650cf1e9ab4514b2e4cf8a9c66a69a0cc1363e887d9`
- `traco-tsr1.evidence.md` TSR 1-2412, TSR 1-2415, TSR 1-24150, TSR 1-2418, TSR 1-2425, TSR 1-2433, TSR 1-2450, TSR 1-2465, TSR 1-2490 — [family reference](https://www.tracopower.com/sites/default/files/products/datasheets/tsr1_datasheet.pdf)
- `traco-tsr1.evidence.md` TSR 1-2412, TSR 1-2415, TSR 1-24150, TSR 1-2418, TSR 1-2425, TSR 1-2433, TSR 1-2450, TSR 1-2465, TSR 1-2490 — [2022 copy](https://static.chipdip.ru/lib/346/DOC032346835.pdf) `263758a5e4b48433fafabb9ef3b324b9c0ecce56b41f53d9187c8de668ce3c8a`

## Murata Power Solutions SIP modules

Historical manufacturer-authored sheets supplied through mirrors. No
direct manufacturer PDF URL, current issue, mirror authorization or
redistribution grant could be established offline. The sheets print
`www.murata-ps.com/support` for support. No manufacturer download is
inferred. Keep both PDFs private pending rights review, a departure from
the default shipping table. No vendor CAD used. These are catalog entries,
with no stock, current certification or sourcing claims.

- [MEJ2](murata-mej2.evidence.md) MEJ2D1212SC, MEJ2D1515SC, MEJ2S0303SC — [DigiKey mirror](https://media.digikey.com/pdf/Data%20Sheets/Murata%20PDFs/MEJ2.pdf) `aac0310506f033c96d8130ae81e4864bb163ae7d5a9adfeebb2a0abc0c9d0075`
- [MEV3](murata-mev3.evidence.md) MEV3S0505SC, MEV3S1209SC — [Octopart mirror](https://datasheet.octopart.com/MEV3S1215SC-Murata-Power-Solutions-datasheet-82474832.pdf) `77367594b93e0918c1e77bfc1dfe3660d0fbab7dd3b5489c7ba8a2e89738265e`

### SIP assembly assumptions for both Murata series

Use 1.12 ±0.03 mm finished plated holes, within the p7 limits of
1.00–1.15 mm. Require hole centres within 0.05 mm radially after
registration (MEJ2 shows a diameter 0.10 position zone). The two
drawings give the same maximum lead section, 0.55 × 0.30 mm. Its half
diagonal is below 0.314 mm. With the minimum process hole, allow at most
0.17 mm radial lead residual after aligning the **whole** row.
The budget leaves 0.545 − 0.05 − 0.17 − 0.314 = 0.011 mm. A radial
0.25 mm residual would fail this conservative budget. Gauge the row
and qualify actual insertion, plating and solder fill before fabrication.

Copper is our choice, 1.85 mm square at 1 and round elsewhere.
Nominal ring 0.365 mm, adjacent gap 0.69 mm, direct 2–5 gap 5.77 mm.
At 1.15 mm finished and 0.05 eccentricity the geometric ring is
0.30 mm before etch allowance. Verify drill compensation and annulus.
The silk marks orientation. The courtyards reserve assembly space.
Neither enforces routing exclusions. Keep unrelated routing clear beneath
the body and check creepage, clearance, isolation, thermal limits and
underside clearance including solder separately. No exposed pad, paste,
thermal vias or extra mechanical holes. Review both the primary and the
isolated secondary. D001 applies the input ceiling to every annotated
net, including negative rail magnitudes expressed as unsigned voltages.

### TI RVQ power modules

Offline copies dated 2026-12-24 by their source records. Both have
39 pages and the 2026-09-18 option addendum. Redistribution permission
is unconfirmed, so the section 2 exception keeps only evidence records.
See [RVQ assembly and application limits](rvq0042a.md).

- [ti-lmz04.evidence.md](ti-lmz04.evidence.md) LMZ31704RVQT, SLVSBV8E (February 2020), <https://www.ti.com/lit/ds/symlink/lmz31704.pdf> `ef368b42c2f94fd61487efb6eb752585523f7993c41150d7ea91bd6e6eae868c`
- [ti-lmz07.evidence.md](ti-lmz07.evidence.md) LMZ31707RVQT, SLVSBV7E (February 2020), <https://www.ti.com/lit/ds/symlink/lmz31707.pdf> `fc60e7b5f1922953dbf5992150bcafc1baced36e79b7924625380621100da585`

### Inverting converter, synchronous buck and integrated buck module

These records use private offline copies identified by the adjacent
source metadata dated 2026-12-24. Section 2 condition 1 applies to PDF
redistribution under the end notices cited individually below. Review
rights before publication. No supplier or substitution claim.
The D001 input rating applies to every annotated net. Check switch-node
stress, negative feedback and all control limits separately.

- [ti-lm2611.evidence.md](ti-lm2611.evidence.md) LM2611AMF/NOPB, SNOS965J (December 2015), <https://www.ti.com/lit/ds/symlink/lm2611.pdf> `870a9fb2a10458ec9e426c29d6dad0ff78f95df4148095c3735bf0c7e2d53f7a`
- [ti-tlv62565.evidence.md](ti-tlv62565.evidence.md) TLV62565DBVT, SLVSBC1D (October 2016), <https://www.ti.com/lit/ds/symlink/tlv62565.pdf> `acec9293334c09b585b5f5a8f0ac901aa64b65a2a7b06a3b54c6b9018b5de543`
- [ti-tps846.evidence.md](ti-tps846.evidence.md) TPS84620RUQR, SLVSA43F (April 2018), <https://www.ti.com/lit/ds/symlink/tps84620.pdf> `291fe4d873f0d613596f0f242599a76be233b661272e2c6a9d25f962f1d365df`

The two DBV codes share the existing five-lead land in `logic`.
For the RUQ module, follow the [mandatory copper instructions](ruq0047a.md).

## TPS53126PW

[ti-tps53126.evidence.md](ti-tps53126.evidence.md) | Texas Instruments TPS53126PW | SLUS909B (2014-08), addendum 2025-11-10 | <https://www.ti.com/lit/ds/symlink/tps53126.pdf> | SHA-256 f56f8ad436c4bcf9cedba14102a765f42549cca4d2166cbc2d4824dae3218ae5

Offline copy only. TI's reproduction restriction on PDF page 36 applies
(LIBRARY.md section 2, condition 1). No PDF or external CAD is included.

## TRACO Power TEL 8WI and TVN 3

Use only the single-output variants below. See each record for page
references, exact pin assignments, revision differences, fit budgets
and application limits. Order codes identify rows in the cited revisions.
Confirm current availability separately. Both [models](drawn-outline.evidence.md) cover
the above-board envelope. Reserve additional space for the tails on the
opposite side. Verify hole fit, solder fill and support before assembly.
Keep the full underside clear within the documented tolerance envelopes.
The dot marks pin 1. Reserve space beyond the courtyard for the reference.

Keep TEL pins 7 and 8 open. **Never connect TVN pins 9 or 12 to a
circuit.** Reserve TVN sites 10 and 11 for seating. TVN 3-0913 and
TVN 3-0915 remain on hold because D001 rejects their rated outputs.
Each checksum below belongs only to its named offline copy.

- [traco-tel8wi.evidence.md](traco-tel8wi.evidence.md) TEL 8-2410WI, TEL 8-2413WI, TEL 8-2415WI — [manufacturer reference](https://www.tracopower.com/sites/default/files/products/datasheets/tel8wi_datasheet.pdf)
- `traco-tel8wi.evidence.md` TEL 8-2410WI, TEL 8-2413WI, TEL 8-2415WI — [2024-02-07 LCSC copy](https://datasheet.lcsc.com/datasheet/pdf/f71e13fb4130ca1c18024abc36563cf5.pdf) `3f932d901707748b640dce9af72c35ef6a94311ac4560012265935b0c8825f77`
- [traco-tvn3.evidence.md](traco-tvn3.evidence.md) TVN 3-0911 — [manufacturer reference](https://www.tracopower.com/sites/default/files/products/datasheets/tvn3_datasheet.pdf)
- `traco-tvn3.evidence.md` TVN 3-0911 — [2025-08-07 ChipDip copy](https://static.chipdip.ru/lib2/a/888/DOC066888279.pdf) `ee96075f59be730082438518bac1b21b46cdfed3ec6cc072299b1932bf8b6e4f`
- `traco-tvn3.evidence.md` TVN 3-0911 — [2024-02-07 Octopart comparison](https://datasheet.octopart.com/TVN3-1210-Traco-Power-datasheet-179777502.pdf) `d5b3e2e32c5613805e58e1ae0431e3e9aa38dd05c8e99b8cd3877976c13a1466`
- `traco-tvn3.evidence.md` TVN 3-0911 — [2023-09-21 LCSC comparison](https://datasheet.lcsc.com/datasheet/pdf/49677987b849c900c73d4015e50b2be2.pdf?productCode=C5971026) `9db77121761846390c56a4ba057dc5d13cc642a547f8a14cd2e142b83519a801`

The supplied 2026-12-28 retrieval records show HTTP 403 at the
manufacturer endpoints. These are manufacturer-authored sheets examined
offline from the listed mirrors. Distributor authorization and PDF
redistribution rights remain unverified. The copies were provided only
for private review. The size tests in LIBRARY.md section 2 do not exclude
them, and no explicit vendor prohibition has been established. Keeping
only evidence records here requires maintainer review before publication.
No exception or licence grant is assumed. No external CAD is included.
