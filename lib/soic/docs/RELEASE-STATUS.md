# Local candidate soic 0.4.7

The narrow SOIC-8 straight leads now use the drawing’s 0.23 mm maximum
thickness. The 0.165 mm midpoint left a 0.010 mm air gap to the body.
The board land, pin positions, lead span and 1.75 mm overall height are
unchanged. The five new REF19x entries use ADI's 1.75 mm maximum
for R-8. The other 18 height entries on this land remain unknown.
Review the updated STEP on the existing batch board before release.

## 0.4.6

Twelve lands with bodies, including DGS10 (review batch `odsense-k01568-k09178`), DW24, PW16 and the two 1.10 mm ADI RU envelopes. The D0008A inventory
now includes INA240A1D, SN65LVDS1D and SN65LVDS2D. No existing land or body moved. Review remains open.

# Release status: `soic` 0.4.5

Published 2026-12-05, alongside compiler 0.11.0 (RFC-035: 3D models for footprints).

## This package's lands

7 lands: 7 with a 3D body, 0 with a written reason they cannot have one, 0 pending.

None of this package's lands is pending.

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
