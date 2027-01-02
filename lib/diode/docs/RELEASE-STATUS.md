# Release status: `diode` 0.3.2 candidate

Four [bidirectional SMF orders](littelfuse-smf.evidence.md) share one
[new SOD-123FL land](littelfuse-smf-land.evidence.md) on 2.90 mm pitch.
Recheck existing placement and routing. The CERN drawing uses 3.12 mm.
The library treats both pins as interchangeable. No supplier binding
or signed model is included.

## 0.3.1 candidate

The [13 BZX55C](vishay-bzx55.evidence.md) and [seven BZT03C](vishay-bzt03.evidence.md)
reel orders add eight device definitions for positive-rail shunts.
They require the same `ReverseBiased` compiler support described below.
Before assembly, verify the [10.16 mm lead forms](vishay-axial.evidence.md),
finished holes and component markings. Recheck the layout for a change
from 7.62 mm to 10.16 mm. There is no supplier binding for these parts.

## 0.3.0 candidate

Three [Littelfuse 1.5SMC orders](littelfuse-1_5smc.evidence.md) use the
existing banded SMC land. Review the shared body with the SMCJ entries
in `connector-68` and confirm the controlled drawing before release.

All 39 unidirectional TVS devices opt into the provisional
`ReverseBiased` rule for positive-rail shunts. This changes which
grounded pin produces D002 on 36 existing devices. Review existing
connections before upgrading. Use a compiler that supports the marker
before releasing this package. Older compilers can report the correct
grounded anode and miss a grounded cathode. Bidirectional TVS parts,
other diode families and supplier bindings are unchanged.

## 0.2.12 candidate

Twenty-six Littelfuse orders use four new lands. The [two SMCJ
bodies](littelfuse-smcj.evidence.md) await human review in
`connector-68`. Two [1.5KE axial lands](littelfuse-1_5ke.evidence.md)
await a controlled horizontal assembly drawing. Verify source
provenance and mounting conditions before publication.

## 0.2.11 candidate

The 32 BZV55 ordering options share a reflow land. Review the
[package and mounting limits](nexperia-bzv55.evidence.md) before use.

## 0.2.10

The Bourns and ST additions comprise four manufacturer-specific TVS lands with generated bodies.
Their review batch is `connector-clamp-smaj-sm6t-16` and remains unsigned.
Two additional Littelfuse SMB lands with generated bodies belong to
`connector-littelfuse-p6smb-23`, also unsigned.
The two Littelfuse SMA lands have generated bodies in the separate
unsigned batch `connector-littelfuse-smaj-23`.
The release history below describes 0.2.9.

## Published baseline

First published 2026-12-05, alongside compiler 0.11.0 (RFC-035: 3D models for footprints).

## This package's lands

13 lands modelled, 0 with a no-body record, 5 pending.
The SOD80C clearance model also requires human board review.

Pending (axial lead forming) `LITTELFUSE_DO201_A`
needs a verified 20.32 mm form, lift and tail length.

Pending (axial lead forming) `LITTELFUSE_DO201_CA`
needs the equivalent drawing without the polarity band.

Pending (axial lead forming) `VISHAY_DO35_H1016` and
`VISHAY_SOD57_H1016` have straight-package drawings and a proposed
forming window. Both need a qualified installed bend, lift and tail
length before a model can be attached.

Pending (SOD-123FL) `LITTELFUSE_SOD123FL_CA` needs a seated body,
terminal and standoff check against the package drawing.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## December 5 release as a whole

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

## Pending lands outside this release

The library has 9 more pending lands. They are not this release's business
and not this package's: they sit in packages that were published earlier and
are unchanged by this release.

- `@contrib/ir-emitter` 0.1.0: `FP_VSMY14940_3P0X2P51mm`
- `@contrib/mic` 0.1.0: `FP_TDK_T3902`
- `@contrib/sd-card` 0.1.0: `FP_MicroSD_Wurth_693070010811`
- `cellular` 0.2.0: `FP_Luat_AIR780E_LGA109_177x158mm`, `FP_T520_D`
- `esim` 0.2.0: `FP_ESIM_MFF2_5x6mm`
- `switches` 0.1.3: `FP_CK_PTS636SM25`, `FP_MAX16054_THIN_SOT23_6`, `FP_XUNPU_TS_1088R`
