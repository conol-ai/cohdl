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
