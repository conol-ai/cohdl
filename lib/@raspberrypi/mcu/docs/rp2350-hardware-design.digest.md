# RP2350A — dual Cortex-M33 / Hazard3 MCU, 150 MHz, 520 kB SRAM, no internal flash, QFN-60 7 × 7 mm

```json
{
  "schema": "pdf-digest/1",
  "class": "mcu",
  "radio": false,
  "device": "@raspberrypi/mcu::RP2350A",
  "parts": [
    "@raspberrypi/mcu::RP2350A_QFN60"
  ],
  "identities": [
    {
      "mfr": "Raspberry Pi",
      "mpn": "RP2350A",
      "lcsc": "C42411118"
    }
  ],
  "source": {
    "title": "Hardware design with RP2350",
    "revision": "Release 3, build 20/08/2026, 06a7f75e58a1",
    "url": "https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf",
    "retrieved_from": null,
    "sha256": "cef88bc7d87e67b4262ee15f2b94b03566667143f4e8daf6931828bef6408059",
    "pages": 25,
    "evidence": "docs/rp2350-hardware-design.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-04, not re-read"
  },
  "status": "draft"
}
```

This document is not the main source of any part note. It holds what the notes on `@raspberrypi/mcu::RP2350A` took from it.

## 0. Page map

Not yet extracted.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Orient the inductor as Raspberry Pi shows: field direction matters even for shielded parts (`rp2350-datasheet.pdf` page 457, p. 7).

- USB: aim for 90 Ω differential over unbroken ground; the guide's 0.8 mm tracks with 0.15 mm gap apply only to its 1 mm two-layer board (p. 16).

- Keep crystal traces short; their capacitance is part of the load (p. 14). Keep QSPI traces short and put the QSPI_SS resistors next to the flash (p. 11, p. 12).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| 200 | µA | VREG_AVDD current | Typ | 22 | p. 8 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

Not yet extracted.

## 8. Pinout and pin description

Not yet extracted.

Pin map read from Figure 148, the QFN-60 top view (`rp2350-datasheet.pdf` page 1335), rendered and inspected, and cross-checked with Tables 1427–1432 (`rp2350-datasheet.pdf` pages 1336–1339) and with the U1 symbol of the minimal-design schematic, Figure 15 (p. 21). Pin 1 is at the top left of the top view and numbers run anticlockwise: 1–15 down the left side, 16–30 along the bottom, 31–45 up the right side, 46–60 along the top. The library splits the supplies into the logical pins `IOVDD` (1, 11, 20, 30, 38, 45) and `DVDD` (6, 23, 39). The library pins `GPIO26`–`GPIO29` are the datasheet's `GPIO26_ADC0`–`GPIO29_ADC3`.

| Pad | Library pin (table in the main digest) | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 61 | GND | GND (exposed pad) | Ground | Ground via the central exposed pad | `rp2350-datasheet.pdf` page 1335, `rp2350-datasheet.pdf` page 1339, p. 21 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

Not yet extracted.

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

Not yet extracted.

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **`XIN`/`XOUT` are `optional`** (≤0.1.4 comment: "Optional 12 MHz crystal oscillator"). The guide agrees an external clock is not strictly required (p. 14), but BOOTSEL mode (USB and UART boot) requires a crystal or an XIN clock (Section 5.2.8.1, `rp2350-datasheet.pdf` page 376). A board without one cannot use the USB bootloader. In 0.1.5 (PR #99) the pins stay `optional` and the comment states this BOOTSEL requirement.

- **Datasheet and guide disagree on DVDD decoupling.** The datasheet wants 4.7 µF on the DVDD pin furthest from the regulator (`rp2350-datasheet.pdf` page 442) and recommends an extra 4.7 µF at pin 23 (`rp2350-datasheet.pdf` page 456). The minimal design fits only 100 nF on each DVDD pin plus COUT (p. 9, p. 21). In @raspberrypi/mcu ≤0.1.4, `rp2350-application.md` says "Place 100 nF close to each supply pin, including each DVDD pin", then mentions the extra 4.7 µF; it does not quote the page 442 rule. 0.1.5 (PR #99) quotes it and notes that the two sources are not reconciled.

- **The guide's crystal table is missing.** Section 4.1 ends "has the following specifications:" with no table (p. 15); the specification is Table 597 in the datasheet (`rp2350-datasheet.pdf` page 556).

- **Load capacitance.** 10.5 pF from 15 pF caps rests on an assumed 3 pF of parasitics (p. 14); the XIN/XOUT pin capacitance is not specified.

- **Package docs checked and found consistent (as of @raspberrypi/mcu 0.1.4):** `docs/README.md` (Figure 144 at PDF pages 1328–1329; Figure 148; the Table 1432 error) and `docs/rp2350-application.md` (pin numbers, Table 1441 ranges, regulator component values at page 456, crystal and USB circuits at pp. 14 and 16, the Table 1446 sum of 15.962 mA and the RP2350-E9 summary) agree with the pages cited. The library pin map matches Figure 148 pad for pad.

## 22. Usage notes

RP2350A is Raspberry Pi's dual-core microcontroller: two Cortex-M33 or two Hazard3 RISC-V cores at 150 MHz, 520 kB SRAM, 8 kB OTP, USB 1.1 host/device with on-chip PHY, 12 PIO state machines and HSTX (`rp2350-datasheet.pdf` page 14). The A suffix is the 7 × 7 mm QFN-60 with 30 GPIOs, 4 of them ADC inputs, and no flash in the package; program code lives in an external QSPI flash of up to 16 MB, with a second 16 MB device possible on a second chip select (`rp2350-datasheet.pdf` page 14). The core runs from 1.1 V made by an on-chip 200 mA switching regulator that needs an external 3.3 µH polarity-marked inductor and a layout copied closely from Raspberry Pi's (`rp2350-datasheet.pdf` page 449, `rp2350-datasheet.pdf` page 453, `rp2350-datasheet.pdf` page 456, p. 8). Choose it when you want a cheap, well-documented MCU with PIO and USB boot; do not choose it if you cannot follow the regulator layout rules, or if you need more than 30 GPIOs (RP2350B, QFN-80) or flash in the package (RP2354A) (`rp2350-datasheet.pdf` page 14).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VREG_AVDD current | | 200 | | µA | "around", from hw text | p. 8 |

**Typical application.**

- **Supplies.** A single 3.3 V supply is typical: IOVDD, QSPI_IOVDD, USB_OTP_VDD, ADC_AVDD, VREG_VIN and VREG_AVDD on 3.3 V, DVDD from the on-chip regulator (`rp2350-datasheet.pdf` page 442, p. 6). VREG_VIN and VREG_AVDD can share one supply only if it is within 3.135–3.63 V (Figure 19); above that, power them separately (Figure 20) (`rp2350-datasheet.pdf` page 451, `rp2350-datasheet.pdf` page 452). USB_OTP_VDD must always be powered, even if USB is never used, and VREG_AVDD must always be powered because it also feeds power-on reset and brown-out detection (`rp2350-datasheet.pdf` page 443). Power VREG_VIN and VREG_AVDD up together; other rails may sequence freely (`rp2350-datasheet.pdf` page 444).

- **Core regulator parts** (`rp2350-datasheet.pdf` page 456, p. 6, p. 8):
  - CIN on VREG_VIN: at least 4.7 µF, at most 50 mΩ parasitic resistance (hw: C6, 4.7 µF 0402 6.3 V X5R).
  - COUT on the 1.1 V output after the inductor: 4.7 µF ±20%, at most 250 mΩ and 6 nH (hw: C7, 4.7 µF 0402 6.3 V X5R).
  - L between VREG_LX and the 1.1 V net: fully shielded, 3.3 µH ±20%, DCR at most 250 mΩ, saturation current at least 1.5 A, marked for polarity. Raspberry Pi recommends Abracon AOTA-B201610S3R3-101-T, 2.0 × 1.6 mm (`rp2350-datasheet.pdf` page 456, `rp2350-datasheet.pdf` page 457, `rp2350-datasheet.pdf` page 458).
  - VREG_AVDD: RC filter, 33 Ω from 3.3 V and 4.7 µF to ground (hw: R3, C9) (p. 6, p. 8, `rp2350-datasheet.pdf` page 452).
  - VREG_FB is fed from the output of COUT; the 1.1 V net also goes to all three DVDD pins (`rp2350-datasheet.pdf` page 456, p. 6).

- **Decoupling.** 100 nF per power pin is the general rule (p. 9). The datasheet asks for 100 nF on the two DVDD pins nearest the regulator and 4.7 µF on the DVDD pin furthest from it (`rp2350-datasheet.pdf` page 442), and recommends a second 4.7 µF on the 1.1 V net at DVDD pin 23, away from LX/COUT (`rp2350-datasheet.pdf` page 456). USB_OTP_VDD and ADC_AVDD each get 100 nF; VREG_VIN gets 4.7 µF (`rp2350-datasheet.pdf` page 443). The minimal design uses 100 nF on each DVDD pin and seven 100 nF on the 3.3 V pins, with pins 53 and 54 sharing one capacitor (C12) for space (p. 9).

- **Flash and BOOTSEL.** Wire QSPI_SS/SCLK/SD0–SD3 directly to a QSPI flash with short traces; the reference uses W25Q128JVSIQ with 100 nF on VCC (p. 11). The bootrom probes with 03h serial read at about 1 MHz and programs with 02h, 05h, 06h and 20h (p. 12, p. 13). QSPI_SS is sampled shortly after reset: low enters BOOTSEL. Pull it low only through a resistor: hw uses 1 kΩ (R6) to the BOOTSEL button; ds calls 4.7 kΩ "a good intermediate value" (p. 11, `rp2350-datasheet.pdf` page 375, `rp2350-datasheet.pdf` page 376). A 10 kΩ pull-up from QSPI_SS to 3.3 V (R1) is DNF for W25Q128JV but may be needed with other flash (p. 11).

- **Crystal.** Abracon ABM8-272-T3, 12 MHz, CL = 10 pF, ESR ≤ 50 Ω, ±30 ppm, drive level 200 µW max (`rp2350-datasheet.pdf` page 556, p. 14). Circuit: XIN to one crystal terminal, XOUT through 1 kΩ (R2) to the other, 15 pF C0G from each terminal to ground, crystal case pads grounded (p. 14). 15 pF / 2 + 3 pF assumed parasitics = 10.5 pF (p. 14). The circuit is tuned for IOVDD = 3.3 V; any other crystal or IOVDD needs retuning and testing (p. 14, `rp2350-datasheet.pdf` page 557).

- **RUN.** Active-low chip enable/reset with an internal pull-up at reset (`rp2350-datasheet.pdf` page 1338). "If RUN is not used, it should be tied high" (`rp2350-datasheet.pdf` page 498). The minimal design has a reset button SW2 from RUN to ground through 1 kΩ (R4) and no external pull-up (p. 21). Double-tapping RUN can select an alternate boot (`rp2350-datasheet.pdf` page 498).

- **USB.** USB_DP/USB_DM need 27 Ω series resistors close to the chip; the pull-ups and pull-downs are internal, so add none (`rp2350-datasheet.pdf` page 1336, p. 16).

**Pitfalls.**

- **Table 1432's IOVDD row is wrong.** It lists IOVDD as 11, 20, 30, 38, 45, 54 (`rp2350-datasheet.pdf` page 1339). Pin 54 is QSPI_IOVDD and pin 1 is IOVDD in Figure 148 (`rp2350-datasheet.pdf` page 1335) and in the minimal-design symbol (p. 21). The library follows the figure.

- Without a crystal or an XIN clock there is no USB and no BOOTSEL: both USB and UART boot need XOSC (`rp2350-datasheet.pdf` page 376, `rp2350-datasheet.pdf` page 1343, p. 14).

- The 1.1 V DVDD net is the inductor's output, not VREG_LX itself (Figure 19, `rp2350-datasheet.pdf` page 452; Figure 3, p. 6). Software can set the regulator output above DVDD's limit (`rp2350-datasheet.pdf` page 1346).

- Pulling QSPI_SS hard to ground breaks flash access after boot; keep the series resistor (p. 11).
