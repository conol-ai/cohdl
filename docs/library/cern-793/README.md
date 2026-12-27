# CERN comparison for 793 order codes

This review covers 793 new public parts across 32 packages relative to
[CoHDL 1e5243e6](https://github.com/conol-ai/cohdl/commit/1e5243e6d4d097eaa1e9f054007d95f55f62c186).
It adds 571 device definitions, 321 footprints, 135 pads and seven traits.
All 15,988 previous public items were present in the compiler export at
integration. Six passive inductor entries changed their document references.

## Find an order

- [parts.tsv](parts.tsv) lists the public name, manufacturer, exact order code,
  device variant, footprint and pin map digest for each part.
- [manuals.tsv](manuals.tsv) links the comparison IDs to package documents.
  Resolve paths in `records` relative to `lib/<package>/`.
- [pending.tsv](pending.tsv) groups the 129 orders awaiting a body model by
  their 40 footprints. Match the last column to [the recorded reasons](../../../tools/models_pending.txt).
  The other 664 orders reference 289 distinct STEP files. A shared body still
  requires a fit review against the drawing for the specific part.

The comparison IDs are local to this review. In 747 rows (`R`), the source
manufacturer part number matches the order code. In 46 rows (`K`), the
catalogue's separate Part Number field identifies a complete ordering option.
The shorter source field remains unresolved. No alias maps the short name to
that option. Availability, substitution and supplier bindings remain separate
decisions. None of the 793 additions has a supplier binding.

## Evidence and distribution

The ledger groups 188 package and document pairs by SHA-256. One order may
need several documents. The [library policy](../../../LIBRARY.md) and each
package's documentation govern distribution. No new vendor PDF is included.

| Ledger value | Records | Meaning at integration |
|---|---:|---|
| `present` | 9 | Already in the same package |
| `file-size` | 3 | Above 8 MiB |
| `package-size` | 76 | The package would exceed 27,288,503 bytes |
| `growth` | 34 | The package would grow by a factor greater than 50 |
| `see-terms` | 8 | The record cites a redistribution restriction. Check its scope before release. |
| `needs-decision` | 58 | Redistribution permission remains unconfirmed. The maintainer must decide whether to retain evidence alone. |

The last two groups pass the automated size checks. The counts reflect the
combined package versions below. Earlier per-package estimates may differ.
The [offline URL index](../../../tools/sourcing_data/datasheet_links/2026-12-28/datasheet_links.md)
classified 338 orders by an official URL naming the MPN, 10 by an official
document URL and 445 as unverified. Review the local references and the
document revision before relying on a link.

## Verification

Run from the repository root with the local compiler built.

```sh
cargo test --test library every_shipped_component_library_has_consistent_part_footprints -- --exact
python3 -I tools/bump_packages.py --check
python3 -I tools/check_models.py
python3 -I tools/review_batches.py --check
python3 -I tools/frame_carry.py --check
```

The [library test](../../../tests/library/cern_793.rs) checks every listed
declaration, its exact identity, device, footprint and pin map. For each pin it
sorts the physical numbers as strings and forms
`name=number,number:role:obligation`. It sorts these strings, joins them
with `|` and hashes the UTF-8 bytes with SHA-256. This catches a changed pin
assignment even when the total stays the same.

### Local fixture results

KiCad CLI 10.0.6 replayed 291 placement projects plus 46 correction projects.
The first pass placed every part on both faces at 0° and 37° (3,172
placements). The correction cases cover 163 of those parts again (652
placements). The fixtures and one-off import scripts are external to the
repository. These results describe the integration run and are separate
from the repeatable repository checks above.

All 337 projects retained the reference DRC counts by type. The fixtures
are unrouted, with 16,043 and 2,632 unconnected items respectively. Three
[RP235x cases](../../../lib/@raspberrypi/mcu/docs/rp235x-variants.md) still
need layout and process review under the 0.20 mm clearance rule.

| Part | Minimum gap | Clearance errors | Silk over copper |
|---|---:|---:|---:|
| RP2350B | 0.18 mm | 304 | 0 |
| RP2354A | about 0.1414 mm | 16 | 18 |
| RP2354B | 0.18 mm | 304 | 0 |

Keep the original clearance rule during review. Check electrical limits,
thermal design, mechanical clearances and model sign-off separately before
release. These test layouts are unsuitable for fabrication.

## Proposed versions

The table follows dependency order among the 50 affected packages. It includes
18 new packages. Rows without new orders carry shared definitions, model or
dependency changes. The options column counts the `K` subset. The last two
columns count orders with and without a linked model.

| Package | Base | Candidate | Orders | Options | Pin numbers | With STEP | Pending |
|---|---|---|---:|---:|---:|---:|---:|
| [soic](../../../lib/soic/) | 0.4.5 | 0.4.6 | 0 | 0 | 0 | 0 | 0 |
| [@contrib/comparator](../../../lib/@contrib/comparator/) | 0.2.7 | 0.2.8 | 1 | 0 | 8 | 1 | 0 |
| [@contrib/current-sense](../../../lib/@contrib/current-sense/) | 0.1.3 | 0.1.4 | 0 | 0 | 0 | 0 | 0 |
| [@contrib/level-shifter](../../../lib/@contrib/level-shifter/) | 0.2.10 | 0.2.11 | 0 | 0 | 0 | 0 | 0 |
| [@contrib/rs485](../../../lib/@contrib/rs485/) | 0.1.3 | 0.1.4 | 0 | 0 | 0 | 0 | 0 |
| [qfn](../../../lib/qfn/) | 0.5.8 | 0.5.9 | 0 | 0 | 0 | 0 | 0 |
| [@espressif/esp32](../../../lib/@espressif/esp32/) | 0.8.0 | 0.8.1 | 0 | 0 | 0 | 0 | 0 |
| [qfp](../../../lib/qfp/) | 0.5.2 | 0.5.3 | 0 | 0 | 0 | 0 | 0 |
| [@gigadevice/gd32](../../../lib/@gigadevice/gd32/) | 0.2.10 | 0.2.11 | 0 | 0 | 0 | 0 | 0 |
| [@raspberrypi/mcu](../../../lib/@raspberrypi/mcu/) | 0.1.17 | 0.2.0 | 3 | 0 | 223 | 3 | 0 |
| [@richtek/dcdc](../../../lib/@richtek/dcdc/) | 0.1.15 | 0.1.16 | 0 | 0 | 0 | 0 | 0 |
| [@st/stm32](../../../lib/@st/stm32/) | 0.3.31 | 0.3.32 | 0 | 0 | 0 | 0 | 0 |
| [@ti/logic](../../../lib/@ti/logic/) | 0.2.5 | 0.3.0 | 9 | 0 | 216 | 9 | 0 |
| [@wch/ch32](../../../lib/@wch/ch32/) | 0.2.10 | 0.2.11 | 0 | 0 | 0 | 0 | 0 |
| [@xinyuan/cw32](../../../lib/@xinyuan/cw32/) | 0.1.0 | 0.1.1 | 0 | 0 | 0 | 0 | 0 |
| [adc](../../../lib/adc/) | new | 0.1.0 | 1 | 0 | 24 | 1 | 0 |
| [sot](../../../lib/sot/) | 0.3.3 | 0.3.4 | 0 | 0 | 0 | 0 | 0 |
| [logic](../../../lib/logic/) | 0.2.5 | 0.2.6 | 7 | 3 | 35 | 7 | 0 |
| [analog-switch](../../../lib/analog-switch/) | new | 0.1.0 | 2 | 0 | 10 | 1 | 1 |
| [can](../../../lib/can/) | 0.2.6 | 0.2.7 | 0 | 0 | 0 | 0 | 0 |
| [clock-buffer](../../../lib/clock-buffer/) | new | 0.1.0 | 2 | 0 | 40 | 2 | 0 |
| [common-mode-choke](../../../lib/common-mode-choke/) | new | 0.1.0 | 1 | 0 | 4 | 1 | 0 |
| [connectors](../../../lib/connectors/) | 0.5.19 | 0.5.21 | 173 | 0 | 2704 | 147 | 26 |
| [current-sense](../../../lib/current-sense/) | new | 0.1.0 | 5 | 3 | 34 | 5 | 0 |
| [dac](../../../lib/dac/) | new | 0.1.0 | 2 | 0 | 44 | 2 | 0 |
| [dcdc](../../../lib/dcdc/) | 0.2.7 | 0.3.0 | 27 | 3 | 263 | 27 | 0 |
| [diode](../../../lib/diode/) | 0.2.9 | 0.2.10 | 48 | 0 | 96 | 48 | 0 |
| [eeprom](../../../lib/eeprom/) | new | 0.1.0 | 2 | 0 | 10 | 2 | 0 |
| [electrolytic-capacitor](../../../lib/electrolytic-capacitor/) | new | 0.1.0 | 11 | 0 | 22 | 11 | 0 |
| [esd](../../../lib/esd/) | 0.2.0 | 0.2.1 | 1 | 0 | 6 | 1 | 0 |
| [film-capacitor](../../../lib/film-capacitor/) | new | 0.1.0 | 129 | 0 | 264 | 129 | 0 |
| [flash](../../../lib/flash/) | 0.3.9 | 0.3.10 | 0 | 0 | 0 | 0 | 0 |
| [gate-driver](../../../lib/gate-driver/) | new | 0.1.0 | 7 | 6 | 37 | 7 | 0 |
| [io-expander](../../../lib/io-expander/) | new | 0.1.0 | 3 | 3 | 72 | 3 | 0 |
| [osc](../../../lib/osc/) | 0.3.6 | 0.4.0 | 26 | 0 | 104 | 26 | 0 |
| [passive](../../../lib/passive/) | 2.0.0 | 2.2.0 | 113 | 0 | 226 | 69 | 44 |
| [jtag](../../../lib/jtag/) | new | 0.1.0 | 1 | 0 | 100 | 1 | 0 |
| [son](../../../lib/son/) | 0.2.2 | 0.2.3 | 0 | 0 | 0 | 0 | 0 |
| [ldo](../../../lib/ldo/) | 0.2.6 | 0.2.7 | 15 | 12 | 80 | 14 | 1 |
| [load-switch](../../../lib/load-switch/) | 0.3.5 | 0.3.6 | 1 | 0 | 6 | 1 | 0 |
| [lvds](../../../lib/lvds/) | new | 0.1.0 | 5 | 3 | 31 | 5 | 0 |
| [mosfet](../../../lib/mosfet/) | 0.1.10 | 0.1.11 | 1 | 0 | 6 | 1 | 0 |
| [op-amp](../../../lib/op-amp/) | 0.1.1 | 0.2.0 | 1 | 0 | 24 | 1 | 0 |
| [polymer-capacitor](../../../lib/polymer-capacitor/) | new | 0.1.0 | 18 | 0 | 36 | 18 | 0 |
| [resistor-network](../../../lib/resistor-network/) | new | 0.1.0 | 37 | 0 | 464 | 37 | 0 |
| [supervisor](../../../lib/supervisor/) | new | 0.1.0 | 14 | 11 | 78 | 14 | 0 |
| [temperature-sensor](../../../lib/temperature-sensor/) | 0.1.0 | 0.1.1 | 0 | 0 | 0 | 0 | 0 |
| [timer](../../../lib/timer/) | new | 0.1.0 | 2 | 2 | 12 | 2 | 0 |
| [transistor](../../../lib/transistor/) | 0.3.3 | 0.3.4 | 0 | 0 | 0 | 0 | 0 |
| [trimmer](../../../lib/trimmer/) | new | 0.1.0 | 125 | 0 | 375 | 68 | 57 |
| **Total** | | | **793** | **46** | **5,654** | **664** | **129** |

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.

SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence text](CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified on 2026-12-28 for this comparison. The selected catalogue fields
were matched to CoHDL part names, order codes, pin maps and source records.
The footprint and part implementations use the package-specific references
listed above. Original KiCad libraries, private reading copies and the
one-off conversion tools are excluded. No endorsement by CERN or the
component manufacturers is implied.
