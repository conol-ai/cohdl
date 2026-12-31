# Texas Instruments logic reference documents

Retrieved 2026-08-05 from Texas Instruments. The PDF is stored byte-for-byte
as downloaded.

## `sn74lvc8t245-datasheet.pdf`

- Covers: `SN74LVC8T245PWR` in the 24-pin PW TSSOP package.
- Document identity: SCES584D, June 2005 revised May 2026.
- Official URL:
  <https://www.ti.com/lit/ds/symlink/sn74lvc8t245.pdf>
- SHA-256:
  `d3de8e28727828613d1bd143d892b7189409167c66c513eb0ac2e0664de0c456`
- Pin authority: Table 4-1 on PDF page 5.
- Footprint authority: official PW0024A package outline and example board
  layout 4220208/A on PDF pages 30-31. The board layout specifies 24 lands,
  each 1.50 x 0.45 mm, at 0.65 mm pitch with 5.80 mm opposing row-centre
  spacing.

## `iso722x-datasheet.pdf`

| File | MPNs / parts | Document | Link | SHA-256 |
|---|---|---|---|---|
| `iso722x-datasheet.pdf` | `ISO7220ADR`, `ISO7220BDR`, `ISO7220CDR`, `ISO7220MDR` / `ISO_ISO7220ADR`, `ISO_ISO7220BDR`, `ISO_ISO7220CDR`, `ISO_ISO7220MDR`; `ISO7221ADR`, `ISO7221BDR`, `ISO7221CDR`, `ISO7221MDR` / `ISO_ISO7221ADR`, `ISO_ISO7221BDR`, `ISO_ISO7221CDR`, `ISO_ISO7221MDR` | TI ISO722x dual-channel digital isolators, SLLS755U, 8-pin SOIC (D), Jul 2006, revised Oct 2025, 39 pages | <https://www.ti.com/lit/ds/symlink/iso7221c.pdf> (retrieved 2026-12-31) | `dbe1ff980d904c7b23a103d3e27ef0416cdc45d37676f4a5a834041088b65938` |

Retrieved 2026-12-31 from Texas Instruments. The PDF is stored byte-for-byte
as downloaded.

- Covers: `ISO7220ADR`, `ISO7220BDR`, `ISO7220CDR`, `ISO7220MDR`,
  `ISO7221ADR`, `ISO7221BDR`, `ISO7221CDR`, `ISO7221MDR`, the ISO722x
  dual-channel digital isolators in the 8-pin D (SOIC) package.
- Document identity: SLLS755U, July 2006 revised October 2025.
- Official URL:
  <https://www.ti.com/lit/ds/symlink/iso7221c.pdf>. The same bytes are
  served by <https://www.ti.com/lit/ds/symlink/iso7220a.pdf> (both fetched
  2026-12-31, both hash to the value below).
- SHA-256:
  `dbe1ff980d904c7b23a103d3e27ef0416cdc45d37676f4a5a834041088b65938`
- Pin authority: Table 4-1 and Figures 4-1 and 4-2 on PDF page 3.
- Values authority: absolute maximum ratings on PDF page 4; recommended
  operating conditions (supply range, signalling rate) on PDF page 5;
  insulation specifications on PDF page 6.
- Footprint authority: D0008A package outline, drawing 4214825/C (02/2019),
  on PDF pages 36-38; its example board layout on page 37 is 8 lands of
  1.55 x 0.6 mm at 1.27 mm pitch with 5.4 mm between row centres, the
  drawing `soic::TI_D0008A_4214825C` was built from. The sheet also prints
  D0008B, drawing 4221445/C (02/2019), on pages 29-31; its lead lands
  repeat the 1.55 x 0.6 mm, 1.27 mm pitch, 5.4 mm layout, beside a second
  D0008B layout of 1.4 x 0.6 mm lands at 5.5 mm.
- **Orders.** The Package Option Addendum (p32, 29-Oct-2026) lists each
  grade's DR code at 2500 large T&R, SOIC (D) 8 pins, Active, plus a ".A"
  suffix variant of all eight and an "RG4" variant of five (not ISO7220BDR,
  ISO7220CDR and ISO7221MDR); the tube codes ISO7220BD, ISO7220MD,
  ISO7221AD, ISO7221CD and ISO7221MD are Obsolete. Only the base DR codes
  are declared, as the package's other TI parts name one reel orderable.
  The addendum also names automotive versions (ISO7220A-Q1, ISO7221A-Q1,
  ISO7221C-Q1); they are not modelled.

## ISO722x digital isolator family (0.2.6)

One device per pin map (Table 4-1, page 3); each grade is one part on the
same device, because no pin changes function and the grades differ only in
signalling rate (1, 5, 25, 150 Mbps, page 5). The M grade takes VCC/2 CMOS
input thresholds and has no input noise filter (page 1).

| Device | Channel A | Channel B | Parts (signalling rate) |
|---|---|---|---|
| `ISO7220X` | INA 2 -> OUTA 7 | INB 3 -> OUTB 6 | `ISO_ISO7220ADR` 1 Mbps, `ISO_ISO7220BDR` 5 Mbps, `ISO_ISO7220CDR` 25 Mbps, `ISO_ISO7220MDR` 150 Mbps |
| `ISO7221X` | INA 7 -> OUTA 2 | INB 3 -> OUTB 6 | `ISO_ISO7221ADR` 1 Mbps, `ISO_ISO7221BDR` 5 Mbps, `ISO_ISO7221CDR` 25 Mbps, `ISO_ISO7221MDR` 150 Mbps |

- Supplies: VCC1 and VCC2 are separate domains, 3.0-5.5 V (2.8-5.5 V for
  the C grade), 5.5 V recommended maximum, 6 V absolute maximum (pages 4-5).
  Each device declares `voltage_rating: 5.5V`.
- All eight pins are required: INA/INB (inputs), OUTB/OUTA (outputs),
  VCC1/GND1 and VCC2/GND2 (power).
- Isolation (page 6): 4 mm clearance and creepage, 0.008 mm through
  insulation, 2500 Vrms withstand, 4000 Vpk transient, 560 Vpk working.
- A part carries no supplier binding; the datasheet prints no LCSC code.
- Not modelled: the obsolete tube codes and the G4 / ".A" orderable
  variants; and the ISO722x family in any other package (the addendum
  lists only the 8-pin D SOIC).

## Footprint frame change in 0.2.0

Version 0.2.0 follows soic 0.3.0, which turned `soic::TSSOP24P65_TI_PW0024A` by a quarter turn (270) onto the
assembler's frame (library plan W3). Pad numbers and lands are unchanged, but
a design that places a part on one of these lands sees its copper turn after
`cohdl update`, with `check` and `build` still passing. Migrate the design's
`place` statements first, as the land package's README describes, with
`tools/realign_place.py`.
