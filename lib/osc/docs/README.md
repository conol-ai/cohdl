# Oscillator source manifest

Retrieved and audited on 2026-07-30 and 2026-08-05. The PDFs are stored
byte-for-byte as downloaded; none was regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `abracon-abm8.pdf` | `ABM8-8.000MHZ-10-1-U-T`, `ABM8-25.000MHZ-B2-T`, `ABM8-32.000MHZ-10-1-U-T`, `ABM8-40.000MHZ-10-1-U-T`; ABM8 family package/land data also used by `ABM8-272-T3` | Abracon ABM8 family datasheet, revised 2020-07-29 | <https://abracon.com/Resonators/abm8.pdf> | `564ac331d8bf38b4ae1222444b0d9cfea3a6ba29148a8be906b2e0ffe40471d8` |
| `abracon-abm8-272-t3.pdf` | `ABM8-272-T3` | Abracon Source Control Drawing 456603 Rev. B, issued 2024-09-16 | <https://abracon.com/datasheets/ABM8-272-T3.pdf> | `aead22b6bd9d6f8ad4472352f70fce3ade633e90b9772ba80fabe8fd0856ae91` |
| `hosonic-e1sb.pdf` | `E1SB48E001G00E` and `E1SB40E001G00E` (MPN unverified) package, pin, and land data | Hosonic E1SB series specification, modified 2026-07-20 | <https://www.hosonic.com/Upload/FTP/P-C-S-E1SB.pdf> | `af74ec52f0d175cd03ff64cd71a926d839fe79b023a21a3e2c2b6bceb7b7e62b` |
| `abracon-abs07.pdf` | `ABS07-32.768KHZ-9-T` | Abracon ABS07 family datasheet, revised 2022-08-10 | <https://abracon.com/Resonators/ABS07.pdf> | `5b21d42d9ca704d86cfb8f1b93488f3f3671c55ca90f334aa66f931866277dd1` |

## Coverage and geometry

- The generic ABM8 ordering code table covers the exact 8.000 MHz, 10 pF,
  standard 0.80 mm maximum height, tolerance option 1 (plus/minus 10 ppm),
  stability option U (plus/minus 10 ppm), and `-T` tape-and-reel
  configuration. It covers the 32.000 MHz and 40.000 MHz parts the same way:
  the code is `ABM8 - <frequency>MHz - <load capacitance> - <operating temp> -
  <tolerance> - <stability> - <height> - <packaging>`, so `-10-1-U-T` is 10 pF,
  temperature blank (-10 to +60 degC), +/-10 ppm tolerance, +/-10 ppm
  stability, standard height, tape and reel. The sheet's note restricts option
  U to the blank, E and B temperature codes, which these take.
- The exact ABM8-272-T3 source-control drawing supplies its 12 MHz electrical
  configuration, 3.2 x 2.5 mm package, terminal map, revision, and packaging.
- ABM8 family page 2 supplies the recommended land pattern used by both
  footprints: 1.30 x 1.05 mm lands, a 1.00 mm horizontal inner gap, and a
  0.70 mm vertical inner gap.
- Both manufacturer drawings show terminals 1 and 3 as the crystal electrodes
  and terminals 2 and 4 as ground. The manufacturer warns that the package
  chamfer can appear at pin 1, 3, or 4 and has no electrical effect; the
  footprint marker therefore records nominal terminal orientation, not a
  guaranteed physical chamfer location.
- No separate manufacturer CAD files were used; the footprints are derived
  from the dimensioned manufacturer package and land-pattern drawings.
- SiFli's current
  [SF32LB52X hardware guide](https://wiki.sifli.com/en/hardware/SF32LB52B-E-G-J-HW-Application.html)
  identifies Hosonic `E1SB48E001G00E` as a certified 48 MHz selection with
  -6/+8 ppm tolerance, 8.8 pF load, and 22 ohm maximum ESR. Hosonic's E1SB
  series sheet supplies its 2.0 x 1.6 mm package, terminal map, and exact
  0.85 x 0.75 mm recommended lands with 0.50/0.30 mm inner gaps.
- The E1SB sheet defines no index mark. Its top and bottom views draw the
  pin-2 terminal (a lid ground) with a cut inner corner; the
  `FP_Crystal_SMD_2016_4Pin_E1SB` pin-1 dot sits at pad 1, not at that
  corner. Turning the part 90 degrees to match the cut corner to the dot
  would put the crystal electrodes (pins 1, 3) on the ground pads (2, 4); a
  180 degree turn is electrically harmless.
- Abracon's current catalog identifies `ABS07-32.768KHZ-9-T` as active with
  9 pF load, ±20 ppm tolerance, 70 kohm ESR, and -40 to +85 degC operation.
  ABS07 page 4 gives the 3.2 x 1.5 mm package and the recommended two-land
  pattern: 1.10 x 1.90 mm lands with a 1.40 mm inner gap.

All PDFs passed `pdfinfo`, Poppler text extraction, and full-page rendering.
The ABM8 package/land page, ABM8-272-T3 identity/electrical/mechanical pages,
Hosonic E1SB sheet, and ABS07 package/land page were visually inspected.

## ABM8 at 25, 32 and 40 MHz (2026-11-28)

| Part | MPN | Land | Evidence |
|---|---|---|---|
| `XTAL_ABM8_25MHZ` | `ABM8-25.000MHZ-B2-T` | `FP_Crystal_3225` | `abracon-abm8.pdf` option table and electrical table; Abracon parametric page for the part |
| `XTAL_ABM8_32MHZ` | `ABM8-32.000MHZ-10-1-U-T` | `FP_Crystal_3225` | `abracon-abm8.pdf` option table |
| `XTAL_ABM8_40MHZ` | `ABM8-40.000MHZ-10-1-U-T` | `FP_Crystal_3225` | `abracon-abm8.pdf` option table |

- All three use the existing `Crystal_4pad` device: terminals 1 and 3 are the
  electrodes, 2 and 4 ground, as the family sheet's terminal map shows.
- The 25 MHz code does not put its load capacitance in the capacitance field.
  `B` is the -20 to +70 degC temperature option and `2` the +/-20 ppm
  tolerance; the 18 pF load is the family's standard value, which the
  electrical table states as "18.0 pF Standard". Abracon's parametric page for
  the part (retrieved 2026-11-28) states the same four numbers: 18 pF,
  +/-20 ppm tolerance, +/-50 ppm stability, -20 to +70 degC. The page is a web
  page rather than a pinned document, so it is cited by URL and date and the
  numbers it agrees with come from the sheet.
- ESR from the sheet's table: 50 ohm at 20.000-29.999 MHz, 40 ohm at
  30.000-39.999 MHz, 35 ohm at 40.000-54.000 MHz. All three frequencies are in
  the family's 8.000-125.000 MHz range and in its fundamental band.
- `XTAL_ABM8_40MHZ` and `XTAL_40MHZ` are the same frequency in different
  packages: the Hosonic part is 2.0 x 1.6 mm on
  `FP_Crystal_SMD_2016_4Pin_E1SB`, this one is the ABM8 3.2 x 2.5 mm land.
  They share the device because the pin table is the same.
- `FP_Crystal_3225` and `FP_Crystal_SMD_3225_4Pin_3_2x2_5mm` carry identical
  geometry (1.30 x 1.05 mm pads at x = +/-1.15 mm, y = +/-0.875 mm, 4.1 x
  3.3 mm courtyard) and both descend from ABM8 family page 2. The new parts use
  `FP_Crystal_3225`; the duplication is recorded here rather than collapsed,
  because renaming a published footprint changes the content of a locked
  version.

## 40MHz (ESP32-S3 main crystal, Hosonic E1SB 2.0 x 1.6 mm 4-pad)

| Local file | Covered item | MPN | Note |
|---|---|---|---|
| `hosonic-e1sb.pdf` | `XTAL_40MHZ` | `E1SB40E001G00E` (unverified) | Package, terminal map and land (`FP_Crystal_SMD_2016_4Pin_E1SB`) from the E1SB series sheet p. 1. The MPN is patterned on `E1SB48E001G00E`; the sheet has no ordering-code key, so the part's existence, CL, tolerance and stability are not established. Confirm with Hosonic or a distributor before fitting. |

- Series limits at 40 MHz (p. 1): CL 6-16 pF "or specify", plus/minus
  10 ppm at 25 degC, plus/minus 15 ppm over temperature, ESR at most
  60 ohm, C0 at most 2 pF, drive level 1-100 uW.
- The "10 pF load class, C1 = C4 10 pF + 24 nH series inductor on XTAL_N"
  guidance comes from Espressif's ESP32-S3 hardware design guidelines. That
  document is not pinned in this repo, so the guidance is not source-checked;
  the E1SB sheet gives no external-component values.

## E1SB land for XTAL_40MHZ in 0.2.0 (2026-11-07)

`XTAL_40MHZ` (`E1SB40E001G00E`) is a Hosonic E1SB part, a 2.00 x 1.60 mm
package (`hosonic-e1sb.pdf` p. 1). Up to 0.1.1 it used `FP_Crystal_3225`,
the Abracon ABM8 3.2 x 2.5 mm land: 1.30 x 1.05 mm pads at x = +/-1.15 mm,
y = +/-0.875 mm. It now uses `FP_Crystal_SMD_2016_4Pin_E1SB`, the E1SB
recommended land already used by `XTAL_48MHZ`: 0.85 x 0.75 mm pads at
x = +/-0.675 mm, y = +/-0.525 mm (0.50 mm horizontal and 0.30 mm vertical
inner gaps), pin 1 bottom-left in the top view, and a 2.6 x 2.2 mm
courtyard around the 2.10 x 1.70 mm maximum body. This is a breaking change
for any board using the part, so the package takes a minor bump.
`FP_Crystal_3225` is unchanged and still used by `XTAL_8M`. The part's
comments no longer call the package "3225", mark the MPN as unverified, and
mark the load-capacitor guidance as coming from an unpinned source. Device,
pins and names are unchanged.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `abracon-abm8-272-t3.digest.md` | `abracon-abm8-272-t3.pdf` | draft |
| `abracon-abm8.digest.md` | `abracon-abm8.pdf` | draft |
| `abracon-abs07.digest.md` | `abracon-abs07.pdf` | draft |
| `hosonic-e1sb.digest.md` | `hosonic-e1sb.pdf` | draft |

## IQD CFPS clock oscillators

The procurement identifier in each two-page Crystal Clock Oscillator Specification
includes packaging. Both page headers agree. Model issue 14, Part Data Sheet
V1.0022, printed 2023-10-05 (release date unspecified). Each evidence file
identifies its own private input under inputs/phase2/doc and its capture time.
URLs and checksums describe the supplied captures. No live authentication or
redistribution grant was available, so only transcribed facts and provenance
are included under the section 2 documentation exception in LIBRARY.md.

Page 1 supplies all ratings and drawings. Pin 1 is active-high enable (open
enables), 2 ground, 3 clock and 4 supply. The two series differ in voltage
and interface. The test circuit includes fixture capacitance in its 15 pF.
Drive limits in the last electrical column do not extend timing guarantees.
Page 2 specifies EIA-481 tape and reel (1,000 pieces, cut tape below that).
No suffix has been appended.

| Evidence | Exact MPN | Model | MHz | Operating °C | VS (V) | Reference pF | Maximum pF | Source | SHA-256 of private PDF |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | --- | --- |
| [LFSPXO009437.evidence.md](LFSPXO009437.evidence.md) | `LFSPXO009437` | CFPS-73 | 100 | 0 to +70 | 3.3 | 15 | 15 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO009437.pdf> | `b8442079bb49125c6e90d59f795577fc456a0e25cbbad61762dcc344a2971f15` |
| [LFSPXO009441.evidence.md](LFSPXO009441.evidence.md) | `LFSPXO009441` | CFPS-73 | 80 | 0 to +70 | 3.3 | 15 | 30 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO009441.pdf> | `4ab9e6801ee306b985057bd70069235f9a7f3cb6825539ccd4f0530c7d025e4c` |
| [LFSPXO017735.evidence.md](LFSPXO017735.evidence.md) | `LFSPXO017735` | CFPS-72 | 10 | 0 to +70 | 5 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO017735.pdf> | `fb53976f3de7b8b32e615618be3323901b8a84a1ace48b41c7bd57f0ac6353a8` |
| [LFSPXO017880.evidence.md](LFSPXO017880.evidence.md) | `LFSPXO017880` | CFPS-73 | 27 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO017880.pdf> | `c0bfe40ea70cb1861e50242cf25b7a9fab01ab2b6f065482927378b428d2f78e` |
| [LFSPXO018032.evidence.md](LFSPXO018032.evidence.md) | `LFSPXO018032` | CFPS-72 | 20 | 0 to +70 | 5 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018032.pdf> | `6577ed5bbf905dcf30adb8825c40cee432ab402e9f2568b53506ceefcb3a7613` |
| [LFSPXO018033.evidence.md](LFSPXO018033.evidence.md) | `LFSPXO018033` | CFPS-72 | 4 | 0 to +70 | 5 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018033.pdf> | `a4cb0ae2b3d26b80f1be2120baddbfea119240f1d089c3f754a3efdfab745064` |
| [LFSPXO018036.evidence.md](LFSPXO018036.evidence.md) | `LFSPXO018036` | CFPS-73 | 10 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018036.pdf> | `62f3ec8d519654cc7d14acfd43f83cc7829caf669aa501540e9153eca5d87874` |
| [LFSPXO018038.evidence.md](LFSPXO018038.evidence.md) | `LFSPXO018038` | CFPS-73 | 16 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018038.pdf> | `6615631290ba1af8c41430479b009230541a9f1742cb304d66c6ab86cc7af43d` |
| [LFSPXO018039.evidence.md](LFSPXO018039.evidence.md) | `LFSPXO018039` | CFPS-73 | 20 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018039.pdf> | `6ee5fbb30e07ab7dbdda10786ff209efdbca6aa1d21eb05c8c179a5692297b07` |
| [LFSPXO018040.evidence.md](LFSPXO018040.evidence.md) | `LFSPXO018040` | CFPS-73 | 32 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018040.pdf> | `d35ec06c57bf0045945242f5b2751258746d9e16b0b2e635c5c018db6a636eb0` |
| [LFSPXO018041.evidence.md](LFSPXO018041.evidence.md) | `LFSPXO018041` | CFPS-73 | 4 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018041.pdf> | `f482a4f7e18d0ff15976ec23603462168115a64878e2496c9c7411b3b6a1e438` |
| [LFSPXO018042.evidence.md](LFSPXO018042.evidence.md) | `LFSPXO018042` | CFPS-73 | 40 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018042.pdf> | `05df0a2b6ad1d81defb1abdcf0ebf64e046ed0f31deff7e9516b06c805db8498` |
| [LFSPXO018043.evidence.md](LFSPXO018043.evidence.md) | `LFSPXO018043` | CFPS-73 | 48 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018043.pdf> | `7051d73f09d8603071de923348c91b76ba4bd091c217641857e36e1ae6db4974` |
| [LFSPXO018044.evidence.md](LFSPXO018044.evidence.md) | `LFSPXO018044` | CFPS-73 | 50 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018044.pdf> | `8e116515b7c054093d38f415e841cca630e7f6b226218af29138b22b8ab11ba5` |
| [LFSPXO018045.evidence.md](LFSPXO018045.evidence.md) | `LFSPXO018045` | CFPS-73 | 8 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018045.pdf> | `d91e73ac1c991af48e8376338445d6c768d679ae11d3c188ed01d95cc3704327` |
| [LFSPXO018077.evidence.md](LFSPXO018077.evidence.md) | `LFSPXO018077` | CFPS-73 | 25 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018077.pdf> | `2b0d361b5812071aa16f87a2441e1a117843b02fe209279a24d9601ab88e2c1f` |
| [LFSPXO018227.evidence.md](LFSPXO018227.evidence.md) | `LFSPXO018227` | CFPS-73 | 44.736 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018227.pdf> | `43a46be434e4a432d0b745a390fdbd610997aa02bae35aa72d9c798846687c02` |
| [LFSPXO018541.evidence.md](LFSPXO018541.evidence.md) | `LFSPXO018541` | CFPS-73 | 24 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018541.pdf> | `5ef649fbfcabf5bdd559cf70bebce924a8ab137682807a6f66f63135e692a371` |
| [LFSPXO018610.evidence.md](LFSPXO018610.evidence.md) | `LFSPXO018610` | CFPS-73 | 3.6864 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018610.pdf> | `e73ee06dd57ac26febafc1e8a070eb26c61d716c4825d5297c6ac1e2add14cd0` |
| [LFSPXO018739.evidence.md](LFSPXO018739.evidence.md) | `LFSPXO018739` | CFPS-72 | 40 | 0 to +70 | 5 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO018739.pdf> | `65c1d91da9b43f92ce52ff3f983f5e32f0f47dea881876ab79460693b568c967` |
| [LFSPXO019079.evidence.md](LFSPXO019079.evidence.md) | `LFSPXO019079` | CFPS-72 | 8 | 0 to +70 | 5 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO019079.pdf> | `be60a971da43bed9e6f0ce33d336f77bfc55bae4c597e1f48b851fed57e319d4` |
| [LFSPXO019203.evidence.md](LFSPXO019203.evidence.md) | `LFSPXO019203` | CFPS-73 | 32.768 | 0 to +70 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO019203.pdf> | `ce591fb2c3f3e523c87a07f1a9c70a8d2200f69aba766c3c21dcc8a5b3a07deb` |
| [LFSPXO019928.evidence.md](LFSPXO019928.evidence.md) | `LFSPXO019928` | CFPS-73 | 10 | -40 to +85 | 3.3 | 15 | 50 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO019928.pdf> | `1e82033346ab979e22704ca687e5bd46be95f046e4039861914b36a883ff5c5c` |
| [LFSPXO020575.evidence.md](LFSPXO020575.evidence.md) | `LFSPXO020575` | CFPS-73 | 120 | 0 to +70 | 3.3 | 15 | 15 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO020575.pdf> | `3b9ccd48ee7d18d45579a16f810c39b5d54889b8147aa8d52dfb2f5b4a9192bf` |
| [LFSPXO021211.evidence.md](LFSPXO021211.evidence.md) | `LFSPXO021211` | CFPS-73 | 80 | -40 to +85 | 3.3 | 15 | 30 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO021211.pdf> | `972e3c22fae8e0d96675e50a696fac482dc1b9d889948a7af8177e14c1a6eae8` |
| [LFSPXO022731.evidence.md](LFSPXO022731.evidence.md) | `LFSPXO022731` | CFPS-73 | 100 | -40 to +85 | 3.3 | 15 | 15 | <https://portal.iqdfrequencyproducts.com/products/datasheets/LFSPXO022731.pdf> | `703aa0ec4e623810cf0da20f5389cc5e2e3bd66c1b2251b8e812019bbe8f79d1` |

### CFPS land and assembly choices

Page 1 of each listed sheet independently gives the same outline, pad map
and land. The top dot and the test circuit locate 1 at bottom left.
Reflect the underside across the horizontal axis for board top, +y down.
The land pitch is 5.08 × 4.20 mm. Half-pitches give x = ±2.54 and y = ±2.10.
Use rectangular 1.8 × 2 mm copper with default mask and paste. The underside
contact dimensions are separate. No drill, extra stencil aperture or keepout
is inferred. Review mask expansion and paste with the fabricator.

The 8.6 × 7 mm courtyard is a library choice. The combined maximum
body and land half-extents are max(3.60, 3.44) and max(2.60, 3.10) mm.
This leaves 0.70 and 0.40 mm per side. The reference at y = -4.5 mm
and dot next to pad 1 are assembly aids. The STEP solid conservatively
fills the maximum 7.2 × 5.2 × 1.4 mm envelope. It omits lid details,
terminal recesses and markings. The common model record cites one outline
for construction only. Every height row refers to its own MPN sheet.
