# Local candidate logic 0.2.6

Three TI LVC orders use the rounded DBV5 and DRL5 lands in sot.
Allow 1.45 mm above the DBV seat, 0.25 mm above its reference model.
The new DRL model awaits review in odgate-k12366-drl.

Four NC7SZ orders use the new 318BQ and 419A-02 lands in sot.
The DBV inventory has 10 entries including TPS3828-50DBVR and
two LM3724 orders. Two historical LTC1728 orders, MIC5219-3.3YM5
and 74V1G66STR now have separate lands for their height constraints.
The generator records unknown individual heights for the remaining rows.
See each consumer record for its outline limits.
Existing copper and bodies are unchanged.

## Previous release 0.2.5

This version adds the KS-6 translator. The existing DBV land and
solid are unchanged. The DBV consumer count includes the AD7415-0
reel choices in `temperature-sensor` and the existing OPA333 codes
in `op-amp`. The package evidence is in each consumer's docs.
The new model awaits review. There is no supplier placement for this part.
The historical notes below describe the 2026-12-05 release.

## This package's lands

2 lands: 2 with a 3D body, 0 with a written reason they cannot have one, 0 pending.

None of this package's lands is pending.

A `model` clause needs cohdl 0.11.0 or later to check or build.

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
