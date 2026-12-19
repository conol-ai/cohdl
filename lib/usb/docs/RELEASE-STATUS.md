# Release status: `usb` 0.4.0

This version uses RFC-035 footprint models. The historical notes below describe the 2026-12-05 release.

## This package's lands

26 lands: 25 with a 3D body, 0 with a written reason they cannot have one, 1 pending.

Pending (unfinished: no body, and no established reason): `FP_USB_Micro_B_SMD`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## TE plated routes in 0.4.0

[TE 2345986-1](te-2345986-1.evidence.md) requires a compiler with
`plated_elbow` and `board_fit`. Publish only after that compiler.
Use `--emit ipc2581` and confirm two continuous plated rear cavities
plus two straight plated front slots per part with the fabricator.
KiCad review output uses split drills for visual registration only.
Keep it out of fabrication exports. Review board `connector-64`.

## Registered dual-row receptacle in 0.3.1

[Amphenol 12402076E512A](amphenol-12402076.evidence.md) uses a
common peg row and an edge at +4.85 mm. The mounting-side reservation
is a library rule. Review the ambiguous leader and the hatch boundaries
before layout sign-off. Requires `board_fit` and `routing_keepout`
support. Use KiCad to retain the exclusion. Review board `connector-62`.

## Board profile support in 0.3.0

**Compiler prerequisite.** Use a compiler supporting `board_fit`,
`board_thickness` and `routing_keepout`. The published 0.11.0
syntax alone is insufficient. Release the compiler first.

- [Amphenol MUSBRM1C1M0](amphenol-musbr-m1c1.evidence.md)
  uses a board edge and face routing restrictions. Use KiCad.
  IPC-2581 export refuses this rule area.
- [Molex 1054550101](molex-1054550101.evidence.md) takes one
  of three nominal stacks. Route both R0.30 reliefs.
- [Same Sky UJ31-CH-3-MSMT-TR-67](samesky-uj31.evidence.md)
  takes 0.60 mm stock. Resolve the undimensioned relief radius
  and verify the case seal separately.

Check the detailed requirements before use. The three single-land
review boards `connector-59` to `connector-61` illustrate nominal
placement. All await independent review. The declarations leave
existing lands, supplier bindings and boards unchanged.

## Additions in 0.2.11

[TE 2479774-1](te-2479774-1.evidence.md) and
[Amphenol FCI 10133476-10001LF](afci-10133476-10001lf.evidence.md)
each add a receptacle with an authored mounting pattern and model.
Review batches `connector-57` and `connector-58` are unsigned.
Board thickness and insertion clearances require application review.
The hybrid needs close hole-to-copper and pad spacing. No supplier
bindings or previous land patterns change.

## Additions in 0.2.10

The [Kycon flag receptacle](kycon-kusbx-sl-cs1n14-b.evidence.md)
adds one land and a generated body awaiting review in `connector-55`.
Check board-edge placement and the two spring anchors before use.
There is no supplier binding. Existing lands and devices are unchanged.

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
