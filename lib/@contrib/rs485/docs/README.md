# RS-485 and RS-422 transceiver source documents

This package provides Texas Instruments `SN75176BDR` with the
`soic::TI_D0008A_4214825C` land from soic 0.4.2.

- [Retained TI datasheet](ti-sn75176b-slls101i.pdf): SLLS101I, July 1985,
  revised August 2025, 30 pages; pin table (Table 4-1) on PDF page 3 and the
  D0008A land drawing, 4214825/C (02/2019), on PDF pages 25-27.

The original source is <https://www.ti.com/lit/ds/symlink/sn75176b.pdf>
(1,157,884 bytes; retrieved 2026-12-05). The unmodified manufacturer PDF
retains Texas Instruments copyright; the package's MIT license applies to the
authored declarations and notes.

SHA-256:

```text
6967824b2ea2d9761faae26e37526c82a55a0389fd28e891406f76693238ae70  ti-sn75176b-slls101i.pdf
```

## SN75176BDR (0.1.0)

- **Pins read.** PDF page 3, Table 4-1 and the top view above it: R 1, RE 2,
  DE 3, D 4, GND 5, A 6, B 7, VCC 8. RE is renamed `RE_N` here because the
  table says the enable is active low, and the package doctrine is to spell
  the level into the name (as `load-switch` does with `EN_N`).
- **One driver, one receiver, separate enables.** DE is active high and RE_N
  is active low, so tying the two pins together turns one direction off
  whenever the other is on. That is the part's own documented behaviour and
  the reason both are `required`: a design that wants a fixed direction still
  has to drive them.
- **Bus pins.** A and B are `bidirectional` and carry no polarity beyond the
  table's "RS-422 or RS-485 data line"; the inverting/non-inverting reading is
  the receiver's, as the sheet describes it. They are not CAN lines.
- **5 V only.** VCC is "connect to 5V power source"; the SN75176B is not a
  3.3 V part. Termination, fail-safe bias and any isolation are board
  concerns and are not claimed here.
- **Land.** The sheet's own package pages print D0008A, drawing 4214825/C
  (02/2019), the drawing `soic::TI_D0008A_4214825C` encodes, so the land is
  reused unchanged.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. This one is a draft created on 2026-12-08, when the document first shipped without one.

| Digest | Document | Status |
|---|---|---|
| `ti-sn75176b-slls101i.digest.md` | `ti-sn75176b-slls101i.pdf` | draft |
