# Release status: `dcdc` 0.3.1 candidate

The package was first published on 2026-12-05. This candidate is unpublished.

The TPS53126PW controller uses the PW0024A land from `soic` 0.4.7.
See [source and pin assignments](ti-tps53126.evidence.md). The modules
require separate review of the assembly notes in [README.md](README.md).

## This package's lands

14 lands with a 3D body, 0 with a no-body record, 0 pending.

The new `FP_TRACO_TEL8WI` and `FP_TRACO_TVN3` envelopes represent
the above-board space. Review the [source records](README.md#traco-power-tel-8wi-and-tvn-3),
body seating, finished holes and lead protrusion before release.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Historical publication (2026-12-05)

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

## 0.2.6 (unpublished)

0.2.6 adds `DCDC_LMR33640ADDAR` (SNVSB99C) and `DCDC_TPS54560DDA` (SLVSBN0C),
both on the existing `TI_DDA0008B` land, with draft digests of their sheets. It
declares no new land; that land's height record gains two rows. The published
0.2.5 does not carry these parts.

## 0.2.7 (unpublished)

0.2.7 adds `DCDC_LMR51610YFDBVR` (SLUSEY1B) on the new `FP_TI_DBV0006A` land
and `DCDC_TPS563201DDCR` (SLVSD90B) on the new `FP_TI_DDC0006A` land, each with
the 3D body its own package drawing gives. Both courtyards reach the sheets'
3.05 mm maximum body length. This raised the land count from 3 to 5.

## Module and controller additions in 0.3.0

Adds seven TMR 6 and nine TSR 1 order codes on two distinct SIP lands.
Both generated bodies await human review. The revised TMR 6 land uses
the 2023 centre datum and larger plated holes. Regenerate earlier boards.
Confirm the drawings, row fit and finished holes before release.
This revision removes the draft devices and parts for TMR 6-0512, -0513
and -0523. Their rated outputs conflict with the 9 V input limit under
D001. See [limits and fit](traco-tmr6.evidence.md).

This candidate also adds three [MEJ2](murata-mej2.evidence.md) and two
[MEV3](murata-mev3.evidence.md) catalog entries on three new SIP lands.
Review the historical mirror revisions, row fit, isolation and load
conditions before use. The three new models await human review.

The evidence tables retain eight further order codes on hold. D001 checks
each annotated net against the continuous input ceiling, which their rated
secondary magnitudes exceed. Restore the devices and parts only when the
input and output limits can be checked separately. Verify both entry
points with rated outputs (including both rails for dual units) at maximum
continuous input, and confirm excess input voltage still triggers D001.

This same unpublished candidate adds LMZ31704RVQT and LMZ31707RVQT on
one new [RVQ0042A land](rvq0042a.md). The generated body awaits human
review. Qualify the mask, stencil, thermal vias and operating point on
the application board. The library encodes single-module use.

LM2611AMF/NOPB and TLV62565DBVT use the unchanged five-lead DBV
land and body in logic 0.2.6. TPS84620RUQR adds a separate RUQ land
and generated body awaiting human review. **The RUQ footprint needs
board copper under mask at 45.** See [construction limits](ruq0047a.md)
and the individual [source records](README.md) before layout or release.
