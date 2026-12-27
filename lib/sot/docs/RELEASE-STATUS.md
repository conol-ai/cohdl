# sot 0.3.4

## This package's lands

15 lands. Twelve have generated or vendored bodies and three carry no-body records.
All new bodies await human review. The DDC six-lead land is independent of the two DBV variants.

- For the TPS3808 family, reserve 1.45 mm above the board. The corrected DBV model is 1.175 mm high.
- Reserve 1.45 mm for the DBV5 and for TPS73001DBVT on the REF110 variant.
- Review the DRL five-lead package and the formed-foot SOT26 against their own drawings.

## Historical notes for sot 0.3.3

Published 2026-12-05, alongside compiler 0.11.0 (RFC-035: 3D models for footprints).

### This package's lands

4 lands: 1 with a 3D body, 3 with a written reason they cannot have one, 0 pending.

None of this package's lands is pending.

Each no-body reason is in `models/<LAND>.no-body.md`: `SOT3P130X200X125N`, `SOT3P150X450X250N`, `SOT4P230X651X351N`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

### This release as a whole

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

### Pending lands outside this release

The library has 9 more pending lands. They are not this release's business
and not this package's: they sit in packages that were published earlier and
are unchanged by this release.

- `@contrib/ir-emitter` 0.1.0: `FP_VSMY14940_3P0X2P51mm`
- `@contrib/mic` 0.1.0: `FP_TDK_T3902`
- `@contrib/sd-card` 0.1.0: `FP_MicroSD_Wurth_693070010811`
- `cellular` 0.2.0: `FP_Luat_AIR780E_LGA109_177x158mm`, `FP_T520_D`
- `esim` 0.2.0: `FP_ESIM_MFF2_5x6mm`
- `switches` 0.1.3: `FP_CK_PTS636SM25`, `FP_MAX16054_THIN_SOT23_6`, `FP_XUNPU_TS_1088R`
