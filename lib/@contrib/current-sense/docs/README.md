# Current-sense amplifier source documents

This package provides Texas Instruments `INA240A3D` with the
`soic::TI_D0008A_4214825C` land from soic 0.4.2.

- [Retained TI datasheet](ti-ina240-sbos662c.pdf): SBOS662C, July 2016,
  revised December 2021, 39 pages; pin table (Table 6-1) on PDF page 3 and
  the D0008A land drawing, 4214825/C (02/2019), on PDF pages 33-35.

The original source is <https://www.ti.com/lit/ds/symlink/ina240.pdf>
(1,935,358 bytes; retrieved 2026-12-05). The unmodified manufacturer PDF
retains Texas Instruments copyright; the package's MIT license applies to the
authored declarations and notes.

SHA-256:

```text
0ed9568bacb908c3d8476ddc2dd1e76134995ed2af1d55590d950b9f1daa64e9  ti-ina240-sbos662c.pdf
```

## INA240A3D (0.1.0)

- **Pins read.** PDF page 3, Table 6-1, the `D` (SOIC) column: IN- 1, GND 2,
  REF2 3, NC 4, OUT 5, VS 6, REF1 7, IN+ 8. The `PW` (TSSOP) column is a
  different order in the same table, so the D column was followed column by
  column rather than row by row.
- **Gain is in the ordering code.** The four gain versions are A1 20 V/V,
  A2 50 V/V, A3 100 V/V and A4 200 V/V (PDF page 1). A3 is modelled here; the
  other three share every pin and differ only in a fixed internal gain, so
  they would be members of this device rather than devices of their own. None
  of them is in the demand list, so none is declared.
- **Pin 4 is reserved.** The table says "connect to ground or leave floating",
  which is why it is `optional` and `passive` rather than a required
  connection.
- **References are inputs, not outputs.** REF1 and REF2 set the output
  midpoint and must be driven to 0 V..VS; the part does not generate them.
- **Land.** The sheet's own package pages print D0008A, drawing 4214825/C
  (02/2019), the drawing `soic::TI_D0008A_4214825C` encodes, so the land is
  reused unchanged.
- **Not modelled.** The TSSOP (`PW`) ordering codes are a different land and
  were not on the demand list.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. This one is a draft created on 2026-12-08, when the document first shipped without one.

| Digest | Document | Status |
|---|---|---|
| `ti-ina240-sbos662c.digest.md` | `ti-ina240-sbos662c.pdf` | draft |
