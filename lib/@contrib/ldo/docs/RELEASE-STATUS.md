# Release status: `@contrib/ldo` 0.3.0

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

5 lands with the following outcomes — 5 modelled, 0 with a no-body record, 0 pending.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Breaking correction to `FP_ETA_SOT89_5` from 0.2.x

Existing ETA5060 boards need a pin-by-pin layout review before use.
In the top view with the wide tab up, the upper pair changes from 1/5
to 5/4 and the lower pair from 3/4 to 1/3. Check VIN at 4, VOUT at 5,
EN at 3 and NC at 1 against the schematic. An existing placement cannot
be fixed with a rigid translation or rotation. Replace the footprint and
re-route. The GND pad 2 becomes a single T-shaped polygon and the
courtyard grows to 5.10 × 5.40 mm. Rebuild the stencil and qualify
ground coverage, voiding and thermal paths before assembly.

The XC6206 model is carried forward with no pad changes.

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
