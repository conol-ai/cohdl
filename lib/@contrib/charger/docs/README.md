# Charger source manifest

Retrieved and audited on 2026-08-04. Entries ending in `.evidence.md` are
repository-authored evidence records; their SHA-256 values identify the
upstream manufacturer PDF, which is not redistributed here.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `sgm41562a-sgm41562b.pdf` | `SGM41562BXG/TR` | SG Micro SGM41562A/B datasheet REV. A.1, January 2022 | <https://www.sg-micro.com> | `e3fcb1f1662400261dfe60b6376fcc269c49ca0839f4d64a0cebb596835008fe` |
| `bq25185.evidence.md` | `BQ25185DLHR` | Texas Instruments BQ25185 datasheet SLUSF65B, revised August 2026 | <https://www.ti.com/lit/ds/symlink/bq25185.pdf> | `c73ed7d63e6532bb05e26df30edd37c6ac2de310c1222a84a77625e15e133684` |
| `ti-bq2407x.pdf` | `BQ24072RGTR`, `BQ24073RGTR`, `BQ24074RGTR`, `BQ24075RGTR`, `BQ24079RGTR` | Texas Instruments BQ2407x datasheet SLUS810N, revised October 2021 | <https://www.ti.com/lit/ds/symlink/bq24073.pdf> | `4fe4e4f9855501f83b400c6932e3098439e51c50539e40dc45b44a8d509e8db1` |

SHA-256 checksums:

```text
e3fcb1f1662400261dfe60b6376fcc269c49ca0839f4d64a0cebb596835008fe  sgm41562a-sgm41562b.pdf
c73ed7d63e6532bb05e26df30edd37c6ac2de310c1222a84a77625e15e133684  bq25185.pdf (upstream, not vendored)
4fe4e4f9855501f83b400c6932e3098439e51c50539e40dc45b44a8d509e8db1  ti-bq2407x.pdf
```

## Retrieval notes

The manufacturer endpoint blocked automated binary retrieval. The manufacturer-authored document was retrieved from authorized distributor LCSC (part C5153801).

## SGM41562B I2C pins required in 0.2.0

Re-audited pages 13, 17, 20, 22, 25, 27 and 31 on 2026-11-07. Earlier
versions marked `SDA` and `SCL` of `SGM41562B` `optional`, with a comment
that the charger runs on standalone defaults without a host. It does not.
After a power-on reset the device is in default mode with `CEB = 1`, charge
disabled, and "by default the battery will not be charged after a reset"
(p. 17; REG01 D[3] power-on value 1, p. 20). With input power and no I2C
write, the watchdog, set to 40 s when the input is detected, power-cycles
`SYS` and returns the device to default mode (p. 13, p. 22, Figure 9 on
p. 27). A host at I2C address 03H (p. 20, p. 25) must write `CEB = 0`.

0.2.0 marks `SDA` and `SCL` `required`, so a design that leaves either open
now fails `check`. Wire both to the host with a 10 kΩ pull-up each (p. 3).
The comment on `VDD` now also gives the 1 µF capacitor of the typical
application and its BOM (p. 1, p. 31) next to the 0.1 µF minimum (p. 3).
Pin names, ball numbers, the part identity and the land are unchanged.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `sgm41562a-sgm41562b.digest.md` | `sgm41562a-sgm41562b.pdf` | draft |

## BQ2407x family in 0.4.1

Added on 2026-12-25 from SLUS810N (pp 6-11, 27, 44-45, 52-54): three devices
and five RGTR order codes. Pin 15 is TD (BQ24072, BQ24073), ITERM (BQ24074)
or SYSOFF (BQ24075, BQ24079), so the pin table is three devices rather than
one; the remaining pins and the land are shared. The land is TI's RGT0016C
example board layout (drawing 4222419/E), the drawing named in Table 6-1's
PACKAGE column and shipped on p53, though Figures 7-1 to 7-3 still title the
older RGT0016B name for four of the codes. It repeats the geometry of
`dcdc::FP_TI_RGT0016C` from the same drawing and carries a no-body record in
`models/FP_TI_RGT0016C.no-body.md`. Only the RGTR code of each device is
declared, not the RGTT small-reel or RGTRG4 codes. The datasheet is
redistributed as `ti-bq2407x.pdf`; its digest is not written yet.
