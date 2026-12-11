# Release status: `@xinyuan/cw32` 0.1.0

First version of this package. The 58 packages published together on
2026-12-05, alongside compiler 0.11.0, are unchanged in kind by it: 0.1.0 adds
a part, not a land.

## This package's lands

This package declares no lands of its own.

`MCU_CW32L010F8P6` is bound to `soic::KICAD_TSSOP_20_4_4X6_5MM_P0_65MM`, a
KiCad-derived land that package already ships and that three other MCU
families already use. The part adds one row to that land's height record,
which is why `soic` moved 0.4.4 to 0.4.5 and why every package pinning `soic`
moved with it. The land's body and review state are unchanged.

## This release's documents

The datasheet is not retained (Rule B condition 4; see
[Sources](sources.md)) and its digest is not written yet. Nothing else in this
package is a vendor document.

## Gaps

- The digest Rule A asks for is owed: no `docs/*.digest.md` ships in 0.1.0.
- `CW32L010F8U6` (QFN20) and `CW32L010Y8M6` (SOP16) are unmodelled, because the
  library has no land for either shape; the reasons are in
  [CW32L010 integration](cw32l010.md).
- No LCSC binding: no map row and no orientation evidence were available, and
  the binding requires both.
- No body has been third-party reviewed, and this part adds none: it reuses a
  body the library already carried.

## 0.1.0

`CW32L010F8_TSSOP20` device and `MCU_CW32L010F8P6` part, from Wuhan Xinyuan's
CW32L010 datasheet EN V1.0.
