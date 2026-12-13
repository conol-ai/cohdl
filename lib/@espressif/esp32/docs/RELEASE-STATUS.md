# Release status: `@espressif/esp32` 0.8.0

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

41 lands: 35 with a 3D body, 6 with a written reason they cannot have one, 0 pending.

Each no-body reason is in `models/<LAND>.no-body.md`: `FP_ESP32_PICO_D4`, `FP_ESP32_PICO_V3_02`, `FP_ESP32_S3_PICO_1`, `FP_ESP32_S3_WROOM_2`, `FP_ESP32_WROOM_DA`, `FP_ESP8685_WROOM_05`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

The C5-MINI-1 and S3-WROOM-1 bodies use manufacturer contact registration.
See the source records beside the two STEP files. PICO-V3 uses
[Fig. 14 of the PICO Series sheet](pico-v3-outline.evidence.md).
It has a single exposed paddle above the nine PCB islands. These three models
use maximum part heights and do not change any land geometry.

Since 0.8.0, the WROOM-32E and ESP8685-WROOM-06 keepouts follow the dimensioned
land drawings. Review [the changes](generated-footprints.md#drawing-corrections-after-import)
before upgrading. The WROOM-32E body is generated from drawings. Its raw supplier
STEP still floats above the board. It was only checked in plan.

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
