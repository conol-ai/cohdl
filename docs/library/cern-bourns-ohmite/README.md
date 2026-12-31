# Bourns and Ohmite orders in the CERN comparison

The [register](parts.tsv) pairs thirteen CERN IDs with thirteen public parts.
Each order preserves the complete manufacturer part number, including
packing and tolerance suffixes. The candidates are **fuse 0.2.4** (four
orders) and **passive 2.6.0** (nine orders). All thirteen have a single
primary entry, no alternate and no supplier binding. Availability is unknown.
The library uses its existing manufacturer key `Bourns` for all nine
Bourns orders. The evidence records identify the publisher as Bourns, Inc.

| Evidence | Orders | Selection and layout notes |
|---|---:|---|
| [Bourns SF-0603F](../../../lib/fuse/docs/bourns_sf0603f.evidence.md) | 4 | Rev. L pp. 1–3. The 0.5 A fuse is rated 50 VDC. The 1, 2.5 and 3 A fuses are rated 32 VDC. The 50 A interrupting rating applies at the corresponding DC voltage. |
| [Bourns SRR1260](../../../lib/passive/docs/bourns_srr1260.evidence.md) | 3 | Rev. 03/26 pp. 1–2. 1.5 and 2.2 µH ±30% at 100 kHz, 220 µH ±10% at 1 kHz. For 221K the typical saturation point precedes the thermal current rating. |
| [Bourns SDR0302](../../../lib/passive/docs/bourns_sdr0302.evidence.md) | 2 | Rev. 11/25 pp. 1–2. 270 µH ±10% and 4.7 µH ±20% at 100 kHz. The rectangular lands fill the four undimensioned outer corners. Check the extra copper, mask and stencil before fabrication. |
| [Ohmite LVK25](../../../lib/passive/docs/ohmite_lvk25.evidence.md) | 4 | Rev. 7/20-1 pp. 12–14. 3, 5 and 10 mΩ ±1% and a separate 5 mΩ ±0.5% order, rated 2 W at 70 °C. Derate linearly to zero at 125 °C. |

Both inductor series specify L at 0.1 V. Only nominal L enters
`ChipInductor`. The part intent records tolerance and test conditions.
A/1 on the left and B/2 on the right are local labels. Neither series
specifies a winding start.

## Kelvin connections

View the board from above with +y down. Current runs along the short
axis. The end numbers follow CERN. The dot locates I1 on the board.

| End | Sense pad at x = −2.15 mm | Current pad at x = +2.15 mm |
|---|---|---|
| Upper, y = −1.80 mm | V1 (+) | I1 (in) |
| Lower, y = +1.80 mm | V2 (−) | I2 (out) |

For current from I1 to I2, measure V1 minus V2. Route four independent
traces to four required pins. Keep V2 separate even when I2 returns to
ground. No end is inherently grounded. Reversing the sense leads reverses
the reading and can still pass connectivity checks.

The nominal voltage screens are 77, 100 and 141 mV respectively, from
√(2 W × R) rounded down to whole millivolts. D001 compares individual
net potentials. Check differential drop, tolerance, heat and routing
separately, especially with a common-mode offset.

### Two 5 mΩ orders

[R10859, LVK25R005DER](https://www.ohmite.com/catalog/lvk-series/LVK25R005DER/)
is the ±0.5% (D) order. The product page and the p. 14 ordering table
agree. The p. 12 summary lists only 1% and 0.25%. R10860 is the
separate ±1% (F) order. Both use a 100 mV nominal screen. Keep the
orders distinct in the BOM.

## Held for reconciliation

* **R06952** (`SDR0302-102KL`). CERN row 74 gives 8.6 Ω. Bourns
  p. 1 lists 26.00 Ω maximum RDC for this 1 mH order. Resolve the
  discrepancy before adding it.
## Checks and outstanding review

The [library walk](../../../tests/library/cern_793.rs) checks the register,
inductor values and intents, and the LVK25 pad positions. The consumer
tests check each voltage screen and 1 mV above it, the rated specs, the
four separate nets and a missing sense lead.

```sh
cargo test --offline --locked --test library every_shipped_component_library_has_consistent_part_footprints
cargo test --offline --locked --test library library::cern_793::
cargo test --offline --locked --test cern_bourns_ratings
```

All four new lands have generated STEP bodies. The [review board](../../design/rfc-035-review/connector-70.json)
covers the nominal plans at the maximum heights. The SRR1260 box and
SDR0302 faceted drum approximate the exterior and omit winding detail.
The fuse and shunt show the terminal regions. Seated review is open.

Before release, resolve the SF-0603F PDF retention decision and verify the provenance of
the Ohmite sheet obtained through a mirror. Mirror authorization and
redistribution rights remain unverified.

## Source and modification notice

CERN KiCad Libraries. Copyright 2024-2025 CERN.
SPDX-License-Identifier: CERN-OHL-P-2.0

[Upstream snapshot a5db9ca5](https://gitlab.com/ohwr/cern-kicad-libs/-/tree/a5db9ca5d4c47f97d90415f69ac7a7ce4801d027) · [Licence](../cern-793/CERN-OHL-P-2.0.txt) · Contact kicad-dev@cern.ch

Modified 2026-12-28. Selected identifiers and order fields are matched
to CoHDL declarations. The lands were drawn locally from the published
dimensions. This register includes no upstream CAD, PDFs or import tools.
