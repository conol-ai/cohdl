# Release status: `usb` 0.2.9

This version uses RFC-035 footprint models. The historical notes below describe the 2026-12-05 release.

## This package's lands

18 lands: 17 with a 3D body, 0 with a written reason they cannot have one, 1 pending.

Pending (unfinished: no body, and no established reason): `FP_USB_Micro_B_SMD`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Additions in 0.2.9

The [order-code table](README.md#the-connector-drawings-checked-on-2026-12-17)
lists 7 new parts on 6 new lands. Each has a generated body. These
bodies await visual review. This change does not add supplier bindings.
Read the land-specific assembly notes before applying any clearance rules.

## New receptacles in 0.2.8

Three [Type-C receptacles](README.md#additional-type-c-receptacles) add a
vertical USB 2.0 option and two different power-only land patterns.
See RFC-035 batch `connector-14` for visual review. None of the three has
a supplier rotation or ordering binding. Existing parts retain their
devices, footprints and models.

## Earlier changes

Version 0.2.7 corrects the [Micro-B drawing revision](README.md) in the
source ledger. Both sheets show F, EC SH2013-0168. The PDF, copper, STEP
files and supplier bindings are byte-identical to 0.2.6. Sheet 1 locates
the front interface relative to the board. The 2.90 reference height
does not locate each lip relative to the seating plane.

The two [Type-C bodies](README.md#type-c-model-dimensions) now show the
open shell and contact tongue. Their land patterns, orientation, external
dimensions and supplier placements are unchanged from 0.2.5. Review the
new renders of both bodies in batch `connector-2` before release.

## Historical release of 2026-12-05

58 packages are published together on 2026-12-05, alongside compiler 0.11.0.

- `passive` 1.3.4 carries 4,003 LCSC bindings. 4,001 of them were carried by
  rule (a) from `passive` 1.0.0 through proved geometric hops.
- Across the 58 packages there are 327 lands: 243 carry a 3D body and 33
  carry a written reason they cannot have one. The other 51 are pending: the
  reason is not established, so those 51 lands are unfinished rather than
  justified.
- No body has been third-party reviewed, and no review entry is signed.

The bodies were produced by the CoHDL repository's tools from datasheets,
vendor models and measured drawings, and each is checked against its land by
`tools/check_models.py`. That tool's own pre-publish gate
(`tools/check_models.py --release`) does not pass for this release, for the two
reasons above: pending lands and unsigned review entries. The packages were
published with this statement instead.

## Pending lands outside the 2026-12-05 release

The library has 9 more pending lands. They are not this release's business
and not this package's: they sit in packages that were published earlier and
are unchanged by this release.

- `@contrib/ir-emitter` 0.1.0: `FP_VSMY14940_3P0X2P51mm`
- `@contrib/mic` 0.1.0: `FP_TDK_T3902`
- `@contrib/sd-card` 0.1.0: `FP_MicroSD_Wurth_693070010811`
- `cellular` 0.2.0: `FP_Luat_AIR780E_LGA109_177x158mm`, `FP_T520_D`
- `esim` 0.2.0: `FP_ESIM_MFF2_5x6mm`
- `switches` 0.1.3: `FP_CK_PTS636SM25`, `FP_MAX16054_THIN_SOT23_6`, `FP_XUNPU_TS_1088R`
