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

## Footprint frame change in 0.2.0

Version 0.2.0 follows soic 0.3.0, which turned `soic::TSSOP24P65_TI_PW0024A` by a quarter turn (270) onto the
assembler's frame (library plan W3). Pad numbers and lands are unchanged, but
a design that places a part on one of these lands sees its copper turn after
`cohdl update`, with `check` and `build` still passing. Migrate the design's
`place` statements first, as the land package's README describes, with
`tools/realign_place.py`.

## PW additions in 0.3.0 (local review)

Each row links the private reading record for the exact order code. The
retrieval metadata identifies a TI URL. The local copies were checked against
the supplied digests without authenticating their origin online. Redistribution
rights are unestablished, so by the maintainer-choice exception in LIBRARY.md
section 2 only the reading records ship. This makes no claim of a vendor ban.
The previously bundled SCES584D has different bytes and pagination.

| Record | Device | Primary part | MPN | PDF revision and dates | SHA-256 |
|---|---|---|---|---|---|
| [R12112](ti-sn74abt827.evidence.md) | `SN74ABT827` | `BUFFER_SN74ABT827PW` | `SN74ABT827PW` | [SCBS159E](https://www.ti.com/lit/ds/symlink/sn74abt827.pdf) Jan 1991 / Apr 2005 | `22efb9a53b3f7213d05b41beae70d1f0ff26458897379ce9a1423504313dbcee` |
| [R12179](ti-sn74avc8t245.evidence.md) | `SN74AVC8T245` | `LS_SN74AVC8T245PW` | `SN74AVC8T245PW` | [SCES517K](https://www.ti.com/lit/ds/symlink/sn74avc8t245.pdf) Dec 2003 / Nov 2023 | `7b3fa8f3d8a970b275972fcc0c4e11b1687bba66df910bc195ecdaed820c9302` |
| [R12182](ti-sn74axc8t245-q1.evidence.md) | `SN74AXC8T245_Q1` | `LS_SN74AXC8T245QPWRQ1` | `SN74AXC8T245QPWRQ1` | [SCES892D](https://www.ti.com/lit/ds/symlink/sn74axc8t245-q1.pdf) Nov 2018 / Jan 2024 | `949ddaf9beece4d831356ba039cdf0c519afdbd56a3236bb82e5d6e3d5cc02c9` |
| [R12414](ti-sn74lvc827a.evidence.md) | `SN74LVC827A` | `BUFFER_SN74LVC827APW` | `SN74LVC827APW` | [SCAS306K](https://www.ti.com/lit/ds/symlink/sn74lvc827a.pdf) Mar 1993 / Dec 2014 | `3cb300f26ce2223f7f42acabac2b2039e49013f20235eeff1035e6aa350f1760` |
| [R12415](ti-sn74lvc828a.evidence.md) | `SN74LVC828A` | `BUFFER_SN74LVC828APW` | `SN74LVC828APW` | [SCAS347H](https://www.ti.com/lit/ds/symlink/sn74lvc828a.pdf) Mar 1994 / Mar 2005 | `959dddb564d84d5e9a816eb7321e2c192fa4d880c9ba363f9d22d85c903a6905` |
| [R12418](ti-sn74lvc8t245.evidence.md) | `SN74LVC8T245_PW` | `LS_SN74LVC8T245PW` | `SN74LVC8T245PW` | [SCES584D](https://www.ti.com/lit/ds/symlink/sn74lvc8t245.pdf) Jun 2005 / May 2026 | `a2493b65471e5c873e3f71afbe152ac4d0f9233045c5ec289bda602a4b453cf0` |
| [R12421](ti-sn74lvcc3245a.evidence.md) | `SN74LVCC3245A` | `LS_SN74LVCC3245APW` | `SN74LVCC3245APW` | [SCAS585R](https://www.ti.com/lit/ds/symlink/sn74lvcc3245a.pdf) Nov 1996 / May 2026 | `7db28552f9c968692adc932e508b7c72ced88e5e61ca44ba61b8f6293fc81100` |
| [R12423](ti-sn74lvch8t245.evidence.md) | `SN74LVCH8T245` | `LS_SN74LVCH8T245PW` | `SN74LVCH8T245PW` | [SCES637D](https://www.ti.com/lit/ds/symlink/sn74lvch8t245.pdf) Aug 2005 / May 2026 | `30d0c1c87773bd7ac7213d38ac7f56fbab266f9626b2a8387e2344905dc523c4` |

### PW0024A

Each cited copy independently contains drawing 4220208/A. No external CAD
was used. TI shows 12 leads per side at 0.65 mm pitch, 7.15 mm between end
centres, 7.7-7.9 by 4.3-4.5 mm moulding, 6.2-6.6 mm span and 1.2 mm maximum
height. The example has 1.50 by 0.45 mm lands on 5.80 mm row centres.
Rotate the top view by mapping (x, y) to (y, -x) in the y-down frame.
Pad 1 lands at (-3.575, 2.900) mm, pad 12 at (3.575, 2.900) mm.
No exposed pad or holes.

The existing soic 0.4.6 land uses square corners in place of the example's
typical R0.05. Its 8.4 by 7.8 mm courtyard allows 0.25 mm past maximum
body length and copper row extent. These are library choices. The silk
dot marks pin 1. The reference at (-4.7, 0) mm can partly hide under the
body after assembly. For a two-character reference on a sparse board, try
(-7, 0) mm in the footprint frame on a working board copy. Check clearance
against adjacent components and the board edge on both faces. Nominal
paste follows copper. Check stencil and mask with
the fabricator, including the preferred non-solder-mask-defined opening
(0.05 mm maximum expansion per side in the example). The unchanged
generated STEP represents maximum height. The soic inventory includes all
nine orders and leaves individual heights unknown. Human review is pending.

D001 applies one supply ceiling to every annotated net. On the LVC827A
and LVC828A it can flag a valid 5 V input. On the LVCC3245A it cannot
protect VCCA above 3.6 V. Verify domain limits independently. The PW-only
SN74LVC8T245_PW keeps the existing unrated PWR model intact. The pin maps
are identical. Control states, sequencing and contention on enabled buses
need circuit review. See each record before wiring.

## DW candidate

[ti-sn74lvcc3245adw.evidence.md](ti-sn74lvcc3245adw.evidence.md) SN74LVCC3245ADW · SCAS585R · <https://www.ti.com/lit/ds/symlink/sn74lvcc3245a.pdf> · 7db28552f9c968692adc932e508b7c72ced88e5e61ca44ba61b8f6293fc81100

Private reading copy only, redistribution rights unverified.
The DW and PW share the electrical map on p. 3. Use the DW drawing
on pp. 29–30 for this order.
