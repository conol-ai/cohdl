# Release status: `connectors` 0.5.19

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

96 lands with the following outcomes — 91 modelled, 4 with a no-body record, 1 pending.

Pending (unfinished: no body, and no established reason): `FP_LAILAN_PHC125_2P_RIGHT_ANGLE`.

Each no-body reason is in `models/<LAND>.no-body.md`: `FP_DEBUG_4P_1P27`, `FP_MIC_2P`, `FP_Pico_Castellated_3`, `FP_SPK_2P`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Panel assembly in 0.5.19

[LEMO ECP.2S.306.CLV H15](lemo-ecp-2s-306.evidence.md) is a panel-set
installation with its centreline at 15 mm. Its P24 terminals and P1
cutout are separate patterns. The 20 mm minimum on the part drawing
defines terminal reach. Confirm the panel stack, spacer and termination
before use. The assembly does not establish an individual height rating.
Review board `connector-63`.

## Stencil registration in 0.5.18

This package also requires a compiler supporting `paste: inset(left, top,
right, bottom)`. Wait for that compiler before publishing this version.
Rebuild the stencil layers and review the foil thickness with the assembler.

- [FH29DJ](hirose-fh29dj-80.evidence.md) has 42 shifted openings.
- [FH34SRJ and FH43B](hirose-fh-land-patterns.evidence.md) have 40 and
  73 shifted openings. FH58M still needs a separate overprint decision.
- [AXE560127, AXE660124 and AYF534035](panasonic-a4s-and-flex.evidence.md)
  have 4, 60 and 40 adjusted openings. Confirm the A4S guidance with
  Panasonic for the production variant.

These changes affect 259 of the six parts' 367 openings. The copper,
mask, drills, reference origins, pin assignments and models are unchanged.
No assembly process or supplier orientation is qualified here.

## Additions in 0.5.17

The [Molex 47309-2651 socket](molex-47309-2651.evidence.md)
reserves an inserted card in the courtyard. The two detect contacts
are distinct from the shell and contact 2. Batch `connector-56`
awaits review. No supplier binding is inferred.

## Additions in 0.5.15

The two [Molex FD4P parts](molex-220363.evidence.md) add 80- and
120-circuit lands with independent nails. The bodies await visual
review in `connector-54`. The stencil uses a documented interpretation
of the reference opening ratio. No supplier bindings were added.

## Additions in 0.5.14

The [order-code table](README.md#the-connector-drawings-checked-on-2026-12-17)
lists 51 new parts on 51 new lands. Each has a generated body. These
bodies await visual review. This change does not add supplier bindings.
Read the land-specific assembly notes before applying any clearance rules.

## Additions in 0.5.13

The [part selection table](README.md#ph-headers-ssw-sockets-and-df40-pairs)
adds one Samtec SSW socket and one JST PH header in `connector-18`
and ten unshielded Hirose DF40 parts in `connector-19` through
`connector-21`. Existing parts and lands retain their geometry.
The STEP files show individual unmated parts. Review and supplier
placement remain open.

The three DP plugs require 0.17 mm between neighbouring signal pads.
Review the [DF40 layout and stencil conditions](hirose-df40.evidence.md)
before use. Keep all four plug fittings floating. The DS protected
areas and the mated orientation need board-level review.

## Additions in 0.5.12

The [ATTEND microSD socket and four Samtec flex sockets](README.md#memory-and-flex-sockets)
add five order codes in review batches `connector-14` through `connector-16`.
Their closed outlines exclude ejection, plug and cam travel.
The two [Samtec SEI spring interfaces](README.md#spring-interfaces) in
`connector-17` differ in both contact count and alignment-post side.
The upper post height of the 20-way part uses a reference dimension.
The model excludes the 25-way part's posts below the board.
No supplier placement is claimed. Existing lands are unchanged.

## Scope of the three new no-body records

The [contact-only interfaces](README.md#contact-only-interfaces) are
proposed for owner review. A physical jack, housing, transducer or header
requires its own part, land and clearance assessment.

## Earlier models

The CX01 flex connector and SF72 card socket now show their openings.
The CX01 model extends 0.20 mm beyond its original rear wall. The
[mechanical notes](README.md#card-and-flex-entry-in-0510) cover the
nominal 0.04 mm tip overhang and the SF72 ejector clearance.

Three FH12 sockets now have closed models. Allow separate clearance
for the open lever and flex. See the [placement calculation](README.md#hirose-fh12-in-059).

Five other connector models show the mating face. Allow 9.779 mm above
the board for the nominal Samtec socket height. The three Micro-Fit
models include their end steps and latch projection. See the
[drawing notes](README.md#mating-faces-in-the-058-models) for limits.
These changes still need human review.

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
