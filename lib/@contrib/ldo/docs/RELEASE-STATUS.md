# Release status: `@contrib/ldo` 0.3.1

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

5 lands with the following outcomes — 5 modelled, 0 with a no-body record, 0 pending.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## ETA5060 layout review for 0.1.1, 0.2.4 and 0.2.5

**Check every PCB using `FP_ETA_SOT89_5` from these three releases, even
if the project is still pinned to its original version.** Version 0.1.0
did not include ETA5060. Version 0.3.0 corrected the footprint in
[#177](https://github.com/conol-ai/cohdl/pull/177). Version 0.3.1 only
clarifies this notice and the datasheet references.

View the component from the top with the wide ground tab up. For
`LDO_ETA5060V330S8F` the four corner pads changed as follows.

| Position | Earlier assignment | Since 0.3.0 |
| --- | --- | --- |
| Upper left | 1 NC | 5 OUT |
| Upper right | 5 OUT | 4 IN |
| Lower left | 3 EN | 1 NC |
| Lower right | 4 IN | 3 EN |

The logical netlist can stay identical. An old output trace can reach the
physical input while the output sits on the old NC pad. Inspect the
footprint and traces in the actual board, including local footprint copies.

1. Compare the routed copper with the schematic and the [manufacturer
   drawings](eta5060.evidence.md) on pages 2 and 10. Check all five pins.
2. Replace affected footprints and reroute. A rotation or translation alone
   cannot reproduce the single T-shaped GND pad 2 and 5.10 × 5.40 mm
   courtyard. Recheck clearance, solder mask and paste.
3. Run DRC and inspect regenerated manufacturing layers. Rebuild the
   stencil and qualify ground coverage, voiding and thermal paths before
   assembly. Have existing boards reviewed before use.

See [the migration notice](https://github.com/conol-ai/cohdl/issues/185)
for the release checks. The XC6206 pads are unchanged.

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
