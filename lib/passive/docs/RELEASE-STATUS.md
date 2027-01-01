# Release status: `passive`

## 2.9.0 candidate

Five [independent TT Welwyn order codes](tt_w20.evidence.md#five-w22-kilohm-orders)
bring the W22 family to 23 primary parts and the package to 9,247.
The 8,779 alternates and 4,003 LCSC bindings stay unchanged. The five
lowercase source strings are still unresolved. Use the 36 mm horizontal
form only after checking hole fit, lead forming and heat dissipation.
The body model remains pending.

## 2.8.0 candidate

Five more [Vishay Dale IHLP-2525CZ-01](vishay_ihlp2525cz_01.evidence.md)
ER reel orders bring the primary count to 9,242. All five reuse the
1.0 µH part's land and 3 mm clearance model. The 8,779 alternates and
4,003 LCSC bindings are unchanged. None of the new orders has an alternate
or a supplier assignment.

Select by the actual inductance and DCR limit. Check both heating and
saturation under load. The two typical current figures use different tests.

## 2.7.0 candidate

The three [SRR6038](bourns_srr6038.evidence.md) and thirteen
[Slim-Mox](ohmite_slim_mox.evidence.md) orders bring the primary count
to 9,237. There are still 8,779 alternates and 4,003 LCSC bindings.
All sixteen new orders have one primary and no supplier assignment.

Review the inductor's paste opening and corner clearance. Check the
resistor grade and incoming inspection limits, including lead position,
finished holes, solder fill and installed height. Verify the provenance
and revision of the Ohmite and Allied reference copies. The component
ratings do not qualify the board for high voltage.

## 2.6.0 candidate

Five Bourns power inductors and four Ohmite four-terminal shunts bring
the package to 9,221 primary entries and 8,779 alternates. The nine new
orders have no supplier bindings. The 4,003 existing LCSC bindings and
their lands are unchanged. Confirm current specifications and availability
before ordering.

- Check [SRR1260](bourns_srr1260.evidence.md) saturation separately from
  temperature rise. For the 220 µH part, typical Isat is below rated Irms.
- Review the extra copper, mask and paste at the outer corners of the
  [SDR0302](bourns_sdr0302.evidence.md) pads before fabrication.
- Verify the [LVK25 mirror](ohmite_lvk25.evidence.md) with Ohmite before
  release. Keep I1/V1 at one end and I2/V2 at the other, with four separate
  traces. High common-mode voltage can trigger D001 even at a small
  differential drop. See the [wiring and rating limits](README.md#lvk25-wiring-and-ratings).

SDR0302-102KL remains excluded pending clarification of the DC resistance.
Keep LVK25R005DER (±0.5%) separate from LVK25R005FER (±1%). The D order
is supported by the manufacturer's order page and p. 14 of the sheet.
The p. 12 summary omits this option.

## 2.5.0 candidate

The eight [Coilcraft DO3316P options](coilcraft_do3316p.evidence.md)
share one dedicated power inductor land. Its maximum clearance body
awaits review in batch `connector-69`. A/1 is the winding start in
the marked top view. Verify tape orientation separately where needed.
The 4,003 existing LCSC bindings are unchanged.

## 2.4.0

The 93 unbound TE Connectivity orders have two dedicated lands. The
[85 YR1B axial parts](te_yr1b.evidence.md) require a gauged 15.24 mm
horizontal form, finished-hole control and clearance on both faces.
Their installed 3D profile awaits qualification. Check the
[eight 3522 power resistors](te_3522.evidence.md) against the reflow
drawing and cooling requirements. Their 1.20 mm body awaits seated
review in batch `connector-67`. Confirm the document sources, current
revisions and assembly conditions before release. Existing orders,
alternate selections and supplier mappings are unchanged.

## 2.3.0

The 21 Panasonic ERJP06 and ERJP08 orders have no supplier bindings.
Their two dedicated reflow lands leave existing placements unchanged.
Review the [thermal, voltage and assembly limits](panasonic_erjp.evidence.md)
before layout. Allow 0.70 mm maximum component height for both sizes.

## 2.2.0

This candidate includes five W21 and three W23 unbound commercial orders.
See the [W21 and W23 ratings and forming limits](tt_w21_w23.evidence.md).
The 18 W22 and 10 W24 orders retain their existing geometry.
Use the [controlled horizontal forms](tt_w20.evidence.md) only with
wire and hole gauging, supported forming and thermal qualification.
The mechanical courtyards do not establish a safe operating clearance.

Three unbound inductors join this candidate. Review the
[IHLP thermal and saturation limits](vishay_ihlp2525cz_01.evidence.md)
and [WE-TI hole fit and winding orientation](we_ti_8095.evidence.md)
before use. Both new bodies await seated review in batch
`passive-ihlp2525cz01-we-ti8095`.

This unpublished candidate adds five Panasonic ERJ3EK, five Vishay
D/CRCW e3, two WSL and eight CPF3 resistors without supplier bindings.
Existing lands and models are unchanged. Review the [order register](README.md)
and [bulk lead forming proposal](vishay_cpf3.evidence.md) before layout.
Power limits require board validation.

It also includes 28 Vishay Draloric CRCW-HP e3 resistors
and one 0805 jumper, all unbound and using four dedicated reflow lands.
See the [rating and assembly limits](vishay_crcwhp.evidence.md).

This update also adds four unbound EPCOS SIMID 0805-F inductors
and one new land. See the [archive evidence](epcos_b82498f.evidence.md)
for test conditions and the unresolved reel diameter. All earlier parts,
copper, courtyards, model files and supplier bindings retain their geometry.

The unpublished 2.1.0 candidate includes the two Coilcraft 0805CS parts and
adds 17 Vishay resistors and two inductors (Bourns and Coilcraft).
All 21 additions are unbound. The 4,003 earlier supplier bindings retain
their geometry. See the [inventory](README.md) for order codes and limits.

Only 0402DC-15NXGRW uses `FP_COILCRAFT_0402DC_15NXGRW`. Its courtyard
measures 1.83 × 1.16 mm, with 0.25 mm beyond each copper edge.

**Follow-up for existing layouts.** 0402DC-2N0XJRW and 0402DC-3N0XJRW
retain `FP_COILCRAFT_0402DC`, including its 1.61 × 1.16 mm courtyard,
copper, reference, origin and STEP. The X margin over copper is only
0.14 mm per end, 0.11 mm short of the library target. Correct this in a
separate layout migration. Check neighbours and rerun DRC before migrating.
At 1.72 mm pitch, two such parts along X have 0.11 mm between courtyards.
Widening both in place would cause 0.11 mm overlap.

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

47 lands modelled, 0 with a no-body record, 8 pending.

The 4.00 mm SRR6038 envelope in `connector-71` awaits seated review.

Pending (radial lead seating)
`FP_OHMITE_SM10203_GAUGED` and `FP_OHMITE_SM10403_GAUGED` need
a qualified seated drawing. Incoming inspection limits do not locate
the lead roots or determine the installed shape.

The 2.6.0 lands `FP_BOURNS_SRR1260`, `FP_BOURNS_SDR0302` and
`FP_OHMITE_LVK25` have generated envelopes with heights of 6.5, 2.8
and 0.7 mm respectively. Seated review in `connector-70` is outstanding.

The [3522 body](te_3522.evidence.md) awaits seated review in
`connector-67`.

Pending (axial lead forming) `FP_TE_YR1B_H1524`
needs a verified 15.24 mm form and tail length.

The new ERJP bodies include the full 0.70 mm height. Their board
review is unsigned.

Pending (bulk lead forming): `FP_VISHAY_CPF3_H3048`.
Pending (Welwyn straight leads)
`FP_TT_W21_H2800`, `FP_TT_W22_H3600`, `FP_TT_W23_H5200` and
`FP_TT_W24_H6800` need qualified installed profiles for their
respective 28, 36, 52 and 68 mm forms.

CPF3 needs a
qualified installation drawing. Five reflow bodies await seated review in
batch `passive-erj3ek-dcrcw-wsl`. The four HP lands
await seated review in batch `passive-vishay-crcwhp-20043`. The EPCOS land
awaits seated review in batch `passive-epcos-b82498f`. Five earlier
lands await seated review in batches `passive-2512-cv201210` and
`passive-0402dc-15nxgrw`.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Breaking layout change from 1.3.6 to 2.0.0

On `FP_Murata_BLM15PD_1005Metric` move each centre 0.025 mm outward
and shorten each pad by 0.05 mm. This preserves the outer edge and
widens the inner gap from 0.30 to 0.40 mm. Update traces, planes,
mask and paste and recheck current handling on affected boards.
This ferrite has no supplier binding. All 4,003 existing bindings
use other lands. Their geometry proofs are carried independently.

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
