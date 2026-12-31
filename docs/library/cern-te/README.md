# TE Connectivity resistors from the CERN comparison

Of 97 source records, **93** have matching order codes and TE item numbers.
The [register](parts.tsv) retains the complete original field alongside the
selected order, public CoHDL name, device, land and pin digest. This is the
follow-up to the [62 orders](../cern-62/) in passive 2.3.0 and related
packages. The TE batch was tested locally at passive 2.4.0. The combined
candidate ships these orders in passive 2.6.0. The frame checks compare
2.3.0 with 2.6.0 directly. Existing placements and supplier choices are
unchanged.

| Family | Complete orders | Land | Review |
|---|---:|---|---|
| [YR1B](../../../lib/passive/docs/te_yr1b.evidence.md) | 85 | `FP_TE_YR1B_H1524` | Gauge the local 15.24 mm form and finished bores. Hold the installed model pending a qualified assembly drawing. |
| [3522](../../../lib/passive/docs/te_3522.evidence.md) | 8 | `FP_TE_3522_REFLOW` | Review cooling, stencil and [connector-67](../../design/rfc-035-review/connector-67.json). The chip envelope reaches 1.20 mm above the board. |

The YR1B records put the letter code first. Five have extra spaces inside
the number field (R11144, R11145, R11166, R11180 and R11198). Comparisons
trim only those spaces. The 3522 records put the number first. The original
forms remain verbatim. No alternate or supplier mapping has been added.

## Four unresolved source rows

- R11200 has YR1B4K02. [TE 1622795-5](https://www.te.com/en/product-1622795-5.html)
  gives YR1B4K02CC. The two codes remain separate.
- R11069 ([20 Ω](https://www.te.com/en/product-2176231-8.html)), R11065
  ([68 Ω](https://www.te.com/en/product-2-2176231-1.html)) and R11066
  ([100 Ω](https://www.te.com/en/product-2-2176231-5.html)) give a
  TCR magnitude of 200 ppm/°C in the source and in
  [TE H1 p. 3](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=9-1773463-7&DocType=Data+Sheet&PartCntxt=1-2176230-0#page=3). Their TE product pages show 100 ppm/°C.
  R11065 also lacks the trailing T. Obtain a reconciled specification
  and packing confirmation before reconsidering these rows.

## Recheck before release

The [package record](../../../lib/passive/docs/README.md) distinguishes
locally hashed drawing copies from the online primary sources. Obtain
controlled copies for release and confirm assembly conditions. The 3522
drawing schedules in [2176230 BA3](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=2176230&DocType=Customer+Drawing&PartCntxt=1-2176230-0) pp. 2–3 and
[2176232 BA2](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=2176232&DocType=Customer+Drawing&PartCntxt=1-2176232-2) p. 2 list six selected orders. The other two
are listed on TE's product pages for [110 kΩ](https://www.te.com/en/product-9-2176231-8.html)
and [120 kΩ](https://www.te.com/en/product-9-2176231-9.html).
[2176231 BA1](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=2176231&DocType=Customer+Drawing&PartCntxt=9-2176231-8) is a single sheet with dimensions only.
All three drawings give the pad dimensions on sheet 1. Check the exact
drawing revision when pairing these records with procurement data.

Run both regression tests in the repository root.

```sh
cargo test --test library every_shipped_component_library_has_consistent_part_footprints
cargo test --test library te_resistors_check_every_grounded_voltage_and_rating
```

The library walk verifies the primary identities, device types, pad maps
and absence of alternates or supplier bindings. The voltage test decodes
each order and exercises the exact nominal rating and 1 mV above it
against ground. Neither test measures actual assembly or temperature.

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence text](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified on 2026-12-28. Selected catalogue fields are paired with CoHDL
orders and pin maps. The two lands are drawn locally. Upstream CAD,
reading copies and import tools are excluded. No endorsement by CERN
or the manufacturers is implied.
