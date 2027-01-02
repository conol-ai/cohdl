# Release status for `fuse` 0.2.5 candidate

The [ten Littelfuse additions](README.md#littelfuse-1206-chip-protection)
comprise four fast-acting 466 orders, three time-delay 468 orders and
three resettable 1206L PPTCs. Select each complete order explicitly.
The candidate has 33 parts. No existing part, pin or land has changed.

Before release, confirm the full ordering suffixes, the 468 comparison
against the current drawing and the 0.01 mm reflow span discrepancy
on both fuse drawings. Check application-specific fault energy, time,
temperature and soldering limits separately.

## This package's lands

Six lands, two with models, none with a no-body record and four pending.
No body has received third-party review.

- `FP_LITTELFUSE_NANO2` retains its 451 model.
- `FP_BOURNS_SF0603F` awaits seated review in `connector-70`. The new
  model uses the nominal 1.60 × 0.80 mm plan at the 0.55 mm upper height
  limit. Allow 1.70 × 0.90 mm in plan for the tolerance extremes on p. 2.

Pending (controlled holder envelope) `FP_LITTELFUSE_154`
requires an installed height limit including the fuse.

Pending (chip fuse profiles) `FP_LITTELFUSE_466_REFLOW` and
`FP_LITTELFUSE_468_REFLOW` need confirmed seated outlines,
including coating and terminal profiles.

Pending (PPTC expansion) `FP_LITTELFUSE_1206L_REFLOW` needs the
terminal and expansion envelope. Keep space for the PPTC to expand.

## 0.2.4 candidate

The four [Bourns SF-0603F orders](bourns_sf0603f.evidence.md) share one
new footprint and have no supplier bindings. The 0.50 A fuse has a
50 VDC rating. The 1 A, 2.5 A and 3 A fuses have a 32 VDC rating.
Each has a 50 A interrupting rating at its stated DC voltage. Check
fault current and derating separately. The [document review](README.md#bourns-document-review)
remains open.

The five Littelfuse 451 parts and fourteen 154 assemblies are unchanged
from the 0.2.3 candidate. The package now contains 23 parts.

## 0.2.3 candidate

The fourteen [154 assemblies](littelfuse-154.evidence.md) use a new
land. Verify voltage, service clearance, current interruption,
mechanical limits and document provenance before publication.

## 0.2.2

Published 2026-12-05, alongside compiler 0.11.0 (RFC-035: 3D models for footprints).

### Lands in 0.2.2

1 land: 1 with a 3D body, 0 with a written reason they cannot have one, 0 pending.

None of this package's lands is pending.

A `model` clause needs cohdl 0.11.0 or later to check or build.

### The 0.2.2 release as a whole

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

### Pending lands outside the 0.2.2 release

The library has 9 more pending lands. They are not this release's business
and not this package's: they sit in packages that were published earlier and
are unchanged by this release.

- `@contrib/ir-emitter` 0.1.0: `FP_VSMY14940_3P0X2P51mm`
- `@contrib/mic` 0.1.0: `FP_TDK_T3902`
- `@contrib/sd-card` 0.1.0: `FP_MicroSD_Wurth_693070010811`
- `cellular` 0.2.0: `FP_Luat_AIR780E_LGA109_177x158mm`, `FP_T520_D`
- `esim` 0.2.0: `FP_ESIM_MFF2_5x6mm`
- `switches` 0.1.3: `FP_CK_PTS636SM25`, `FP_MAX16054_THIN_SOT23_6`, `FP_XUNPU_TS_1088R`
