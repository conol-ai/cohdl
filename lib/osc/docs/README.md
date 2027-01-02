# Oscillator source manifest

Retrieved and audited on 2026-07-30, 2026-08-05, and 2027-01-02. The PDFs are
stored byte-for-byte as downloaded; none was regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `abracon-abm8.pdf` | `ABM8-8.000MHZ-10-1-U-T`, `ABM8-25.000MHZ-B2-T`, `ABM8-32.000MHZ-10-1-U-T`, `ABM8-40.000MHZ-10-1-U-T`; ABM8 family package/land data also used by `ABM8-272-T3` | Abracon ABM8 family datasheet, revised 2020-07-29 | <https://abracon.com/Resonators/abm8.pdf> | `564ac331d8bf38b4ae1222444b0d9cfea3a6ba29148a8be906b2e0ffe40471d8` |
| `abracon-abm8-272-t3.pdf` | `ABM8-272-T3` | Abracon Source Control Drawing 456603 Rev. B, issued 2024-09-16 | <https://abracon.com/datasheets/ABM8-272-T3.pdf> | `aead22b6bd9d6f8ad4472352f70fce3ade633e90b9772ba80fabe8fd0856ae91` |
| `hosonic-e1sb.pdf` | `E1SB48E001G00E` and `E1SB40E001G00E` (MPN unverified) package, pin, and land data | Hosonic E1SB series specification, modified 2026-07-20 | <https://www.hosonic.com/Upload/FTP/P-C-S-E1SB.pdf> | `af74ec52f0d175cd03ff64cd71a926d839fe79b023a21a3e2c2b6bceb7b7e62b` |
| `abracon-abs07.pdf` | `ABS07-32.768KHZ-9-T` | Abracon ABS07 family datasheet, revised 2022-08-10 | <https://abracon.com/Resonators/ABS07.pdf> | `5b21d42d9ca704d86cfb8f1b93488f3f3671c55ca90f334aa66f931866277dd1` |
| `ecs-ecx32.pdf` | `ECS-80-10-33-CGN-TR3` | ECS ECX-32 SMD Crystal datasheet, Rev.2021 | <https://www.ecsxtal.com/store/pdf/ecx-32.pdf> | `7f56a768dd3d45948b254a36510ee2158a57ecbdf1b3cdcaaff2c6d49b0e6ee3` |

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
- ECS's ECX-32 sheet page 1 gives a 3.2 ±0.1 x 2.5 ±0.1 mm body with a 0.8 mm
  maximum height, a recommended land of four 1.3 x 1.1 mm pads on a 2.3 x
  1.8 mm centre pitch (1.0 mm horizontal and 0.7 mm vertical inner gaps), and
  the pin table 1 In/Out, 2 Gnd, 3 Out/In, 4 Gnd. Pads 1 and 3 are
  interchangeable, and the bottom chamfer may be on pad 1 or pad 4 with no
  electrical significance (page 1). `FP_ECS_ECX32_3225` implements that land;
  the suggested-land drawing is not to scale, so its printed callouts were read
  from page 1 rendered at 600 dpi. The ordering guide on page 1 decodes
  `ECS-80-10-33-CGN-TR3` as 8.000 MHz, 10 pF load, ECX-32 package (33),
  ±10 ppm tolerance (C), ±30 ppm stability (G), -40 to +85 degC (N), and
  3k-piece tape and reel (TR3). The ESR table gives 400 ohm maximum for
  8.000-9.999 MHz (page 1). ECS's product page for this MPN, retrieved
  2027-01-02, lists the same values and 400 ohm maximum ESR. ECS's Terms of
  Use (retrieved 2027-01-02) contain no prohibition on redistributing the
  datasheet; the PDF ships under Rule B.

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

## ECX-32 at 8 MHz (2027-01-02)

| Part | MPN | Land | Evidence |
|---|---|---|---|
| `XTAL_ECX32_8MHZ` | `ECS-80-10-33-CGN-TR3` | `FP_ECS_ECX32_3225` | `ecs-ecx32.pdf` page 1 ordering guide, electrical table, package drawing, pad table, and suggested land; ECS product page for the exact MPN |

- The part uses the existing `Crystal8MHz` device: pads 1 and 3 are the crystal
  electrodes (library XIN and XOUT, interchangeable), and pads 2 and 4 are
  ground, matching the sheet's Pad Connections table (page 1).
- `FP_ECS_ECX32_3225` is new rather than a reuse of `FP_Crystal_3225`: the
  ECS recommended land has 1.3 x 1.1 mm pads centred at x = ±1.15 mm and
  y = ±0.9 mm, while the ABM8 land is 1.3 x 1.05 mm at y = ±0.875 mm. It also
  gets its own 4.1 x 3.4 mm courtyard and its own 3D body (3.2 x 2.5 x 0.8 mm).
- The ECX-32 family spans 8.000-54.000 MHz fundamental and lists load
  capacitance 4-20 pF or series, frequency tolerance ±50 ppm, stability
  ±50 ppm over -20 to +70 degC, shunt capacitance 5 pF maximum, drive level
  100 uW maximum, and aging ±5 ppm first year (page 1). The exact MPN's
  ±10 ppm tolerance, ±30 ppm stability, -40 to +85 degC range, and 10 pF load
  come from the page 1 ordering guide, and ECS's product page for the exact
  MPN agrees. The 8.000-9.999 MHz ESR row is 400 ohm maximum (page 1).
- The load capacitors are not part of this file: C_load = 2 * (CL - Cstray),
  which is 15 pF for this 10 pF part at the package's usual 2.5 pF stray
  assumption. Size them against the oscillator's own guidance.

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
| `ecs-ecx32.digest.md` | `ecs-ecx32.pdf` | draft |
| `hosonic-e1sb.digest.md` | `hosonic-e1sb.pdf` | draft |
