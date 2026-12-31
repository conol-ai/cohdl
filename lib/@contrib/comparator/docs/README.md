# Comparator source documents

This package provides Texas Instruments `TLV9022DR`, `TLV9032DR`,
`TLV3202AIDR` and `TLV3202AID` on the shared `soic::TI_D0008A_4214825C` land.

- [Application contract](tlv90x2-application.md): pin assignments, output
  differences, supporting circuitry, operating limits, and source provenance
  for the TLV90x2 pair.
- [Retained TI datasheet](ti-tlv90x2-snosda3h.pdf): SNOSDA3H, November 2025;
  pin table on PDF page 4 and D0008A land drawing on pages 68–69.
- [Retained TI datasheet](ti-tlv3202-sbos561c.pdf): SBOS561C, March 2012,
  revised May 2024; TLV3202 pin table on PDF page 3 and the D0008A land
  drawing, 4214825/C (02/2019), on the last pages.

The application contract records the original source URL and SHA-256.
The unmodified manufacturer PDFs retain Texas Instruments copyright;
the package's MIT license applies to the authored declarations and notes.

Documents in `docs/` (SHA-256):

```text
874c1d4f5ec1c1b4bf6c714d3fe8623d57ad6bff18b83930e3894061a0701c8a  ti-tlv90x2-snosda3h.pdf
36d5a68afe8948b881051c752db6b02780304eb8feafbc9eb397a900bbc4957e  ti-tlv3202-sbos561c.pdf
```

## TLV3202 tube and reel orders

`ti-tlv3202-sbos561c.pdf` covers `TLV3202AID` and `TLV3202AIDR` | <https://www.ti.com/lit/ds/symlink/tlv3202.pdf> | SHA-256 `36d5a68afe8948b881051c752db6b02780304eb8feafbc9eb397a900bbc4957e`.

The 40-page copy of SBOS561C lists both orders in the 29 November 2026
addendum (PDF p. 23). `COMP_TLV3202AID` selects 50 per tube (also p. 27).
`COMP_TLV3202AIDR` selects 2500 on a large reel. Both use `TLV3202_D8`,
with push-pull outputs (p. 1) and the pin map below (p. 3). GND maps to
`V_MINUS` and VCC to `V_PLUS`. Keep the outputs separate.

Pages 37–39 show outline, board and stencil. In controlling inches, the
0.061 × 0.024 lands on 0.050 pitch and 0.213 row spacing convert to
1.5494 × 0.6096 mm, 1.27 mm pitch and 5.4102 mm spacing. The shared land
turns the top view 90° counterclockwise, with pin 1 at lower left.

## TLV3202AIDR history

Added 2026-12-05 from <https://www.ti.com/lit/ds/symlink/tlv3202.pdf>
(1,756,021 bytes; retrieved 2026-12-05).

- **Pins read.** PDF page 3, "Pin Functions: TLV3202": 1OUT 1, 1IN– 2, 1IN+
  3, GND 4, 2IN+ 5, 2IN– 6, 2OUT 7, VCC 8. The pin diagram above the table is
  the same order, so the table was not the only witness.
- **Same numbers as the TLV9032, a different device.** Both are push-pull
  duals in the same body, so the pin *numbers* line up; the device is still
  separate because the rated supply window, propagation delay and quiescent
  current are the TLV3202's own (2.7 V to 5.5 V, 40 ns, 40 uA per channel).
  It is *not* a member of `TLV9032_D8`, and it is not an alternate for
  `TLV9022DR`: that one's output is open-drain and is meant to be wired-OR
  with another output, which this one's push-pull stage must never be.
- **Outputs optional.** `OUT1` and `OUT2` carry the same obligation the
  TLV90x2 devices in this package give them: an unused half may be left
  unrouted.
- **Land.** The sheet's own package pages print D0008A, drawing 4214825/C
  (02/2019) — the drawing `soic::TI_D0008A_4214825C` encodes — so the land is
  reused unchanged rather than derived from the body size.
- **Not modelled.** The single TLV3201 (SC70-5, SOT-23-5) and the VSSOP-8
  (DGK) ordering codes share the sheet but not this land; neither is in the
  demand list, so neither is declared.

## Footprint frame change in 0.2.0

Version 0.2.0 follows soic 0.3.0, which turned `soic::TI_D0008A_4214825C` by a quarter turn (270) onto the
assembler's frame (library plan W3). Pad numbers and lands are unchanged, but
a design that places a part on one of these lands sees its copper turn after
`cohdl update`, with `check` and `build` still passing. Migrate the design's
`place` statements first, as the land package's README describes, with
`tools/realign_place.py`.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `ti-tlv90x2-snosda3h.digest.md` | `ti-tlv90x2-snosda3h.pdf` | draft |
| `ti-tlv3202-sbos561c.digest.md` | `ti-tlv3202-sbos561c.pdf` | draft |
