# Release status: `qfn` 0.5.8

Published 2026-12-05, alongside compiler 0.11.0 (RFC-035: 3D models for footprints).

## This package's lands

26 lands: 13 with a 3D body, 13 with a written reason they cannot have one, 0 pending.

None of this package's lands is pending.

Each no-body reason is in `models/<LAND>.no-body.md`: `ESPRESSIF_QFN36_0P35_4_E2P8`, `ESPRESSIF_QFN48EB_0P35_5`, `ESPRESSIF_QFN56_0P35_6_E4P7`, `ESPRESSIF_QFN80_0P35_8_E6P5_A`, `QFN14N50P350X350_1EP20X20`, `QFN16N50P300X300_1EP170X170`, `QFN20N40P300X300_1EP170X170`, `QFN24N50P400X400_1EP245X245`, `QFN24N50P400X400_1EP27X27`, `QFN32N50P500X500_1EP34X34`, `QFN40N40P600X600_1EP44X44`, `QFN68N35P700X700_1EP549X549`, `QFN8N50P200X300_1EP61X220`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## This release as a whole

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
