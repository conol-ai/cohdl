# Diode source manifest

Retrieved and revalidated on 2026-07-30; the three Hongjiacheng records were
added on 2026-11-11 (diode 0.1.2), the Zener record on 2026-11-21 (diode 0.1.3),
the SOD-323/SOD-523 Zener record on 2026-11-24 (diode 0.1.5); the SMBJ family was
added on 2026-11-25 (diode 0.1.6).

Entries ending in `.evidence.md` are repository-authored evidence records.
Their SHA-256 values identify manufacturer PDFs. The PDFs of
`sot23.evidence.md`, `hongjiacheng-zener.evidence.md` and
`hongjiacheng-zener-sod323-sod523.evidence.md` are in this directory since
0.1.7 ("Datasheet PDFs of the generated parts" below); those of the other
records are not redistributed here.

| Local file | Covered exact MPN | Document version/date | Official source | SHA-256 |
|---|---|---|---|---|
| `nexperia-pmeg6010elr-datasheet.pdf` | Nexperia `PMEG6010ELR` | Version 5, 2023-01-01 | [Nexperia](https://assets.nexperia.com/documents/data-sheet/PMEG6010ELR.pdf) | `c0eb3503d558ac894117e0dc520c33b0fe4e832f98602b6f56dfc4fc9538f112` |
| `diodes-inc-bav16w-1n4148w-datasheet.pdf` | Diodes Incorporated `1N4148W-7-F` | `DS30086` Rev 31-2, 2024-09-02 | [Diodes Incorporated](https://www.diodes.com/assets/Datasheets/BAV16W_1N4148W.pdf) | `39c16a6888bdab22418e93e17182174aad763a66957a4632e70c944194e3fc08` |
| `hongjiacheng-b5819ws.evidence.md` | Zhuhai Hongjiacheng `B5819WS` | B5817WS-B5819WS, Rev 2.0, 3 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by [LCSC C7420331](https://www.lcsc.com/product-detail/C7420331.html)) | `d0140bf852f26e98f404651f9055c2b99fef6bea17326ee6be37854c714ede94` |
| `hongjiacheng-ss34.evidence.md` | Zhuhai Hongjiacheng `SS34` | SS32-SS320, Rev 2.0, 3 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by [LCSC C7420365](https://www.lcsc.com/product-detail/C7420365.html)) | `f83a234fc3a645c2fe6d495d363a8b1bef79562769c813a72ca58e70f6b98927` |
| `hongjiacheng-1n4148wt.evidence.md` | Zhuhai Hongjiacheng `1N4148WT` | 1N4148WT, Rev 2.0, 3 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by [LCSC C7420320](https://www.lcsc.com/product-detail/C7420320.html)) | `71312a1ff0a0911bd02cb41941bbc00a9abdea0146b9843db0cd9ad03fe8365a` |
| `hongjiacheng-zener.evidence.md` | Zhuhai Hongjiacheng BZT52C, BZT52B, MMSZ52xxB, MMSZ46xx, MM1Z..B, MM1Z and MM1W SOD-123 Zeners (285 MPNs) | Seven sheets, Rev 2.0-2.1 (per-sheet revisions, dates and checksums in the record) | Zhuhai Hongjiacheng Technology Co., Ltd (PDFs served by LCSC) | seven SHA-256 values, listed in the record |
| `hongjiacheng-zener-sod323-sod523.evidence.md` | Zhuhai Hongjiacheng BZT52C..S, BZT52B..S, MM3Z, MMSZ52xxBS (SOD-323) and BZX584C (SOD-523) Zeners (173 MPNs) | Five sheets, Rev 2.0-2.2 (per-sheet revisions, dates and checksums in the record) | Zhuhai Hongjiacheng Technology Co., Ltd (PDFs served by LCSC) | five SHA-256 values, listed in the record |
| `vishay-smbj-88392.pdf` | Vishay `SMBJ30A-E3/52`, `SMBJ30CA-E3/52` | SMBJ5.0A thru SMBJ188A, document 88392, revision 09-Jan-2024, 6 pages | [Vishay](https://www.vishay.com/docs/88392/smbj.pdf) (retrieved 2026-11-25) | `1b65b57a4311128068c1dec747bbb99f6846ae932d77fcfd39904cb2d7a5cd50` |
| `mdd-smbj.evidence.md` | Microdiode Semiconductor (MDD) `SMBJ30A`, `SMBJ30CA` | SMBJ5.0(C)A thru SMBJ440(C)A, Rev:2025A7, 5 pages | Microdiode Semiconductor (PDF served by LCSC for C113998, see the record) | `95385273b5009dc9ec2f2a432e07e215f71626b825bd53a9f5525f4186566d3b` |
| `hongjiacheng-smbj.evidence.md` | Zhuhai Hongjiacheng `SMBJ30A`, `SMBJ30CA` | SMBJ series, Rev 1.1, 5 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by LCSC for C19077584, see the record) | `3a3b185ee9f21932d5b2c70f5eb21f5f680c3bef1c2e5d2741a7b849bf1d2e39` |

## Footprint and pin audit

- The Nexperia pin table assigns pin 1 to cathode and pin 2 to anode. The
  previous model was reversed and is corrected. `FP_D_SOD_123W` uses Figure
  17's 1.20 x 1.20 mm lands on 2.80 mm center spacing and encloses the
  published 4.4 x 2.1 mm occupied area.
- Diodes Incorporated identifies the cathode by the package band; the model
  keeps cathode on pin 1. `FP_D_SOD_123` now follows the official suggested
  layout exactly: X = 0.90 mm, Y = 0.95 mm, X1 = 4.05 mm, giving 3.15 mm
  center spacing.
- Product-status references are the official
  [PMEG6010ELR page](https://www.nexperia.com/product/PMEG6010ELR) and
  [1N4148W page](https://www.diodes.com/part/view/1N4148W).

## Hongjiacheng parts (diode 0.1.2)

Three Zhuhai Hongjiacheng diodes, each on a land of the `sod` or `do214`
package (`sod` 0.1.3, `do214` 0.1.2). This package gains those two dependencies; no land of
its own changes.

| Part | MPN | Land | Ratings used (datasheet page) |
|---|---|---|---|
| `SCHOTTKY_B5819WS` | `B5819WS` | `sod::SOD2613X110N` (SOD-323) | VRRM 40 V, IF(AV) 1.0 A, IFSM 10 A (p1); VF 0.6 V max at 1.0 A, IR 1.0 mA max at 40 V (p2) |
| `SCHOTTKY_SS34` | `SS34` | `do214::DIOM5026X241N` (SMA) | VRRM 40 V, IF(AV) 3.0 A, IFSM 80 A (p1); VF 0.55 V max at 3.0 A, IR 0.5 mA max at 40 V and 25 C (p2) |
| `D_1N4148WT` | `1N4148WT` | `sod::SOD1608X70N` (SOD-523) | VRRM 100 V, IF(AV) 150 mA, Pd 150 mW (p1); VF 1.25 V max at 150 mA, trr 4.0 ns max (p2) |

- **Sources.** The same three manufacturer PDFs that the lands were drawn
  from (`lib/sod/docs/` and `lib/do214/docs/` hold the land records). They
  are manufacturer documents served by LCSC, the fallback the maintainer
  approved for those lands. The PDFs are not redistributed; each
  `.evidence.md` here records the SHA-256 and the page of every value. The
  values were read on 2026-11-11 from the copies retrieved on 2026-11-07,
  after checking each SHA-256; nothing was fetched.
- **Pins.** Each sheet marks the cathode with the band ("Polarity: Cathode
  line denotes the cathode end", p1) and numbers no terminal. The devices
  put the cathode on pad 1, the library convention for these lands
  (`lib/README.md`), so the cathode sits at the land's band mark.
- **The 1N4148WT is not an alternate of `D_1N4148W`.** It is a SOD-523 part
  with 150 mA average current and 150 mW dissipation; `D_1N4148W`
  (Diodes 1N4148W-7-F) is SOD-123. The two have different lands and ratings,
  so they are separate parts.
- **SMA land width.** `do214::DIOM5026X241N` keeps the SS-series sheet's
  1.70 mm minimum land width as a recorded waiver (`lib/do214/docs/README.md`).

### LCSC bindings

Each part binds its primary with a half turn: `supplier lcsc "C7420331"
rotate 180` (B5819WS), `"C7420365"` (SS34) and `"C7420320"` (1N4148WT).

- **Map rows.** The three part numbers are in
  `tools/sourcing_data/lcsc_map.json` from the backfill run of 2026-11-11
  (`tools/sourcing_data/lcsc_backfill/2026-11-11-hongjiacheng/`),
  which read every candidate page for each MPN (51, 81 and 53 pages). Each
  page names the manufacturer "hongjiacheng", matched through the reviewed
  alias; the catalog class is Preferred.
- **Placement evidence, and its limits.** On the 2026-11-08 re-verify
  preview the assembler's model for each part number had its cathode at +x, a
  half turn from the land. With `rotate 180` applied, the model's minus sign
  and cathode band sat at the land's cathode bar on all four copies of each
  part (top and bottom, 0 and 37 degrees). This was read by eye: the
  measuring script gives no angle for a model that carries two marks. It is a
  polarity reading for that part number in that preview, not a measured angle
  and not a check of the part's identity (the SS34 model is labelled
  SMAJ12A).
- **Frame rows.** `w4d-sod2613x110n-c7420331`, `w4d-diom5026x241n-c7420365`
  and `w4d-sod1608x70n-c7420320` in `tools/sourcing_data/jlc_frames.json` are
  copies of the rows archived in
  `tools/sourcing_data/jlc_previews/2026-11-08-reverify/frames.json`, keyed
  to `sod` 0.1.3 and `do214` 0.1.2. The readings were made on the 0.1.0
  lands; no pad has changed since (on these lands only the SOD1608X70N
  silkscreen body lines differ).

## Hongjiacheng SOD-123 Zeners (diode 0.1.3)

`src/zener.cohdl` adds the `Zener<VZ, P>` device and 285 parts, one per row of
seven Hongjiacheng electrical-characteristics tables: BZT52C (38, 350 mW),
BZT52B (33, 500 mW), MMSZ52xxB (47, 500 mW), MMSZ46xx (40, 500 mW), MM1Z..B
(39, 500 mW), MM1Z (38, 500 mW) and MM1W (50, 1 W). The MM1Z sheet prints
MM1Z43 twice with different values; it is left out and the record says why. The file is generated by `tools/gen_zener.py` from
`tools/diode_data/hongjiacheng_zener.json`; do not hand-edit it.

- **Land.** All seven sheets print the outline and suggested pad layout the
  `sod::SOD3716X135N` land was drawn from, so every part uses it. No land changes.
- **Pins.** Pad 1 is the cathode (the band end), as for the other parts here.
- **Sources.** `hongjiacheng-zener.evidence.md` records each sheet's URL,
  revision and SHA-256, and the page of every value.

### LCSC bindings (123 of the 285)

A Zener is polarized and outside W3 sampled inference, so each part number is
bound only with its own preview reading. 123 parts bind their primary: 98 with
no mapping, `supplier lcsc "<part number>"`, and 25 with a half turn,
`supplier lcsc "<part number>" rotate 180`.

- **Map rows.** The B1 snapshot lists 128 of these MPNs on the SOD-123
  package. Their part numbers are in `tools/sourcing_data/lcsc_map.json` from
  the backfill run of 2026-11-21
  (`tools/sourcing_data/lcsc_backfill/2026-11-21-hongjiacheng-zener/`), which
  read every candidate page for each MPN (2 to 46 pages). For each MPN exactly
  one page names the manufacturer "hongjiacheng", matched through the
  reviewed alias; the catalog class is Preferred.
- **Placement evidence, and its limits.** Preview boards 8 and 9
  (`tools/sourcing_data/jlc_previews/2026-11-21-board-8/` and `-board-9/`)
  placed 124 of the 128 four times each (top and bottom, 0 and 37 degrees)
  with no mapping. For 98 the assembler's model showed its cathode band and
  minus sign at our pad 1 on all four copies, its long axis within 2.4 degrees
  of the pad axis and its centre within 0.176 mm of the footprint origin
  (`body.json` in each record). This was read by eye: the measuring script
  gives no angle for a model that carries two marks. It is a polarity reading
  for that part number in that preview, not a measured angle and not a check
  of the part's identity.
- **The 25 with `rotate 180`.** On boards 8 and 9 these part numbers' model
  (the assembler's larger SOD-123 model, in consecutive part-number runs) had
  its band and minus sign at our pad 2 on all four copies. Preview board 10
  (`tools/sourcing_data/jlc_previews/2026-11-21-board-10/`) placed them again
  with `rotate 180` applied: on all four copies of each the band and minus
  sign sat at our pad 1, the body within 1.1 degrees and 0.129 mm. The half
  turn belongs to these part numbers' model, not to the series or the land.
- **Frame rows.** One row per part number in
  `tools/sourcing_data/jlc_frames.json` (`zb8-…`, `zb9-…` and `zb10-…`),
  keyed to `sod` 0.1.3, the land version the boards placed.
- **Not bound.**
  - C22466344 (MM1Z6V2B) was not drawn on board 9.
  - Four were left out of the boards for low stock and have no reading:
    C19077397 (BZT52C3V6), C22395534 (MM1Z2V0B), C22395535 (MM1Z2V7B)
    and C22466340 (MM1Z3V3B).
  - The other 157 parts have no map row: the snapshot does not list them.

## SOT-23 parts (`diode` 0.1.4)

`src/sot23.cohdl` holds 39 SOT-23 switching, Schottky and Zener diodes, single and paired (`*_SOT23`), generated by `tools/gen_sot23_diodes.py` from the manufacturers' sheets (evidence in `docs/sot23.evidence.md`). Every part sits on `sot::SOT3P190X290X130N`; the device's pins follow the sheet's numbered SOT-23 diagram.

### LCSC bindings (38 of the 39)

A polarized part binds only with its own preview reading: the assembler's model, with the binding's mapping, must put its pin 1 mark at our pad 1 on four copies (top and bottom, 0 and 37 degrees). The readings are preview boards 17 and 19 (`tools/sourcing_data/jlc_previews/2026-11-23-board-*`); each binding's frame row (`tools/frame_boards/sot23_frames.py`) cites its record, and its part number is the map row of the 2026-11-23 and 2026-11-24 backfills (`tools/sourcing_data/lcsc_backfill/2026-11-23-sot23/`, `2026-11-24-sot23-2/`). 38 parts are bound: 20 with no mapping, 7 with `rotate 180`, 11 with `rotate 90`. The turned ones are Zhuhai Hongjiacheng parts drawn a quarter turn (11 diodes) or, the 7 BZX84C Zeners, a half turn against the land on board 17, each read at pad 1 with its rotation on board 19. 1SS226 (C7502731) had no stock for board 17 and has no reading, so it is not bound.

## Hongjiacheng SOD-323 and SOD-523 Zeners (`diode` 0.1.5)

`src/zener_sod323_sod523.cohdl` adds 173 parts on the `Zener<VZ, P>` device, one
per row of five Hongjiacheng electrical-characteristics tables: BZT52C..S (38),
BZT52B..S (31), MM3Z (38) and MMSZ52xxBS (35) in SOD-323 at 200 mW, and BZX584C
(31) in SOD-523 at 150 mW. The file is generated by `tools/gen_zener.py` from
`tools/diode_data/hongjiacheng_zener_sod323.json`; do not hand-edit it.

- **Land.** The four SOD-323 sheets print the outline and suggested pad layout
  `sod::SOD2613X110N` was drawn from, the SOD-523 sheet the one of
  `sod::SOD1608X70N`; each series' data names its land. No land changes.
- **Pins.** Pad 1 is the cathode (the band end).
- **Sources.** `hongjiacheng-zener-sod323-sod523.evidence.md` records each
  sheet's URL, revision and SHA-256, the page of every value and two
  transcription corrections (a letter O in BZT52B3V0S's printed MPN, a doubled
  decimal point in one MM3Z temperature coefficient).
- **Bindings.** 25 part numbers carry `supplier lcsc "<part number>"` with no
  mapping: those preview board 20
  (`tools/sourcing_data/jlc_previews/2026-11-24-board-20/`) read with the
  cathode at pad 1 on all four copies and that have a map row from the
  2026-11-24 backfill. Each goes through one `zb20-` row of
  `tools/sourcing_data/jlc_frames.json` keyed to `sod` 0.1.3. Board 20 read 13
  BZX584C reversed (the assembler's SOD-523 model is half a turn off); preview
  board 21 (`jlc_previews/2026-11-25-board-21/`) confirmed all 13 with
  `rotate 180` applied, so the 10 of them that have a map row carry
  `supplier lcsc "<part number>" rotate 180` through a `zb21-` row. 36 part
  numbers read correctly but have no map row yet (33 from board 20, 3 from
  board 21).

## TVS shunt polarity

For a unidirectional TVS across a positive supply, connect the banded
`Cathode` (pad 1) to the protected rail and `Anode` (pad 2) to the
`[gnd]` return. These devices implement `diode::ReverseBiased` alongside
`Polarized` and `Diode`. The pin map and the D designator stay the same.

With compiler support for `ReverseBiased`, D002 accepts the grounded anode
and flags a grounded cathode. Older compilers ignore the marker for D002.
They can flag the correct connection and miss the reversal. Keep the
physical wiring and the ground annotation when upgrading.

D002 checks the grounded terminal only. On a negative supply the cathode
may correctly be at ground, so this positive-rail check can give a false
alarm. Verify polarity and the actual voltage across the device separately.
D001 still compares each annotated net voltage with the standoff rating.
Bidirectional TVS terminals are interchangeable and carry no polarity check.

## SMBJ family (diode 0.1.6)

600 W transient voltage suppressors in SMB (DO-214AA), added 2026-11-25. A
family is modelled as one device per pin table and one part per stocked
member. The SMBJ series is second-sourced under the same type numbers, so
the device is the polarity and every maker's member is a part on it, each
with its own maker's document.

| Family | Device | Pins | Members included (part: maker MPN, LCSC candidate, page stock) |
|---|---|---|---|
| SMBJ unidirectional ("A"), 30 V | `TVS_SMBJ_Uni` | `Cathode` 1 (band end), `Anode` 2 | `TVS_VISHAY_SMBJ30A`: Vishay `SMBJ30A-E3/52`, C1973126, 2,289; `TVS_MDD_SMBJ30A`: MDD `SMBJ30A`, C113998, 136,164; `TVS_HONGJIACHENG_SMBJ30A`: Hongjiacheng `SMBJ30A`, C19077584, 231,959 |
| SMBJ bidirectional ("CA"), 30 V | `TVS_SMBJ_Bi` | `IO1` 1, `IO2` 2, interchangeable, no band | `TVS_VISHAY_SMBJ30CA`: Vishay `SMBJ30CA-E3/52`, C553967, 4,043; `TVS_MDD_SMBJ30CA`: MDD `SMBJ30CA`, C113999, 111,763; `TVS_HONGJIACHENG_SMBJ30CA`: Hongjiacheng `SMBJ30CA`, C19077585, 215,839 |

- **Membership rule.** A part joins a device only when its own datasheet
  gives the same two-terminal pin table: the same outline and, for the
  unidirectional device, a cathode band. Unidirectional and bidirectional
  parts never share a device. Clamping voltage, leakage and maker are
  part-level.
- **`voltage_rating` is 30 V on both devices** (added 2026-11-25): the
  standoff voltage VRWM, which D001 compares with the annotated voltage of
  the rail the part sits across. The clamp voltage VC, 48.4 V at 12.4 A,
  is a transient rating and is deliberately not the field's value. The
  rating makes both devices the 30 V members of the series; their names
  do not carry the voltage.
- **Pins read.** No sheet numbers the terminals. Vishay p1: "for
  unidirectional types the band denotes cathode end, no marking on
  bidirectional types". MDD p1 and Hongjiacheng p2: "Cathode Band (for
  uni-directional products only)". The device puts the cathode on pad 1,
  the convention of the `do214` lands (`lib/README.md`), so the cathode
  sits at the land's band mark. Checked from each sheet to the model and
  from the model back to each sheet.
- **Two polarities, two devices.** A "CA" part has no cathode: Vishay p1
  says "no marking on bidirectional types" and "Electrical characteristics
  apply in both directions". `TVS_SMBJ_Bi` therefore has two
  interchangeable pins, `IO1` and `IO2`, does not implement `Polarized` or
  `Diode`, and takes its "D" designator from the `TVS_Bidirectional`
  marker trait. A bidirectional part is never an `alt` of a unidirectional
  one. The bidirectional values are the same table rows as the "A" parts
  (markings CK instead of MK).
- **Other bidirectional TVS parts** of Hongjiacheng (`SMBJ6.0CA`,
  `SMCJ36CA`, `SMF15CA`) are in the `esd` package, added there before this
  family existed. They are not moved or duplicated here.
- **Values used (page).**

| Part | VRWM | VBR at IT | VC at IPP | Leakage at VRWM | Source |
|---|---|---|---|---|---|
| `TVS_VISHAY_SMBJ30A` | 30 V | 33.3 to 36.8 V at 1.0 mA | 48.4 V at 12.4 A | 1.0 uA | 88392 p2; PPPM 600 W p1; `-E3/52` p1 and p3 |
| `TVS_MDD_SMBJ30A` | 30.0 V | 33.30 to 36.80 V at 1 mA | 48.4 V at 12.4 A | 1 uA | Rev 2025A7 p2; PPPM p1 |
| `TVS_HONGJIACHENG_SMBJ30A` | 30.0 V | 33.30 to 36.80 V at 1 mA | 48.4 V at 12.40 A | 5 uA | Rev 1.1 p3; PPPM p1 |

- **Stock** is the value on each JLCPCB part page on 2026-11-25.
- **Left out, and why.**

| MPN | LCSC | Why it is not here |
|---|---|---|
| Brightking `SMBJ30CA/TR13` | C78418 (169,717 in stock) | The Brightking sheet served for it (TVS-SMBJ SERIES-001(A1), 6 pages, SHA-256 `aadc6abfe6518ac88091cd8a96b49eed4d05f510ea309403ee631b6570a023d8`) builds type numbers as SMBJ, voltage, C, A and prints no `/TR13` code, so the exact orderable MPN cannot be confirmed from the maker's document. |
| Vishay `-M3`, `HE3`, `HM3` grades and `/5B` reels | none confirmed | Listed on 88392 p1 and p3; no LCSC part number was confirmed for them. |
| Every other standoff voltage | none confirmed | Not requested; see the next item. |

- **Adding the next voltage.** Do not enumerate the series. For a voltage
  a design needs: (1) take the row from each maker's table (Vishay p2, MDD
  p2 to p3, Hongjiacheng p2 to p3) and record VRWM, VBR, VC, IPP and
  leakage with the page; (2) confirm an LCSC part number on its part page
  for that exact MPN and maker; (3) add a device for that voltage and
  polarity with its own `voltage_rating` (the VRWM), and one `part` per
  stocked maker on it. The 30 V devices cannot take another voltage's
  parts. No new land. For bidirectional parts of 10 V and
  under, each sheet doubles the leakage limit; put that in the part's
  comment.

### Land

All parts use `do214::DIOM5336X265N` (`do214` 0.1.2, unchanged): two
2.10 x 2.26 mm lands at +/-2.42 mm, 2.74 mm gap, 6.94 mm outer span, drawn
from the Hongjiacheng SMBJ sheet's page 2. It is the Hongjiacheng parts'
own land. For the other two makers it is the same package with a wider gap
than their sheets suggest:

| Source | Land (length x width) | Gap | Outer span |
|---|---|---|---|
| `do214::DIOM5336X265N` | 2.10 x 2.26 mm | 2.74 mm | 6.94 mm |
| Vishay 88392 p5, "Mounting Pad Layout" | 1.52 min x 2.18 min | 2.159 max | 5.59 ref |
| MDD Rev 2025A7 p5, "Suggested Pad Layout" | 2.4 x 2.8 mm | 2.2 mm | 7.0 mm |

- **Fit, Vishay outline (p5):** overall length 5.21 to 5.59 mm puts the
  lead tips 2.605 to 2.795 mm from the centre, 0.675 to 0.865 mm inside the
  3.47 mm outer land edge. Lead width 1.95 to 2.20 mm fits the 2.26 mm
  land. The lead foot is 0.76 to 1.52 mm long, so its inner end is 1.085
  to 2.035 mm from the centre against the 1.37 mm inner land edge: on the
  shortest body with the longest foot, 0.285 mm of the heel is off the
  land. Body 4.06 to 4.57 by 3.30 to 3.94 mm.
- **Fit, MDD outline (p1):** overall length 4.90 to 5.60 mm, tips 2.45 to
  2.80 mm, 0.67 to 1.02 mm inside the outer edge. Lead width 1.80 to
  2.20 mm. Foot 0.75 to 1.55 mm, inner end 0.90 to 2.05 mm: at worst
  0.47 mm of the heel is off the land. Body 4.05 to 4.70 by 3.30 to
  3.95 mm.
- **Recorded deviation.** The land's 2.74 mm gap is larger than Vishay's
  2.159 mm maximum and MDD's 2.2 mm. The toe side and the width meet both
  sheets; the heel side does not at the tolerance corner above. This is
  the shared land used as it is, not a land drawn for these two makers. A
  design that needs their exact layout needs a new `do214` land.
- **Courtyard and marks.** 7.5 x 4.5 mm: 0.28 mm beyond the copper in x
  and at least 0.275 mm beyond the widest body (3.95 mm) in y. The band
  mark is outboard of pad 1, the cathode.
- **Coordinates.** Each sheet draws the part along x with the band at the
  left; the land keeps that view, cathode (pad 1) at -x, +y down. Nothing
  is mirrored: the part is symmetric about its long axis.

### LCSC part numbers (not bound)

No SMBJ part carries a `supplier lcsc` clause. The clauses added on
2026-11-25 were removed the same day: the library binds a part only with a
row in `tools/sourcing_data/lcsc_map.json` and a frame row with evidence in
`tools/sourcing_data/jlc_frames.json` (`tests/library/supplier.rs`), and
neither exists for these part numbers. The numbers below are candidates for
that work, not bindings.

| Part | Candidate | Stock, jlcparts snapshot 2026-11-25 | Stock, JLCPCB part page 2026-11-25 |
|---|---|---|---|
| `TVS_VISHAY_SMBJ30A` | C1973126 | 4,183 | 2,289 |
| `TVS_MDD_SMBJ30A` | C113998 | 144,108 | 136,164 |
| `TVS_HONGJIACHENG_SMBJ30A` | C19077584 | 335,509 | 231,959 |
| `TVS_VISHAY_SMBJ30CA` | C553967 | 6,205 | 4,043 |
| `TVS_MDD_SMBJ30CA` | C113999 | 150,452 | 111,763 |
| `TVS_HONGJIACHENG_SMBJ30CA` | C19077585 | 160,291 | 215,839 |

- **Identity.** Each candidate was read on its JLCPCB part page on
  2026-11-25 (`https://jlcpcb.com/partdetail/<C-number>`, through the
  shared fetch client): manufacturer ("Vishay Intertech", "MDD(Microdiode
  Semiconductor)", "hongjiacheng"), exact MPN, an SMB package, class
  Extended. The snapshot rows for C19077584 and C19077585 have an empty
  description; their part pages name "hongjiacheng" and the exact MPN.
- **The two stock columns differ, and both are kept.** The snapshot and
  the part page carry the same date and do not agree for any of the six.
  Neither is corrected to the other: stock is a reading of one source at
  one time.
- **Missing for a map row.** A reviewed `tools/lcsc_backfill.py` run that
  confirms every candidate page of the MPN, promoted with
  `tools/promote_lcsc_map.py`. The local jlcparts snapshot cannot stand in
  for it: it has no manufacturer field. For the MDD parts,
  "MDD(Microdiode Semiconductor)" is also not a reviewed alias in
  `tools/sourcing_data/mfr_aliases.json`.
- **Missing for a frame row.** An assembler preview of the part number on
  `do214::DIOM5336X265N`, reviewed by a person. The three Hongjiacheng
  diodes already bound in this package each needed `rotate 180`, and a
  unidirectional TVS half a turn off is fitted backwards, so no rotation
  can be assumed. A bidirectional part is read by its body only, per part
  number.
- **Preview board input.** `tools/frame_boards/demand-batch-1/` holds the
  manifest for that preview. It has not been built or previewed.

## Datasheet PDFs of the generated parts (`diode` 0.1.7)

Added 2026-11-29. Until 0.1.6 the sheets of the generated parts were recorded by SHA-256 only. Their 27 PDFs now ship in `docs/`, unmodified, and each part attaches its own sheet with `#[doc]`. No device, part, pin, rating, footprint or binding changes.

- **The files.** `docs/sot23.evidence.md` ("PDF files", 15 documents) and the sheet tables of `docs/hongjiacheng-zener.evidence.md` (7) and `docs/hongjiacheng-zener-sod323-sod523.evidence.md` (5) list every file (all 27, in the same fields) with the exact MPNs it covers, its page count, the PDF's creation time, the document's own revision and release date (read 2026-11-30 on the page the record names), every mark a search of its text found, its byte count and its SHA-256. The source URL of each is in the same record. The generator refuses to run unless each named file is present with that byte count and SHA-256. The table at the end of this section repeats file, MPNs, source and SHA-256, as `LIBRARY.md` section 2 asks of this file.
- **Source.** Every one is the manufacturer's document as LCSC serves it, fetched through the part's own LCSC datasheet link. The manufacturers' sites were not the source. A distributor's copy ships under the owner's position of 2026-11-27 (`docs/pdf-digest.md` section 6.5); the manufacturer's original is re-acquired on a takedown notice or a quality problem.
- **Rule B** (`LIBRARY.md` section 2, `python3 -I tools/datasheet_ship.py`): the package's files were 1,046,612 B; the 27 documents add 7,630,569 B, 8.3 times the package together; no file is over 8 MiB. All ship.

| Local file | Covered exact MPN | Document version/date | Source (LCSC-served copy) | SHA-256 |
|---|---|---|---|---|
| `hongjiacheng-bas70-06.pdf` | Zhuhai Hongjiacheng Technology `BAS70-06`, `BAS70-04`, `BAS70` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T19:13:58+08 | <https://datasheet.lcsc.com/datasheet/pdf/cdb419da2e03f728de780897c0eae419.pdf?productCode=C22466364> (retrieved 2026-11-23) | `b0ddaf27de856d3dd8160ef091933c0534ae204fc745c17bd22214ce78ebd7e4` |
| `hongjiacheng-bat54a.pdf` | Zhuhai Hongjiacheng Technology `BAT54A`, `BAT54C`, `BAT54S`, `BAT54` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T19:26:58+08 | <https://datasheet.lcsc.com/datasheet/pdf/34ea9f8d4a2e2e40eea56b51198e5fd8.pdf?productCode=C7502690> (retrieved 2026-11-23) | `8c5fbf8f378ffcf628e234e1ba617c1708a65c5b1e8e796cb26e071058b9d143` |
| `nexperia-bat54c.pdf` | Nexperia `BAT54C,215` | BAT54C v.6 (p. 7), released 20220701; 9 pages; PDF created 2022-06-29T16:54:56+02 | <https://datasheet.lcsc.com/datasheet/pdf/753e903e66757b8dda706efd5e61ce1e.pdf?productCode=C37704> (retrieved 2026-11-23) | `38d4cf5982dcaaa3dadba4eac506917de6798ef565062ef2abbecbb6023071ce` |
| `hongjiacheng-bas40-05.pdf` | Zhuhai Hongjiacheng Technology `BAS40-05`, `BAS40-04`, `BAS40` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T19:12:05+08 | <https://datasheet.lcsc.com/datasheet/pdf/3e6d5e9a73879aadf38e5fa216507af2.pdf?productCode=C7502689> (retrieved 2026-11-23) | `23ca89808cda7984d132b46926946f64f237774b7f7be8f74b47ed86276136ee` |
| `hongjiacheng-bat720.pdf` | Zhuhai Hongjiacheng Technology `BAT720` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T19:30:50+08 | <https://datasheet.lcsc.com/datasheet/pdf/2fa2ec17f814a03469a59a817bee2c1b.pdf?productCode=C22466371> (retrieved 2026-11-23) | `c312a9f58eda6323ff1ea4053327df59b9d4cdc19111b686e59f9914101ee736` |
| `hongjiacheng-1ss181.pdf` | Zhuhai Hongjiacheng Technology `1SS181` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T17:02:41+08 | <https://datasheet.lcsc.com/datasheet/pdf/dac56525c3d1131be0bf14db9573e868.pdf?productCode=C7502730> (retrieved 2026-11-23) | `510ded7cd6ad8e0dc2d4307588106c740c3d607dd6279f8256f6911eee50a1f0` |
| `hongjiacheng-baw56.pdf` | Zhuhai Hongjiacheng Technology `BAW56`, `BAV70`, `BAV99` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T15:59:34+08 | <https://datasheet.lcsc.com/datasheet/pdf/e727cf2ca6f9dcee45daf62a82eb58de.pdf?productCode=C7502729> (retrieved 2026-11-23) | `dd9e0c7e48eb57de3562154a09de064485d72c474c0c2a233d7b0b0051d8b33d` |
| `jscj-bav70.pdf` | Jiangsu Changjing Electronics Technology `BAV70` | Rev. - 2.1, release date not printed; 4 pages; PDF created 2014-06-27T14:40:55+08 | <https://datasheet.lcsc.com/datasheet/pdf/6e2e0793b76aba6348e571f5e0d12d7d.pdf?productCode=C68978> (retrieved 2026-11-23) | `2688a2ac8f7576e7ffa8b58c76f9ff025cd61a80053774b2a07b9cbee540b07d` |
| `hongjiacheng-mmbd4148cc.pdf` | Zhuhai Hongjiacheng Technology `MMBD4148CC`, `MMBD4148SE` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-15T11:04:47+08 | <https://datasheet.lcsc.com/datasheet/pdf/82438fce387991eb0541057672339063.pdf?productCode=C17179589> (retrieved 2026-11-23) | `966ee3d7e3cdce1e6bac0bf3c026375d8ab286fe0f952241eba96c280b1991ac` |
| `nexperia-bav99.pdf` | Nexperia `BAV99,215` | BAV99 v.9 (p. 8), released 20220701; 10 pages; PDF created 2022-06-30T10:11:04+02 | <https://datasheet.lcsc.com/datasheet/pdf/8b7720fc960f8626e375ebd15030b1eb.pdf?productCode=C2500> (retrieved 2026-11-23) | `826c982f4f2bbefcc047abea7ed2be517c09cf46bf61c10c25e4b7c378369b2f` |
| `hongjiacheng-1ss226.pdf` | Zhuhai Hongjiacheng Technology `1SS226` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-21T16:11:06+08 | <https://datasheet.lcsc.com/datasheet/pdf/a75e784da670e5a889f5d1ef6294667c.pdf?productCode=C7502731> (retrieved 2026-11-23) | `f45345cde27d54e5828bf7b7ef853f8e02cb837d29d956b0854d86498e18f511` |
| `hongjiacheng-bas21s.pdf` | Zhuhai Hongjiacheng Technology `BAS21S`, `BAS21` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T16:39:42+08 | <https://datasheet.lcsc.com/datasheet/pdf/0fbbd8d1253ef4d4fca3e4bf77ef3400.pdf?productCode=C7502726> (retrieved 2026-11-23) | `7307f871b63acfa5103212e8eb2c20de954f0b7649741f9f9a30292ea144f89a` |
| `hongjiacheng-mmbd4148.pdf` | Zhuhai Hongjiacheng Technology `MMBD4148` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-01-14T15:49:22+08 | <https://datasheet.lcsc.com/datasheet/pdf/37d5d2a9d528474b6e54b918a812453f.pdf?productCode=C7502723> (retrieved 2026-11-23) | `1cd59e50afde722eb1ba61498d37321604765c9271d687dfb0aeec1d2a61e40d` |
| `hongjiacheng-bzx84c10.pdf` | Zhuhai Hongjiacheng Technology `BZX84C10`, `BZX84C12`, `BZX84C15`, `BZX84C16`, `BZX84C18`, `BZX84C30`, `BZX84C33`, `BZX84C3V3`, `BZX84C4V7`, `BZX84C5V1`, `BZX84C5V6`, `BZX84C6V8`, `BZX84C7V5`, `BZX84C8V2` | Rev:2.1, release date not printed; 4 pages; PDF created 2025-10-22T10:18:03+08 | <https://datasheet.lcsc.com/datasheet/pdf/f099154a6640c0e8db3f25979c3cb868.pdf?productCode=C19077470> (retrieved 2026-11-23) | `a65683624fb8339f543bc425912e7a72a24a98329b1abe997248f4bab1b3f28f` |
| `hongjiacheng-mmbz5226b.pdf` | Zhuhai Hongjiacheng Technology `MMBZ5226B` | Rev:2.0, release date not printed; 5 pages; PDF created 2024-12-26T09:44:34+08 | <https://datasheet.lcsc.com/datasheet/pdf/98166673f74005a3112794aa1c0a6584.pdf?productCode=C22395543> (retrieved 2026-11-23) | `70f2a42e67f954cbb867d8c40b052f7729449890fc8313249be52a26a7aaede1` |
| `hongjiacheng-bzt52c.pdf` | Zhuhai Hongjiacheng Technology 38 parts of the sheet "BZT52C2V0 THRU BZT52C75", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.1, release date not printed; 4 pages; PDF created 2025-10-17T17:06:19+08 | <https://datasheet.lcsc.com/datasheet/pdf/02a7f2c734d5d8407bcaa05ee2a504ab.pdf?productCode=C19077394> (retrieved 2026-11-21) | `6c66d1a4354d67a86200f0764e0b71641731b67985e0618cf7cd05147392799a` |
| `hongjiacheng-bzt52b.pdf` | Zhuhai Hongjiacheng Technology 33 parts of the sheet "BZT52B2V4 THRU BZT52B51", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.1, release date not printed; 4 pages; PDF created 2025-10-17T16:45:41+08 | <https://datasheet.lcsc.com/datasheet/pdf/f40846d466181559619b2b5842287d4a.pdf?productCode=C19077392> (retrieved 2026-11-21) | `c3d1a56ad4cf88ad4e1d441ec669d924f44101b1115d45afbe67a31912c6cedb` |
| `hongjiacheng-mmsz.pdf` | Zhuhai Hongjiacheng Technology 47 parts of the sheet "MMSZ5221B THRU MMSZ5267B", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.0, release date not printed; 5 pages; PDF created 2024-12-23T13:38:15+08 | <https://datasheet.lcsc.com/datasheet/pdf/26ade382493570f6ac7aa9df8c9e3d26.pdf?productCode=C19077421> (retrieved 2026-11-21) | `8894d63b414fbe8314e4e18e317b682da3265f03cc92ac8f6b0c39290733bcd2` |
| `hongjiacheng-mm1z.pdf` | Zhuhai Hongjiacheng Technology 39 parts of the sheet "MM1Z2V0B THRU MM1Z75B", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.0, release date not printed; 4 pages; PDF created 2024-12-20T13:55:32+08 | <https://datasheet.lcsc.com/datasheet/pdf/907cba31244dca3d738fcc4264c58834.pdf?productCode=C22379455> (retrieved 2026-11-21) | `9f5d3f31d25ed073fe1ae2a9d58eae425ac98c4aa6ff09f27b6139fd751fcd32` |
| `hongjiacheng-mm1w.pdf` | Zhuhai Hongjiacheng Technology 50 parts of the sheet "MM1W3V3 THRU MM1W330", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.1, release date not printed; 4 pages; PDF created 2025-10-27T09:57:37+08 | <https://datasheet.lcsc.com/datasheet/pdf/077faed2dc2c01fa087e9a56234c9cca.pdf?productCode=C22395523> (retrieved 2026-11-21) | `cf075e0c300108c6ea1551b5e4dd9ebb79ea55e1648137fb9ac4fb2599fc0db5` |
| `hongjiacheng-mm1z-plain.pdf` | Zhuhai Hongjiacheng Technology 38 parts of the sheet "MM1Z2V0 THRU MM1Z75", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.0, release date not printed; 4 pages; PDF created 2024-12-20T13:57:15+08 | <https://datasheet.lcsc.com/datasheet/pdf/44ee01ca47161f6247bcc46511132ce1.pdf?productCode=C22379459> (retrieved 2026-11-21) | `ab0465caa1e7182c25cea543e08d09267f4952ed72ea61cddfe7518cf72802ee` |
| `hongjiacheng-mmsz46.pdf` | Zhuhai Hongjiacheng Technology 40 parts of the sheet "MMSZ4678 THRU MMSZ4717", listed with their pages in `hongjiacheng-zener.evidence.md` | Rev 2.0, release date not printed; 3 pages; PDF created 2024-12-23T14:37:24+08 | <https://datasheet.lcsc.com/datasheet/pdf/dac6e12c937791d32d23d0e535417713.pdf?productCode=C22395546> (retrieved 2026-11-21) | `7e26b0bbf6705808fbe7dc64ea9e0979798de5ea38ca0d680d4de83e200d2dfc` |
| `hongjiacheng-bzt52c-s.pdf` | Zhuhai Hongjiacheng Technology 38 parts of the sheet "BZT52C2V0S THRU BZT52C75S", listed with their pages in `hongjiacheng-zener-sod323-sod523.evidence.md` | Rev 2.2, release date not printed; 4 pages; PDF created 2026-07-29T09:50:25+08 | <https://datasheet.lcsc.com/datasheet/pdf/da7020b76914ad0b2f5b3664460f5791.pdf?productCode=C19077436> (retrieved 2026-11-24) | `3d9882637a5b80be777b6d42817035de230997ffe42e6afd07792b32f5dcf617` |
| `hongjiacheng-bzt52b-s.pdf` | Zhuhai Hongjiacheng Technology 31 parts of the sheet "BZT52B2V4S THRU BZT52B43S", listed with their pages in `hongjiacheng-zener-sod323-sod523.evidence.md` | Rev 2.1, release date not printed; 4 pages; PDF created 2025-10-17T16:55:02+08 | <https://datasheet.lcsc.com/datasheet/pdf/e40425804de514f0c09e3b3c6307a38e.pdf?productCode=C19077434> (retrieved 2026-11-24) | `87bea27fd91b986c7afce9b8243eb44a1b92d486298655fe18f25d4983e112a8` |
| `hongjiacheng-mm3z.pdf` | Zhuhai Hongjiacheng Technology 38 parts of the sheet "MM3Z2V0 THRU MM3Z75", listed with their pages in `hongjiacheng-zener-sod323-sod523.evidence.md` | Rev 2.0 (the text layer also carries a 'Rev:1.1' footer on every page), release date not printed; 5 pages; PDF created 2024-12-23T14:30:40+08 | <https://datasheet.lcsc.com/datasheet/pdf/ae51c78fc809956dc743a33dab347e8a.pdf?productCode=C19077452> (retrieved 2026-11-24) | `3fc3946e86a317487173204a178325698f9b3eee4b529ef343595bfd6592e32d` |
| `hongjiacheng-mmsz-s.pdf` | Zhuhai Hongjiacheng Technology 35 parts of the sheet "MMSZ5221BS THRU MMSZ5259BS", listed with their pages in `hongjiacheng-zener-sod323-sod523.evidence.md` | Rev 2.1, release date not printed; 4 pages; PDF created 2026-06-30T15:53:11+08 | <https://datasheet.lcsc.com/datasheet/pdf/fd38dbf7891eeab523fe4c8bd002891d.pdf?productCode=C22395562> (retrieved 2026-11-24) | `e7454164572e2898569fd468a48bce5e987711981cc1baadea5eae99ef9ceb64` |
| `hongjiacheng-bzx584c.pdf` | Zhuhai Hongjiacheng Technology 31 parts of the sheet "BZX584C2V4 THRU BZX584C43", listed with their pages in `hongjiacheng-zener-sod323-sod523.evidence.md` | Rev 2.0, release date not printed; 4 pages; PDF created 2025-10-22T10:28:06+08 | <https://datasheet.lcsc.com/datasheet/pdf/0616ec44077a33f8714ebe4dd4ca197c.pdf?productCode=C19077462> (retrieved 2026-11-24) | `c4ac9f75220354cedb1b2f26c0dcc975221a01cccffdec7a3214030380b9c5ed` |

## SMAJ family (`diode` 0.1.8)

400 W transient voltage suppressors in SMA (DO-214AC), added 2026-12-01. The
family model is the SMBJ one: a device per pin table and standoff voltage, a
part per stocked member, and the maker only at part level. The series is
second-sourced under the same type numbers.

| Family | Device | Pins | Members included (part: maker MPN, LCSC candidate, snapshot stock) |
|---|---|---|---|
| SMAJ unidirectional ("A"), 33 V | `TVS_SMAJ_Uni` | `Cathode` 1 (band end), `Anode` 2 | `TVS_HONGJIACHENG_SMAJ33A`: Hongjiacheng `SMAJ33A`, no supplier number (absent from the 2026-10-30 snapshot) |
| SMAJ bidirectional ("CA"), 33 V | `TVS_SMAJ_Bi` | `IO1` 1, `IO2` 2, interchangeable, no band | `TVS_HONGJIACHENG_SMAJ33CA`: Hongjiacheng `SMAJ33CA`, C19077549, 189,969 |

- **Membership rule.** As for SMBJ: one outline, one two-terminal pin table
  per polarity, and an unidirectional part needs a cathode band. The 33 V pair
  comes from one row of the sheet (Hongjiacheng Rev 2.2 p3, marking CM
  unidirectional against YM bidirectional) and the band notes are on p2.
- **Why only 33 V.** The part came from a design, not from a catalogue sweep:
  `SMAJ33A` is declared in a production design and was missing from the
  library. The series runs 3.3 to 440 V and is not enumerated here. Adding the
  next voltage follows the SMBJ procedure: read that row, confirm a supplier
  number for the exact MPN, add a device carrying `voltage_rating` = VRWM and
  one part per stocked maker. The 33 V devices cannot take another voltage.
- **`voltage_rating` is 33 V on both devices**: VRWM, the standoff voltage
  D001 compares with the rail annotation. VC 53.3 V at 7.5 A is a transient
  rating and is deliberately not the field's value.
- **Land.** `do214::DIOM5026X241N`, unchanged, with the same 1.70 mm-wide
  waiver against this series' table-only M row that `do214`'s README records
  (open question 1 there): the SMAJ rows ask M 2.26 mm minimum while the SS34
  sheet and Diodes Incorporated both give 1.70 mm, and the SMA lead is at most
  1.65 mm wide. No new geometry, so no pixel measurement.
- **Not bound, and why.** Neither part carries a `supplier lcsc` clause. The
  only preview reading on this land is for SS34; a unidirectional TVS half a
  turn off is fitted backwards, so the rotation cannot be assumed, and the
  unidirectional 33 V part has no catalogue number at all.
- **Evidence.** `hongjiacheng-smaj.evidence.md` records the document, the
  hash, the rows read and what was not verified. The vendored copy is the same
  file `do214` recorded on 2026-11-07 from a different member's product page,
  byte for byte.

| File | Maker and parts | Revision | Source (retrieved) | SHA-256 |
|---|---|---|---|---|
| `hongjiacheng-smaj.pdf` | Zhuhai Hongjiacheng Technology `SMAJ33A`, `SMAJ33CA` (the series sheet, 3.3-440 V) | Rev 2.2, release date not printed; 5 pages; PDF created 2026-06-23, modified 2026-09-10 | <https://datasheet.lcsc.com/datasheet/pdf/f3d2c9df3269749880b305befd579c39.pdf?productCode=C19077549> (retrieved 2026-12-01) | `3ff5a7b8618e9ea109acec3fdfefba71442e321ac3cd4461702f08964d205947` |

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `diodes-inc-bav16w-1n4148w-datasheet.digest.md` | `diodes-inc-bav16w-1n4148w-datasheet.pdf` | draft |
| `nexperia-pmeg6010elr-datasheet.digest.md` | `nexperia-pmeg6010elr-datasheet.pdf` | draft |

## Bourns SMAJ and ST SM6T (diode 0.2.10 candidate)

These are separate manufacturer patterns within this package. Existing
DO-214 lands and bindings are unchanged. The two private PDF copies are
identified by their retrieval records and actual digests, with no independent
online verification. This candidate departs from the default PDF shipping
policy because redistribution permission is unestablished. No vendor CAD
was used. The family records give page references and electrical tables.

| Record | MPNs | Revision | Recorded source | SHA-256 |
|---|---|---|---|---|
| `bourns-smaj.evidence.md` | SMAJ12CA SMAJ15CA SMAJ22CA SMAJ24A SMAJ40A SMAJ40CA SMAJ48A SMAJ48CA SMAJ5.0A SMAJ5.0CA SMAJ6.0A SMAJ6.0CA SMAJ60CA | 09/20 | <https://www.bourns.com/docs/Product-Datasheets/SMAJ.pdf> | `39fd714538fc4ff8f6f43bdae9f11b5278a0e80fe32bfec07b2391d7df069195` |
| `st-sm6t.evidence.md` | SM6T10A SM6T12A SM6T15CA SM6T22CA SM6T24CA SM6T30CA SM6T33CA SM6T39CA SM6T56CA SM6T68A SM6T68CA SM6T6V8CA | DS0684 Rev 15, April 2026 | <https://www.st.com/resource/en/datasheet/sm6t12a.pdf> | `32ee1ff8300e6eb51e1a48fbabd9e6e5988ddb66a182e1b295f8fa4f835b4e6e` |

For A, put Cathode (1, band, left in top view) on the positive line and
Anode (2) on the lower potential for reverse avalanche protection. Negative
excursions forward bias the junction. See [TVS shunt polarity](#tvs-shunt-polarity)
for D002. CA clamps either polarity, with interchangeable IO1 and IO2
and no band. D001 checks annotated net voltages individually. Verify the
actual terminal differential and surge waveform separately.

Silk, reference positions and courtyards are library choices. Both patterns
use ordinary SMD paste and mask openings, without drilled features, special
stencil treatment or an exposed pad. The generated bodies use the dimensioned
drawings directly (see `drawn-outline.evidence.md`). No redistributable vendor
model was supplied. The shared KiCad models do not reach these maximum heights.

## Littelfuse SMB candidate

The 0.2.10 candidate also includes the following exact orders. Each family
has its own record for both declarations. The URLs below identify the
private inputs as retrieved on 2026-12-24 UTC. The offline evidence set
precludes a direct vendor fetch. Redistribution rights are unestablished,
so this candidate uses records only under the section 2 exception in
LIBRARY.md. No vendor CAD or third-party footprint was used.

| Record | Orders | Revision | Actual source | SHA-256 |
|---|---|---|---|---|
| `littelfuse-p6smb.evidence.md` | P6SMB15A P6SMB220A P6SMB220CA P6SMB24A P6SMB33A P6SMB36A P6SMB39A P6SMB43A | BA.06/28/21 | <https://media.soselectronic.com/KatList/Littelfuse/p6smb.pdf> | `1c25a0f764672b4db2df7a8de73a5d669b27e90528121ac3c8501e3c96aeb288` |
| `littelfuse-smbj.evidence.md` | SMBJ14CA SMBJ22CA SMBJ28CA SMBJ33A SMBJ48CA SMBJ7.0A SMBJ75A | 06/03/20 | <https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/12/Littelfuse-TVS-Diode-SMBJ-Datasheet.pdf> | `9d10744da0da3b4b5400bbc060bd1c0ccc6e20de92c5c37eb46b34c03001607a` |

The independent distributor reference is the Littelfuse panel on page 1
of `inputs/phase2/doc/zlf-smb-p6-dk.pdf` (one page, no printed revision,
PDF creation February 2008, 152407 bytes, dated retrieval in the adjacent
.pdf.source.json). Source <https://media.digikey.com/pdf/New%20Cat%20Page/082/Littelfuse/SMBJ%2C%20P6SMB%28J%29%20Series.pdf>,
SHA-256 `fd9b06d02dd1291727e5c2946bc6ba2a104208570b424d96be07426eb58b63df`.
It corroborates the families, value rows, A/CA options, standoffs,
breakdown ranges, leakage, 600 W class, cathode orientation and the
2.16 / 2.74 / 2.16 by 2.26 land. Ignore distributor suffixes and the
separate P6SMBJ series. Its 2.44 height differs from both later tables.
Use the dated six-page sheets for the exact codes, clamp currents and
limits, pulse conditions, packaging and height. Both carry Littelfuse
branding, revision footers and agency file E230531. Neither third-party
host establishes manufacturer custody or authorized distribution. The
P6SMB record preserves the embedded vendor link. No equivalent SMBJ
download address was available. Confirm provenance before publication.

### Land and connection choices

For both drawings (p. 5, mm), use J and L at minimum, K at maximum and
I at minimum. The shared DO-214AA land has only 2.10 mm pad length.
The new pad extends from 1.37 to 3.53 on either side of centre. At G max
5.59 the toe margin is 0.735. With G min 5.21 and E max 1.52 the heel
can extend 0.285 inside the gap. At A max 2.20 the side margin is 0.03.
These are centred limits. Check tolerances, fillets, thermal copper and
assembly process separately. Use ordinary SMD mask and paste, no holes.
Silk and the 8.4 by 5 courtyard are library choices, clearing the copper
by 0.67 longitudinally and the maximum case width by 0.53 per side.
See `drawn-outline.evidence.md` for generated bodies.

For positive-line shunt protection connect pad 1 (band, Cathode) to the
line and pad 2 (Anode) to return. See [TVS shunt polarity](#tvs-shunt-polarity)
for D002. CA has interchangeable IO1 and IO2. D001 reads each annotated
net against VR.
Check the terminal differential, polarity and actual surge separately.

## Littelfuse SMAJ candidate

| Record | Orders | Revision | Actual source | SHA-256 |
|---|---|---|---|---|
| `littelfuse-smaj.evidence.md` | SMAJ14A SMAJ14CA SMAJ15A SMAJ250A SMAJ26A SMAJ26CA SMAJ30A SMAJ30CA | 2011-11-17 16:25 | <https://datasheet.octopart.com/SMAJ30CA-Littelfuse-datasheet-11547152.pdf> | `6cc98530f686dabe3ff25f9695dfe3529d686065979caf134569b1689077e972` |

The five-page copy retrieved on 2026-12-24 UTC identifies Littelfuse
and the 400 W SMAJ series on the pages themselves. Its footer gives
<http://www.Littelfuse.com/series/SMAJ.html> as a series reference.
The offline set provides no verified vendor PDF URL or proof of mirror
authorization, equivalence or currency. Confirm these before publication.
Keep the record alone for this candidate because redistribution rights
are unresolved (LIBRARY.md section 2). No vendor CAD was used.

The DO-214AC drawing on page 4 sets the land limits for both versions.
The shared 1.70 mm wide pad falls short of I. See the record for the
2.10 by 1.80 mm choice and clearance limits. Follow the same
[TVS shunt polarity](#tvs-shunt-polarity) as for SMB. Identify the maker,
order, package and band before assembly. BK also occurs on a bidirectional
SMB order.

## Nexperia BZV55 reflow candidates

[The BZV55 evidence record](nexperia-bzv55.evidence.md) lists every full
order (28 B and four C grades), its test conditions and the SOD80C land
derivation. Each `,115` order appears in the 2026-12-24 extract of the
[Nexperia series page](https://www.nexperia.com/products/diodes/zener-diodes/serie/bzv55-series/).
An unsuffixed type leaves the original packing unknown.

The [manufacturer PDF endpoint](https://assets.nexperia.com/documents/data-sheet/BZV55_SER.pdf)
failed DNS resolution on 2026-12-24. The [LCSC archive request](https://datasheet.lcsc.com/datasheet/pdf/83fd0426b0c64cc2f449df88b04de99a.pdf?productCode=C426816)
returned [this copy](https://datasheet.lcsc.com/datasheet/pdf/83fd0426b0c64cc2f449df88b04de99a.pdf)
of Nexperia BZV55_SER Rev. 5, 26 January 2011, 13 pages, SHA-256
`1615551d4d7a75da21bec868368dc2b067d5dbaf13ef2b12e3628ef1e78ed613`.
Pages 1–6 cover pins and limits, p. 7 pulse behaviour, pp. 8–9 outline,
packing and soldering, p. 10 revision history and p. 11 licensing language.
No vendor CAD was used.

Internal review only. The PDF stays out pending verification of the mirror,
currency, redistribution rights and maintainer acceptance of evidence-only
storage under LIBRARY.md section 2. No exception has been approved.

## Littelfuse DO-201 and SMC

The [1.5KE order table](littelfuse-1_5ke.evidence.md) covers fourteen
orders and the [SMCJ table](littelfuse-smcj.evidence.md) covers twelve.
Each table links the current manufacturer sheet and gives the separately
hashed reading copy, revision and page references. The 1.5KE readings
agree with the same 2020 revision. For SMCJ the 2015 reference drawing
agrees with the 2025 metric table on p. 5. Check the D lower limit
against a controlled drawing. SMCJ440CA is not included. Use the package
specific copper and markings. See [TVS shunt polarity](#tvs-shunt-polarity)
for the D002 check.

The manufacturer PDF endpoints returned HTTP 403 to direct binary
retrieval on 2026-12-28. Manufacturer pages were read through their
online PDF text. The record names each separate manufacturer's sheet
as served by LCSC, with file size, page count and SHA-256. Those
files were checked for identity and revision and the relevant pages
rendered for dimensional review. No hash is attributed to the online
text. The reading copies support this candidate. Confirm the current
controlled drawings or an authorized source before publication.

Keep just the local records. [Littelfuse Website Terms of Use](https://www.littelfuse.com/en/legal/website-terms-of-use)
restrict public distribution without prior written consent
(LIBRARY.md §2, condition 1). No manufacturer PDF or CAD file is
included. The written tables record engineering checks on these orders.

## Littelfuse 1.5SMC

The [1.5SMC order table](littelfuse-1_5smc.evidence.md) covers
1.5SMC300A, 1.5SMC440A and 1.5SMC480A on `LITTELFUSE_SMC_A`.
The [manufacturer sheet](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5smc_datasheet.pdf?assetguid=4699ae45-ea3d-42d5-90f2-b76a7b7f12c3),
JC. 02/27/25 v.2, was read on 2027-01-02 (pp. 1–2 and 5–6).
The order numbers encode nominal breakdown. The three reverse
standoffs are 256, 376 and 408 V respectively. Only the first is
single die. The two stacked parts have a 2000 W peak rating for
the specified non-repetitive 10/1000 µs pulse.

The [earlier Octopart copy](https://datasheet.octopart.com/1.5SMC15A-Littelfuse-datasheet-178266833.pdf),
GD. 10/19/23, six pages, 206,816 bytes, SHA-256
`1e4409260a1b2e15996228cdfd6214cf7414594ebeae8d1fdcf27bdef0c0fb5c`,
provides a rendered cross-check of the electrical rows, band and pad
limits and the p. 6 order key. Only this earlier printing was hashed.
Confirm the current controlled sheet before release. No vendor CAD was
used. Keep only the evidence record under LIBRARY.md §2 condition 1.
The [Littelfuse Website Terms of Use](https://www.littelfuse.com/en/legal/website-terms-of-use)
require prior written consent for public redistribution (§3(a)).

## Vishay horizontal glass diodes · 0.3.1 candidate

The [BZX55C record](vishay-bzx55.evidence.md) lists 13 independent
reel orders. The [BZT03C record](vishay-bzt03.evidence.md) lists seven.
Each links the distributor's entry for the exact MPN. The source names
have no packing suffix and remain separate. Use the electrical limits
in the manufacturer's tables. No LCSC code or supplier rotation is inferred.

The [mechanical record](vishay-axial.evidence.md) specifies two library
lands on 10.16 mm centres. Verify the lead form, polarity and insertion
with the intended process. The DO-35 option requires a different pitch
from the 7.62 mm source. No vendor CAD or fitted 3D model is included.

Checked 2027-01-02. Keep only local evidence records under LIBRARY.md §2
condition 1. The [Vishay website terms](https://www.vishay.com/docs/47140/vishay%20website%20terms%20of%20use.pdf)
on p. 1 restrict redistribution without authorization. This package
includes no copy of those PDFs.

| Local record | Manufacturer document | Revision and date | Evidence | SHA-256 |
|---|---|---|---|---|
| `vishay-bzx55.evidence.md` | [85604 BZX55-Series](https://www.vishay.com/docs/85604/bzx55.pdf) | 2.0, 07-Nov-2024 | pp. 1–2, 5 | `f32a337b23a25f8ce84cdeec8a532ddeed894b7982848d1ed78be29fb7f34902` |
| `vishay-bzt03.evidence.md` | [85599 BZT03-Series](https://www.vishay.com/docs/85599/bzt03.pdf) | 1.8, 11-Sep-2019 | pp. 1–3 | `02476aeceb979dc3c76a73ad0c4963bbb2a0de7aeb4e8b15897863a25cbb8215` |
| `vishay-axial.evidence.md`, `vishay-bzt03.evidence.md` | [84006 SOD-57](https://www.vishay.com/docs/84006/sod-57.pdf) | 1.0, 24-Nov-2021 | p. 1 | `5e1b751b86e78058dc47ec3e4921be8109cd3f72c67864fb7bb1668f29730100` |
| `vishay-axial.evidence.md`, `vishay-bzx55.evidence.md` | [86158 Trim and form](https://www.vishay.com/docs/86158/trimandformprocessrec.pdf) | 25-Apr-2018 | pp. 1–2 | `832aeaa5a8168cd78e2fd0021e12942e981e8670fac2c6a7d800a1b89ed6d48e` |
| `vishay-bzt03.evidence.md` | [88912 Body marking](https://www.vishay.com/docs/88912/diodesgroupbodymarking.pdf) | 24-Sep-2026 | p. 26 | `1ee40518a401d5279432cde6c345b7af3e82abe55d83b389d3f196586f2b5114` |

## Littelfuse SMF bidirectional TVS · 0.3.2 candidate

The [electrical record](littelfuse-smf.evidence.md) covers SMF5.0CA,
SMF17CA, SMF24CA and SMF28CA. Use the reverse standoff voltage as
the continuous limit. Check clamping voltage, pulse shape and leakage
separately. The bidirectional leakage multiplier on p. 2 applies to
SMF5.0CA. Neither terminal has a cathode assignment.

The [land record](littelfuse-smf-land.evidence.md) derives 2.90 mm pad
pitch from the manufacturer's suggestion. The source has 3.12 mm pitch.
Review the copper, mask, stencil and solder joints before assembly.
There is no distributor binding or fitted 3D model.

Checked 2027-01-02. LIBRARY.md §2 condition 1 applies. Redistribution
rights have not been established, so the package carries notes only.

| Local record | Document | Revision and date | Evidence | SHA-256 |
|---|---|---|---|---|
| `littelfuse-smf.evidence.md`, `littelfuse-smf-land.evidence.md` | `SMF5.0CA`, `SMF17CA`, `SMF24CA`, `SMF28CA` [Littelfuse SMF Series](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af) | JC 11/02/23 | pp. 2, 5–6 | Online reading, no file digest |
| `littelfuse-smf.evidence.md` | `SMF5.0CA`, `SMF17CA`, `SMF24CA`, `SMF28CA` [SMF Series on Octopart](https://datasheet.octopart.com/SMF18A-Littelfuse-datasheet-170905047.pdf) | GD 05/18/23 | pp. 2, 5–6 | `0afc718a2d9377c7b3733d5f00dfa069b7bc52a7f68345baf9ea877c0e4a3eac` |
