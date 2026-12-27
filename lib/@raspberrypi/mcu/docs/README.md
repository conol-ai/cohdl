# Official documentation

Manufacturer documents are retained unchanged. The package's MIT license
applies to its original code and application note, not to Raspberry Pi PDFs.
The PDFs retain their own copyright and CC BY-ND 4.0 notices.

## `rp2350-datasheet.pdf`

- Retrieved: 2026-07-30.
- Covers: `RP2350A` / `RP2350A` in the 7 x 7 mm QFN-60 package.
- Document identity: build date 2025-07-29, build version
  `d126e9e-clean`.
- Official URL:
  <https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf>
- SHA-256:
  `2877d0f270fb6d6a57943bee58aaad536aa027bea1e5b1c4ce2541a3230d4be8`
- Footprint authority: Figure 144, "Recommended PCB Footprint for the
  RP2350 QFN-60 package."

The pin map follows Figure 148. Table 1432's IOVDD row incorrectly substitutes
pin 54 for pin 1 relative to that figure; pin 54 is QSPI_IOVDD. No pin binding
was changed by the application-note update. The package
drawing and recommended land pattern were visually inspected on PDF pages
1328-1329.

## `rp2350-hardware-design.pdf`

- Retrieved: 2026-10-16 from Raspberry Pi's official document service.
- Title: Hardware design with RP2350.
- Identity: Release 3, build 20/08/2026, `06a7f75e58a1`; release-history
  date 24 August 2026. The URL retains `DS-2` although the PDF is Release 3.
- Official URL:
  <https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf>
- SHA-256:
  `cef88bc7d87e67b4262ee15f2b94b03566667143f4e8daf6931828bef6408059`
- Size: 8,543,080 bytes, 25 pages.
- Copyright Raspberry Pi 2022-2026; CC BY-ND 4.0, retained unmodified.

## `rp2350-application.md`

Original summary for `raspberrypi_mcu::RP2350A` and
`raspberrypi_mcu::RP2350A_QFN60`, attached to both API symbols so a registry
document lookup can return the support-circuit information directly.

Reviewed against the included manufacturer sources on 2026-10-16. Regulator,
decoupling, flash, crystal and USB diagrams were visually inspected, along
with the QFN-60 pinout, supply/current tables and GPIO erratum. References use
1-based PDF page numbers. The note distinguishes manufacturer requirements,
reference examples, typical measurements and application-level obligations.
It does not certify a PCB, substitute part, firmware implementation or
passive USB PD analyzer design.

## RUN and crystal guidance in 0.1.5

Re-audited on 2026-11-07. The device comment said RUN "need not be routed";
datasheet section 7.3.3 (PDF p. 498) says "If RUN is not used, it should be
tied high". RUN keeps its internal pull-up at reset (Table 1430, PDF p. 1338)
and stays `optional`, as NRST does in the STM32, GD32 and CH32 packages; its
comment and the application note now say to tie it high or drive it from a
reset circuit. The XIN/XOUT comment now records that BOOTSEL mode, both USB
and UART boot, needs a crystal or an XIN clock (section 5.2.8.1, PDF p. 376),
and the QSPI_SS comment records its BOOTSEL input role (PDF pp. 375-376).
The application note also quotes the DVDD decoupling rule of PDF p. 442.
No pin, pin number, type, connection obligation, part or land changed.

## qfn 0.3.0 in 0.1.6

Only the `qfn` dependency pin changed, from 0.2.1 to 0.3.0. `qfn` 0.3.0 removes `QFN48N40P600X600_1EP405X360`, which this package never used. `qfn::QFN60N40P700X700_1EP340X340` is byte-identical in 0.3.0. No part, pin or land changed.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `rp2350-datasheet.digest.md` | `rp2350-datasheet.pdf` | draft |
| `rp2350-hardware-design.digest.md` | `rp2350-hardware-design.pdf` | draft |

## RP235x variants in 0.2.0

The following are the existing local copies, reused without a new download.
The first is the pin, supply and land authority. The second is a design cross-check.

- `rp2350-datasheet.pdf` RP2350A RP2350B RP2354A RP2354B <https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf> SHA-256 `2877d0f270fb6d6a57943bee58aaad536aa027bea1e5b1c4ce2541a3230d4be8` (1380 pages).
- `rp2350-hardware-design.pdf` RP2350A RP2350B RP2354A RP2354B <https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf> SHA-256 `cef88bc7d87e67b4262ee15f2b94b03566667143f4e8daf6931828bef6408059` (25 pages).

See [rp235x-variants.md](rp235x-variants.md) for RP2350B, RP2354A and RP2354B.
The reduced-paddle QFN-80 land follows Figure 146. Its generated body
uses Figure 145 as recorded in [qfn-outline.evidence.md](qfn-outline.evidence.md).
No external CAD was used. RP2354A reuses the existing QFN-60 land.
