# MCU source manifest

Retrieved and audited on 2026-08-04. The PDFs are stored byte-for-byte as
downloaded; none was regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `ds0052-sf32lb52x-cn.pdf` | `SF32LB52X` family/base pin-map evidence and public `SF32LB52EUB6` binding | SiFli DS0052-SF32LB52X V0.1, 2024 | <https://www.sifli.com> | `68ad87f5846c47908614e980eaa56b0eea5e4ae036d0a5cee9357f80db7357c2` |
| `ds5201-sf32lb52x-en.pdf` | `SF32LB52X_LI` pin table (Figure 5-1, Tables 5-2/5-3) and the five `MCU_SF32LB520U36` .. `MCU_SF32LB523LUB6` bindings | SiFli DS5201-SF32LB52x-EN V2.5.5, 2025-12-10 | <https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-Datasheet%20V2p5p5.pdf> | `1dc5c47e7493a24f18b05df42b0f8ad9a2a9df6abe7e82c5c232547988dd3c28` |

SHA-256 checksums:

```text
68ad87f5846c47908614e980eaa56b0eea5e4ae036d0a5cee9357f80db7357c2  ds0052-sf32lb52x-cn.pdf
1dc5c47e7493a24f18b05df42b0f8ad9a2a9df6abe7e82c5c232547988dd3c28  ds5201-sf32lb52x-en.pdf
```

## SF32LB52x lithium-battery sub-series (`SF32LB52X_LI`, 0.2.5)

DS5201-SF32LB52x-EN V2.5.5 covers the lithium-battery version of the
SF32LB52 series. Its pin table (Figure 5-1 p39, Table 5-2 pp41-47,
Table 5-3 pp48-49) differs from the `SF32LB52X` device above: pins
14-24 are a charger and PMU block (`VDD33_VOUT2`, `VDD_VOUT2`,
`VDD_VOUT1`, `BUCK_FB`, `BUCK_LX`, `VSYS`, `VBAT`, `VBUS`, `VDD33_VOUT1`,
`VDD18_VOUT`, `VCC`) and PA21 is not bonded, leaving 44 GPIOs. That is a
different pin table, so it is its own device, `SF32LB52X_LI`, on the same
`FP_SiFli_SF32LB52X_QFN68L_7X7` land: Figure 5-2 (p49) reads A
0.8/0.85/0.9, D/E 7 BSC, e 0.35 BSC, b 0.10/0.15/0.20, L
0.35/0.40/0.45, D2/E2 5.39/5.49/5.59, the same envelope the existing
land was drawn from. No new land is introduced.

Five orderable codes (Table 5-7 p51), one part each:

| Part | MPN | SiP (Table 5-7) |
|---|---|---|
| `MCU_SF32LB520U36` | `SF32LB520U36` | 8Mb NOR flash |
| `MCU_SF32LB523UB6` | `SF32LB523UB6` | 32Mb OPI-pSRAM |
| `MCU_SF32LB525UC6` | `SF32LB525UC6` | 64Mb OPI-pSRAM |
| `MCU_SF32LB527UD6` | `SF32LB527UD6` | 128Mb OPI-pSRAM |
| `MCU_SF32LB523LUB6` | `SF32LB523LUB6` | 32Mb OPI-pSRAM |

Pin 23 (`VDD18_VOUT`, "SIP power") is an internal LDO output on the 523,
525 and 527 codes and an externally supplied 3.3V input on
`SF32LB520U36`, so the shared device declares it passive. Supplies
(Table 5-3 and the guide's Table 4-1,
<https://wiki.sifli.com/en/hardware/SF32LB520-3-5-7-HW-Application.html>):
`VBUS` 4.6-5.5V input, `VCC` 3.2-4.7V input, `VBAT` 3.2-4.7V battery
terminal, `VSYS` 3.3V output to `AVDD_BRF`. The two `VDD33_VOUT*`
outputs are off by default and need software enable. Left out: the SiP
memory itself is not modelled as a pin.

## Retrieval notes

The manufacturer endpoint blocked automated binary retrieval. The manufacturer-authored document was retrieved from an authorized source.

## Current official cross-check

The logical pin map was re-audited on 2026-08-05 against these primary SiFli
sources:

- [DS5202-SF32LB52X English datasheet V0.2.5](https://downloads.sifli.com/user%20manual/DS5202-SF32LB52X-Datasheet%20V0p2p5.pdf),
  Figure 5-1 and Tables 5-2, 5-3, and 5-7.
- [SF32LB52X hardware design guide](https://wiki.sifli.com/en/hardware/SF32LB52B-E-G-J-HW-Application.html),
  including the power table and Figure 5-3 PCB pad reference.
- [SiFli KiCad package source at commit `234f4de6`](https://github.com/OpenSiFli/kicad-libraries/blob/234f4de6ae7311f073473393ffb0d0ca48d92a2a/footprint/no_lead_qfn.yml).
- [SiFli SiliconSchema at commit `1c17be05`](https://github.com/OpenSiFli/SiliconSchema/blob/1c17be0504aec66c2a01dcf06e2bfefca4cc87a5/chips/SF32LB52_X/chip.yaml).

Pins 1-14 and 17-69 match the pinned SiliconSchema number-for-number. That
schema revision omits package pins 15 (`VDD_VOUT2`) and 16 (`VDD_VOUT1`), but
the current datasheet pinout and hardware-guide power table independently show
both as internal LDO output/decoupling nodes. The library therefore retains
them as required `power_out` pins. SiliconSchema's semantic pad names `NC22`
and `GND` correspond to datasheet names `NC` and `GND PAD`/`EPAD` here.

## Qualified package geometry

SiFli Figure 5-3 specifies 0.20 x 0.55 mm perimeter copper, 0.30 x
0.65 mm solder-mask openings, 0.20 x 0.55 mm paste openings, and 0.35 mm
pitch. The pinned official KiCad source supplies complete component tolerances
and generates the IPC pull-back thermal-via footprint as follows:

- 68 perimeter lands: 0.55 x 0.25 mm on the left/right sides and 0.25 x
  0.55 mm on the top/bottom sides; side-axis centers at +/-3.30 mm and
  along-edge centers from -2.80 through +2.80 mm in 0.35 mm steps.
- Pin 69 exposed copper: 5.49 x 5.49 mm at the origin on front copper and a
  matching 5.49 x 5.49 mm back-copper pad.
- Nine paste-only round-rectangle apertures: 1.42 x 1.42 mm with 0.25 mm
  corner radius, centered on the Cartesian product of `{-1.83, 0, +1.83}` mm
  in X and Y (about 60.2% exposed-pad coverage).
- Sixteen netted thermal vias: 0.50 mm pad diameter, 0.20 mm drill, centered
  on the Cartesian product of `{-2.495, -0.831667, +0.831667, +2.495}` mm in
  X and Y; every via is pin 69.

`MCU_SF32LB52EUB6` and `MCU_SF32LB52GUC6` reproduce this geometry directly.
The latter is the official 3.3 V / 64 Mb pSRAM ordering variant recorded by
DS5202-SF32LB52X English V0.2.5 and the pinned SiliconSchema. No equivalence is
claimed for part numbers absent from those public manufacturer sources. The EP
is one continuous top-copper land with paste suppressed; nine same-number
auxiliary lands wholly inside that copper create only the segmented stencil
union. Sixteen repeated pin-69 PTH placements and a matching bottom-copper land
remain on the same electrical pin and net. The resulting KiCad and IPC-2581
physical layers match the official geometry without a solid 5.49 mm paste
opening.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `ds0052-sf32lb52x-cn.digest.md` | `ds0052-sf32lb52x-cn.pdf` | draft |
