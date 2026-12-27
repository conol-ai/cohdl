# Local candidate ldo 0.2.7

The LP5912 3.3 V small reel joins the existing large reel as an independent
order on the unchanged DRV land in son 0.2.3. Plan thermal vias on the board.

Twelve additional exact orders use a dedicated 1.8 V SOT25, the rounded
DBV5 and DBV6 in sot 0.3.4 and NGD in son 0.2.3. No supplier mappings.
Reserve 1.45 mm for both DBV options. See docs/README.md for die,
capacitor and thermal constraints. All seating reviews remain open.
Reserve 1.40 mm for SOT25 including the existing 3.3 V order. Its
legacy 1.30 mm model needs separate height review (see README.md).
The 1.8 V model awaits review in odldo-k09754-jk. NGD requires a
plated via array on the board under the exposed pad.

LD3985M33R adds a dedicated ST pattern without a supplier mapping.
MIC5219-3.3YM5 moves from the logic DBV to MICREL_M5_5219 with
identical board geometry. Reserve 1.45 mm plus assembly allowance.
Refresh footprint and STEP references together. The new body awaits
review in mouldfix-s5-m5. Prior supplier bindings are unchanged.

## Previous release 0.2.6

This version adds the ADP150 fixed 3.3 V regulator and a UJ-5 thin
outline. Existing SOT-23 and SON parts retain their lands.
The new model awaits review. There is no supplier placement for this part.
The historical notes below describe the 2026-12-05 release.

## This package's lands

Six lands, five with a 3D body.

Pending (1) `ST_SOT23_5L_7049676K` awaits corrected lead thickness data. Reserve 1.45 mm.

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
