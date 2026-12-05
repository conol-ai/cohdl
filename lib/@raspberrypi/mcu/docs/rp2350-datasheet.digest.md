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
    "title": "RP2350 Datasheet: A microcontroller by Raspberry Pi",
    "revision": "build 2025-07-29, build version d126e9e-clean",
    "url": "https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf",
    "retrieved_from": null,
    "sha256": "2877d0f270fb6d6a57943bee58aaad536aa027bea1e5b1c4ce2541a3230d4be8",
    "pages": 1380,
    "evidence": "docs/rp2350-datasheet.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-04, not re-read"
  },
  "status": "draft"
}
```

## 0. Page map

Not yet extracted.

Page numbers are 1-based PDF page indices (`pdftotext -f N -l N`), not the printed footers. In `ds` the PDF page is the printed page + 1 (Figure 148 is printed page 1334, PDF page 1335). In `hw` the PDF page is also the printed page + 1 (Figure 10 is printed page 13, PDF page 14). The URLs and hashes are the ones recorded in `lib/@raspberrypi/mcu/docs/README.md`; the hashes were recomputed from the shipped files. The `hw` URL still says `DS-2`, but the PDF is Release 3 (`rp2350-hardware-design.pdf` page 2).

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Place and route the core regulator first and copy Figures 22–23 (Pico 2) as closely as possible (p. 453, p. 455). Keep the CIN/L/COUT switching loops small, all on the same side as the chip, and join their high-current ground to the QFN ground pad at one point with two adjacent vias (p. 455, p. 456).

- Give CFILT (the VREG_AVDD capacitor) its own low-impedance ground path to the QFN pad, not shared with CIN/COUT (p. 455, p. 456).

- Cut copper away under the inductor and around VREG_LX; on 4+ layer boards also under L/VREG_LX on layer 2 (Figure 24) (p. 455, p. 456).

- Orient the inductor as Raspberry Pi shows: field direction matters even for shielded parts (p. 457, `rp2350-hardware-design.pdf` page 7).

- The Pico 2 bottom layer under the regulator is a ground plane joined to the QFN GND pad (p. 455).

- Land pattern, Figure 144: 60 lands 0.875 × 0.20 mm at 0.40 mm pitch, 7.75 mm outer and 6.00 mm inner span, 3.40 × 3.40 mm centre pad (p. 1329). `qfn::QFN60N40P700X700_1EP340X340` matches this: lands centred at ±3.4375 mm, ±2.80 mm along each edge, pad 1 at top left, numbering anticlockwise, one 3.4 mm square pad 61.

## 3. Supply current, run/active mode

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Typical supply currents, hello_usb | | 14.70 / 0.216 / 0.453 / 0.570 | | mA | VREG_VIN / VREG_AVDD / IOVDD / USB_OTP_VDD, 3.3 V, room temperature; total 52.7 mW | p. 1348 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -40 | °C | Ambient temperature | Min | 19 | p. 1340 |
| -40 to 125 | °C | Junction temperature | Limit | 7 | p. 1340 |
| -3 | % | Core regulator accuracy, normal mode | Min | 22 | p. 1344 |
| -0.5 to 1.21 | V | DVDD | Limit | 7 | p. 1339 |
| -0.5 to 3.63 | V | IOVDD and QSPI_IOVDD | Limit | 7 | p. 1339 |
| -0.5 to 3.63 | V | Voltage at FT IO, IOVDD = 1.8 V or 0 V | Limit | 7 | p. 1340 |
| -0.5 to 4.2 | V | Voltage at FT IO, IOVDD = 2.5 V | Limit | 7 | p. 1340 |
| -0.5 to 5.5 | V | Voltage at FT IO, IOVDD = 3.3 V (IOVDD must be present) | Limit | 7 | p. 1340 |
| -0.5 to IOVDD + 0.5 | V | Voltage at standard IO (QSPI, ADC-capable GPIO26-29) | Limit | 7 | p. 1340 |
| 0 | V | ADC input voltage (also not above IOVDD) | Min | 19 | p. 1342, p. 1069 |
| 0 | MHz | SWCLK frequency | Min | 22 | p. 1343 |
| 0 / 100 | V / kΩ | ADC input range / input impedance | Min | 22 | p. 1342 |
| 0.130 / 0.350 | mm | Lead width b / length L / pitch e | Min | 22 | p. 1328 |
| 0.180 / 0.400 / 0.400 | mm | Lead width b / length L / pitch e | Typ | 22 | p. 1328 |
| 0.230 / 0.450 | mm | Lead width b / length L / pitch e | Max | 22 | p. 1328 |
| 0.35 × IOVDD | V | XIN square-wave VIH / VIL | Max | 22 | p. 1343 |
| 0.5 | V | VOH / VOL, digital IO | Max | 22 | p. 1341 |
| 0.55 | V | Core regulator output, normal mode | Min | 22 | p. 1344, p. 449 |
| 0.65 × IOVDD | V | XIN square-wave VIH / VIL | Min | 22 | p. 1343 |
| 0.8 | V | VIH / VIL, digital IO | Max | 22 | p. 1340, p. 1341 |
| 0.800 | mm | Package height A | Min | 22 | p. 1328 |
| 0.850 | mm | Package height A | Typ | 22 | p. 1328 |
| 0.900 | mm | Package height A | Max | 22 | p. 1328 |
| 1 | MHz | XOSC frequency (crystal or XIN clock) | Min | 16 | p. 1342, p. 556, p. 376 |
| 1 | µA | Input leakage, digital IO | Max | 22 | p. 1340 |
| MSL1 |  | Moisture sensitivity | Typ | 22 | p. 1333 |
| 1.05 | V | DVDD (typ 1.1 V; short-term transients within ±100 mV) | Min | 19 | p. 1344, p. 1345 |
| 1.1 | V | Core regulator output, normal mode | Typ | 22 | p. 1344, p. 449 |
| 1.16 | V | DVDD (typ 1.1 V; short-term transients within ±100 mV) | Max | 19 | p. 1344, p. 1345 |
| 1.62 | V | ADC_AVDD (typ 3.3 V; ADC performance compromised below 2.97 V) | Min | 19 | p. 1345 |
| 1.62 | V | IOVDD (typ 1.8 / 3.3 V) | Min | 19 | p. 1344 |
| 1.62 | V | QSPI_IOVDD, RP2350 (typ 1.8 / 3.3 V) | Min | 19 | p. 1344 |
| 2 | V | VIH on FT inputs, IOVDD = 3.3 V | Min | 19 | p. 1341 |
| 2 | V | VIH / VIL, digital IO | Min | 22 | p. 1340, p. 1341 |
| 2.62 | V | VOH / VOL, digital IO | Min | 22 | p. 1341 |
| 2.7 | V | VREG_VIN (typ 3.3 V) | Min | 19 | p. 1344 |
| 3 | % | Core regulator accuracy, normal mode | Max | 22 | p. 1344 |
| 3 | MHz | Core regulator switching frequency | Typ | 22 | p. 1345 |
| 3.135 | V | USB_OTP_VDD (typ 3.3 V) | Min | 19 | p. 1345 |
| 3.135 | V | VREG_AVDD (typ 3.3 V) | Min | 19 | p. 1344 |
| 3.3 | V | Core regulator output, normal mode | Max | 22 | p. 1344, p. 449 |
| 3.350 | mm | Exposed pad D2 = E2 | Min | 22 | p. 1328 |
| 3.400 | mm | Exposed pad D2 = E2 | Typ | 22 | p. 1328 |
| 3.450 | mm | Exposed pad D2 = E2 | Max | 22 | p. 1328 |
| 3.63 | V | ADC_AVDD (typ 3.3 V; ADC performance compromised below 2.97 V) | Max | 19 | p. 1345 |
| 3.63 | V | IOVDD (typ 1.8 / 3.3 V) | Max | 19 | p. 1344 |
| 3.63 | V | QSPI_IOVDD, RP2350 (typ 1.8 / 3.3 V) | Max | 19 | p. 1344 |
| 3.63 | V | USB_OTP_VDD (typ 3.3 V) | Max | 19 | p. 1345 |
| 3.63 | V | VREG_AVDD (typ 3.3 V) | Max | 19 | p. 1344 |
| 4 | mA | Default GPIO drive strength | Typ | 22 | p. 1336 |
| 5.5 | V | VIH on FT inputs, IOVDD = 3.3 V | Max | 19 | p. 1341 |
| 5.5 | V | VREG_VIN (typ 3.3 V) | Max | 19 | p. 1344 |
| 7 × 7 | mm | Package body D × E | Typ | 22 | p. 1328 |
| 9 | bits | ADC resolution / ENOB | Min | 22 | p. 1342 |
| 10 | MHz | SWCLK frequency | Typ | 22 | p. 1343 |
| 12 | MHz | XOSC frequency (crystal or XIN clock) | Typ | 16 | p. 1342, p. 556, p. 376 |
| 12 / 9.5 | bits | ADC resolution / ENOB | Typ | 22 | p. 1342 |
| 14.25 / 0.873 | kΩ | USB pull-down / pull-up (RPU2) | Min | 22 | p. 1342 |
| 14.70 / 0.216 / 0.453 / 0.570 | mA | Typical supply currents, hello_usb | Typ | 3 | p. 1348 |
| 15.75 / 1.548 | kΩ | USB pull-down / pull-up (RPU2) | Max | 22 | p. 1342 |
| 16 + 16 | MB | External QSPI flash or PSRAM | Max | 22 | p. 14 |
| 20 / 20 | mA | Total current sourced / sunk by QSPI pins | Max | 22 | p. 1341 |
| 30 / 4 |  | GPIO / ADC inputs | Typ | 22 | p. 14 |
| 32 / 36 | kΩ | Pull-up / pull-down resistance | Min | 22 | p. 1341 |
| 40.542 / 12.588 / 14.315 | °C/W | θJA still air / θJB / θJC | Typ | 20 | p. 1329 |
| 50 | MHz | XOSC frequency (crystal or XIN clock) | Max | 16 | p. 1342, p. 556, p. 376 |
| 50 | MHz | SWCLK frequency | Max | 22 | p. 1343 |
| 85 | °C | Ambient temperature | Max | 19 | p. 1340 |
| 86 / 113 | kΩ | Pull-up / pull-down resistance | Max | 22 | p. 1341 |
| 100 / 100 | mA | Total current sourced by GPIOs / sunk into GPIOs | Max | 22 | p. 1341 |
| 150 | MHz | CPU clock | Max | 22 | p. 14 |
| 150 max | °C | Storage temperature | Limit | 7 | p. 1340 |
| 188 | µW | Typical power, lowest low-power state P1.7 | Typ | 22 | p. 1348 |
| 200 / 1 | mA | Core regulator output current, normal / low-power mode | Max | 13 | p. 1344 |
| 260 | mA | Core regulator current limit, normal mode | Min | 11 | p. 1344 |
| 500 | mA | Core regulator current limit, normal mode | Typ | 11 | p. 1344 |
| 520 / 8 | kB | SRAM / OTP | Typ | 22 | p. 14 |
| 800 | mA | Core regulator current limit, normal mode | Max | 11 | p. 1344 |
| 1170 | µW | Typical power, RUN held low | Typ | 22 | p. 1348 |
| 2000 / 4000 / 500 | V | ESD HBM / HBM on FT pins / CDM | Max | 22 | p. 1340 |
| ADC_AVDD | V | ADC input voltage (also not above IOVDD) | Max | 19 | p. 1342, p. 1069 |
| ADC_AVDD | V / kΩ | ADC input range / input impedance | Max | 22 | p. 1342 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| DVDD | -0.5 to 1.21 | V | p. 1339 |
| IOVDD and QSPI_IOVDD | -0.5 to 3.63 | V | p. 1339 |
| Voltage at standard IO (QSPI, ADC-capable GPIO26-29) | -0.5 to IOVDD + 0.5 | V | p. 1340 |
| Voltage at FT IO, IOVDD = 3.3 V (IOVDD must be present) | -0.5 to 5.5 | V | p. 1340 |
| Voltage at FT IO, IOVDD = 2.5 V | -0.5 to 4.2 | V | p. 1340 |
| Voltage at FT IO, IOVDD = 1.8 V or 0 V | -0.5 to 3.63 | V | p. 1340 |
| Junction temperature | -40 to 125 | °C | p. 1340 |
| Storage temperature | 150 max | °C | p. 1340 |

## 8. Pinout and pin description

Pin map read from Figure 148, the QFN-60 top view (p. 1335), rendered and inspected, and cross-checked with Tables 1427–1432 (pp. 1336–1339) and with the U1 symbol of the minimal-design schematic, Figure 15 (`rp2350-hardware-design.pdf` page 21). Pin 1 is at the top left of the top view and numbers run anticlockwise: 1–15 down the left side, 16–30 along the bottom, 31–45 up the right side, 46–60 along the top. The library splits the supplies into the logical pins `IOVDD` (1, 11, 20, 30, 38, 45) and `DVDD` (6, 23, 39). The library pins `GPIO26`–`GPIO29` are the datasheet's `GPIO26_ADC0`–`GPIO29_ADC3`.

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | IOVDD | IOVDD | Power | IO supply (Figure 148; Table 1432 omits this pin, see below) | p. 1335 |
| 2 | GPIO0 | GPIO0 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 3 | GPIO1 | GPIO1 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 4 | GPIO2 | GPIO2 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 5 | GPIO3 | GPIO3 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 6 | DVDD | DVDD | Power | Core supply, 1.1 V | p. 1335, p. 1339 |
| 7 | GPIO4 | GPIO4 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 8 | GPIO5 | GPIO5 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 9 | GPIO6 | GPIO6 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 10 | GPIO7 | GPIO7 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 11 | IOVDD | IOVDD | Power | IO supply | p. 1335, p. 1339 |
| 12 | GPIO8 | GPIO8 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 13 | GPIO9 | GPIO9 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 14 | GPIO10 | GPIO10 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 15 | GPIO11 | GPIO11 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 16 | GPIO12 | GPIO12 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 17 | GPIO13 | GPIO13 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 18 | GPIO14 | GPIO14 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1336 |
| 19 | GPIO15 | GPIO15 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 20 | IOVDD | IOVDD | Power | IO supply | p. 1335, p. 1339 |
| 21 | XIN | XIN | Analogue (XOSC) | Crystal oscillator input; may be driven by a square wave | p. 1335, p. 1338 |
| 22 | XOUT | XOUT | Analogue (XOSC) | Crystal oscillator output | p. 1335, p. 1338 |
| 23 | DVDD | DVDD | Power | Core supply, 1.1 V; furthest DVDD from the regulator | p. 1335, p. 1339 |
| 24 | SWCLK | SWCLK | Digital In (FT), pull-up | Serial Wire Debug clock | p. 1335, p. 1338 |
| 25 | SWDIO | SWDIO | Digital IO (FT), pull-up | Serial Wire Debug data | p. 1335, p. 1338 |
| 26 | RUN | RUN | Digital In (FT), pull-up | Chip enable / reset_n, active low | p. 1335, p. 1338 |
| 27 | GPIO16 | GPIO16 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 28 | GPIO17 | GPIO17 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 29 | GPIO18 | GPIO18 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 30 | IOVDD | IOVDD | Power | IO supply | p. 1335, p. 1339 |
| 31 | GPIO19 | GPIO19 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 32 | GPIO20 | GPIO20 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 33 | GPIO21 | GPIO21 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 34 | GPIO22 | GPIO22 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 35 | GPIO23 | GPIO23 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 36 | GPIO24 | GPIO24 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 37 | GPIO25 | GPIO25 | Digital IO (FT), pull-down | User IO | p. 1335, p. 1337 |
| 38 | IOVDD | IOVDD | Power | IO supply | p. 1335, p. 1339 |
| 39 | DVDD | DVDD | Power | Core supply, 1.1 V | p. 1335, p. 1339 |
| 40 | GPIO26 | GPIO26_ADC0 | Digital IO / Analogue, pull-down (not FT) | User IO or ADC input 0 | p. 1335, p. 1337 |
| 41 | GPIO27 | GPIO27_ADC1 | Digital IO / Analogue, pull-down (not FT) | User IO or ADC input 1 | p. 1335, p. 1337 |
| 42 | GPIO28 | GPIO28_ADC2 | Digital IO / Analogue, pull-down (not FT) | User IO or ADC input 2 | p. 1335, p. 1337 |
| 43 | GPIO29 | GPIO29_ADC3 | Digital IO / Analogue, pull-down (not FT) | User IO or ADC input 3 | p. 1335, p. 1337 |
| 44 | ADC_AVDD | ADC_AVDD | Power | ADC supply | p. 1335, p. 1339 |
| 45 | IOVDD | IOVDD | Power | IO supply | p. 1335, p. 1339 |
| 46 | VREG_AVDD | VREG_AVDD | Power | Regulator analogue supply; also powers POR and brown-out | p. 1335, p. 1339, p. 443 |
| 47 | VREG_PGND | VREG_PGND | Ground | Regulator power ground | p. 1335, p. 1339 |
| 48 | VREG_LX | VREG_LX | Power (switching) | Regulator switching output, to the inductor | p. 1335, p. 1339 |
| 49 | VREG_VIN | VREG_VIN | Power | Regulator input supply | p. 1335, p. 1339 |
| 50 | VREG_FB | VREG_FB | Analogue input | Regulator feedback input | p. 1335, p. 1339 |
| 51 | USB_DM | USB_DM | USB IO (USB_OTP_VDD) | USB data -, 27 Ω series resistor required | p. 1335, p. 1339 |
| 52 | USB_DP | USB_DP | USB IO (USB_OTP_VDD) | USB data +, 27 Ω series resistor required | p. 1335, p. 1338 |
| 53 | USB_OTP_VDD | USB_OTP_VDD | Power | USB PHY and OTP supply; always required | p. 1335, p. 1339, p. 443 |
| 54 | QSPI_IOVDD | QSPI_IOVDD | Power | QSPI IO supply | p. 1335, p. 1339 |
| 55 | QSPI_SD3 | QSPI_SD3 | Digital IO (QSPI_IOVDD), pull-up | QSPI data 3; UART-boot RX | p. 1335, p. 1338, p. 376 |
| 56 | QSPI_SCLK | QSPI_SCLK | Digital IO (QSPI_IOVDD), pull-down | QSPI clock | p. 1335, p. 1338 |
| 57 | QSPI_SD0 | QSPI_SD0 | Digital IO (QSPI_IOVDD), pull-down | QSPI data 0 | p. 1335, p. 1338 |
| 58 | QSPI_SD2 | QSPI_SD2 | Digital IO (QSPI_IOVDD), pull-up | QSPI data 2; UART-boot TX | p. 1335, p. 1338, p. 376 |
| 59 | QSPI_SD1 | QSPI_SD1 | Digital IO (QSPI_IOVDD), pull-down | QSPI data 1; high at BOOTSEL selects UART boot | p. 1335, p. 1338, p. 376 |
| 60 | QSPI_SS | QSPI_SS | Digital IO (QSPI_IOVDD), pull-up | QSPI chip select; low at boot selects BOOTSEL | p. 1335, p. 1338, p. 375 |
| 61 | GND | GND (exposed pad) | Ground | Ground via the central exposed pad | p. 1335, p. 1339, `rp2350-hardware-design.pdf` page 21 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Core regulator current limit, normal mode | 260 | 500 | 800 | mA | | p. 1344 |

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Core regulator output current, normal / low-power mode | | | 200 / 1 | mA | | p. 1344 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| XOSC frequency (crystal or XIN clock) | 1 | 12 | 50 | MHz | PLL needs ≥ 5 MHz; bootrom assumes 12 MHz | p. 1342, p. 556, p. 376 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| IOVDD (typ 1.8 / 3.3 V) | 1.62 | 3.63 | V | p. 1344 |
| QSPI_IOVDD, RP2350 (typ 1.8 / 3.3 V) | 1.62 | 3.63 | V | p. 1344 |
| DVDD (typ 1.1 V; short-term transients within ±100 mV) | 1.05 | 1.16 | V | p. 1344, p. 1345 |
| VREG_VIN (typ 3.3 V) | 2.7 | 5.5 | V | p. 1344 |
| VREG_AVDD (typ 3.3 V) | 3.135 | 3.63 | V | p. 1344 |
| USB_OTP_VDD (typ 3.3 V) | 3.135 | 3.63 | V | p. 1345 |
| ADC_AVDD (typ 3.3 V; ADC performance compromised below 2.97 V) | 1.62 | 3.63 | V | p. 1345 |
| VIH on FT inputs, IOVDD = 3.3 V | 2 | 5.5 | V | p. 1341 |
| ADC input voltage (also not above IOVDD) | 0 | ADC_AVDD | V | p. 1342, p. 1069 |
| Ambient temperature | -40 | 85 | °C | p. 1340 |

## 20. Thermal

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| θJA still air / θJB / θJC | | 40.542 / 12.588 / 14.315 | | °C/W | RP2350A QFN-60 | p. 1329 |

## 21. Gaps

Library and package-doc claims compared with the sources, most important first:

- **`RUN` is declared `optional`; in @raspberrypi/mcu ≤0.1.4 its comment says SWCLK, SWDIO and RUN "need not be routed in every design" (comment corrected in 0.1.5, PR #99).** The datasheet says "If RUN is not used, it should be tied high" (Section 7.3.3, p. 498). RUN does have an internal pull-up at reset (Table 1430, p. 1338), but the source does not say it may float. Leaving RUN unconnected is not established. 0.1.5 keeps RUN `optional` but its comment and application note say to tie it high or drive it from a reset circuit.

- **`XIN`/`XOUT` are `optional`** (≤0.1.4 comment: "Optional 12 MHz crystal oscillator"). The guide agrees an external clock is not strictly required (`rp2350-hardware-design.pdf` page 14), but BOOTSEL mode (USB and UART boot) requires a crystal or an XIN clock (Section 5.2.8.1, p. 376). A board without one cannot use the USB bootloader. In 0.1.5 (PR #99) the pins stay `optional` and the comment states this BOOTSEL requirement.

- **Pin types the library cannot express.**
  - `QSPI_SS` is typed `output`, but the bootrom samples it as the BOOTSEL input (p. 375). The type is unchanged in 0.1.5; its comment there records the BOOTSEL role.
  - `VREG_PGND` and `GND` are typed `power_in`; both are grounds (p. 1339).
  - `VREG_FB` is `passive`; the datasheet calls it the regulator feedback input (p. 1339).
  - `DVDD` is `power_in` with no `power_out` on its net: the 1.1 V comes from `VREG_LX` (`passive`) through the inductor (p. 452).

- **The footprint's paste and vias.** Figure 144 gives copper only (p. 1329); no paste segmentation, thermal-via array or courtyard is specified. The library's single 3.4 mm paste opening and 8.25 mm courtyard are not from the source.

- **Absolute maximum ratings are incomplete.** Table 1433 lists DVDD, IOVDD/QSPI_IOVDD and pin voltages only; VREG_VIN, VREG_AVDD, USB_OTP_VDD and ADC_AVDD have no absolute maximum (p. 1339, p. 1340). No maximum operating junction temperature is given beyond the -40 to 125 °C absolute rating.

- **Datasheet and guide disagree on DVDD decoupling.** The datasheet wants 4.7 µF on the DVDD pin furthest from the regulator (p. 442) and recommends an extra 4.7 µF at pin 23 (p. 456). The minimal design fits only 100 nF on each DVDD pin plus COUT (`rp2350-hardware-design.pdf` page 9, `rp2350-hardware-design.pdf` page 21). In @raspberrypi/mcu ≤0.1.4, `rp2350-application.md` says "Place 100 nF close to each supply pin, including each DVDD pin", then mentions the extra 4.7 µF; it does not quote the page 442 rule. 0.1.5 (PR #99) quotes it and notes that the two sources are not reconciled.

- **Datasheet text inconsistency.** Section 6.3.8.1 says COUT "must be placed between VREG_VIN and VREG_PGND" (p. 456), while Figures 19 and 22 put the output capacitor on the 1.1 V net (p. 452). The sentence probably means CIN; the source does not say.

- **The guide's crystal table is missing.** Section 4.1 ends "has the following specifications:" with no table (`rp2350-hardware-design.pdf` page 15); the specification is Table 597 in the datasheet (p. 556).

- **Power tables name a rail `ADC_IOVDD`** (Tables 1445, 1446, p. 1348); the pin is `ADC_AVDD` everywhere else.

- Not given by these sources: a recommended LDO or input supply, ESD protection for USB, a land-pattern solder-mask rule, and any qualification of inductors other than the Abracon part (p. 457).

## 22. Usage notes

RP2350A is Raspberry Pi's dual-core microcontroller: two Cortex-M33 or two Hazard3 RISC-V cores at 150 MHz, 520 kB SRAM, 8 kB OTP, USB 1.1 host/device with on-chip PHY, 12 PIO state machines and HSTX (p. 14). The A suffix is the 7 × 7 mm QFN-60 with 30 GPIOs, 4 of them ADC inputs, and no flash in the package; program code lives in an external QSPI flash of up to 16 MB, with a second 16 MB device possible on a second chip select (p. 14). The core runs from 1.1 V made by an on-chip 200 mA switching regulator that needs an external 3.3 µH polarity-marked inductor and a layout copied closely from Raspberry Pi's (p. 449, p. 453, p. 456, `rp2350-hardware-design.pdf` page 8). Choose it when you want a cheap, well-documented MCU with PIO and USB boot; do not choose it if you cannot follow the regulator layout rules, or if you need more than 30 GPIOs (RP2350B, QFN-80) or flash in the package (RP2354A) (p. 14).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| CPU clock | | | 150 | MHz | Dual Cortex-M33 or Hazard3 | p. 14 |
| SRAM / OTP | | 520 / 8 | | kB | | p. 14 |
| External QSPI flash or PSRAM | | | 16 + 16 | MB | Second 16 MB on optional second chip select | p. 14 |
| GPIO / ADC inputs | | 30 / 4 | | | RP2350A, QFN-60, no internal flash | p. 14 |
| XIN square-wave VIH / VIL | 0.65 × IOVDD | | 0.35 × IOVDD | V | VIH min / VIL max; XOUT floating | p. 1343 |
| SWCLK frequency | 0 | 10 | 50 | MHz | | p. 1343 |
| Input leakage, digital IO | | | 1 | µA | | p. 1340 |
| VIH / VIL, digital IO | 2 | | 0.8 | V | IOVDD = 3.3 V; VIH min / VIL max | p. 1340, p. 1341 |
| VOH / VOL, digital IO | 2.62 | | 0.5 | V | IOVDD = 3.3 V, IOH/IOL = selected 2/4/8/12 mA drive | p. 1341 |
| Pull-up / pull-down resistance | 32 / 36 | | 86 / 113 | kΩ | IOVDD = 3.3 V | p. 1341 |
| Total current sourced by GPIOs / sunk into GPIOs | | | 100 / 100 | mA | IIOVDD_MAX / IIOVSS_MAX | p. 1341 |
| Total current sourced / sunk by QSPI pins | | | 20 / 20 | mA | | p. 1341 |
| Default GPIO drive strength | | 4 | | mA | | p. 1336 |
| USB pull-down / pull-up (RPU2) | 14.25 / 0.873 | | 15.75 / 1.548 | kΩ | Internal | p. 1342 |
| ADC resolution / ENOB | 9 | 12 / 9.5 | | bits | ENOB min 9 | p. 1342 |
| ADC input range / input impedance | 0 / 100 | | ADC_AVDD | V / kΩ | | p. 1342 |
| Core regulator output, normal mode | 0.55 | 1.1 | 3.3 | V | Default 1.1 V at start-up | p. 1344, p. 449 |
| Core regulator accuracy, normal mode | -3 | | 3 | % | Of selected output | p. 1344 |
| Core regulator switching frequency | | 3 | | MHz | | p. 1345 |
| Typical power, RUN held low | | 1170 | | µW | All rails 3.3 V | p. 1348 |
| Typical power, lowest low-power state P1.7 | | 188 | | µW | | p. 1348 |
| ESD HBM / HBM on FT pins / CDM | | | 2000 / 4000 / 500 | V | JS-001-2012 / JESD22-C101E | p. 1340 |
| Package body D × E | | 7 × 7 | | mm | BSC | p. 1328 |
| Exposed pad D2 = E2 | 3.350 | 3.400 | 3.450 | mm | | p. 1328 |
| Lead width b / length L / pitch e | 0.130 / 0.350 | 0.180 / 0.400 / 0.400 | 0.230 / 0.450 | mm | | p. 1328 |
| Package height A | 0.800 | 0.850 | 0.900 | mm | | p. 1328 |
| Moisture sensitivity | | MSL1 | | | QFN-60; reflow peak Tp 260 °C | p. 1333 |

**Typical application.**

- **Supplies.** A single 3.3 V supply is typical: IOVDD, QSPI_IOVDD, USB_OTP_VDD, ADC_AVDD, VREG_VIN and VREG_AVDD on 3.3 V, DVDD from the on-chip regulator (p. 442, `rp2350-hardware-design.pdf` page 6). VREG_VIN and VREG_AVDD can share one supply only if it is within 3.135–3.63 V (Figure 19); above that, power them separately (Figure 20) (p. 451, p. 452). USB_OTP_VDD must always be powered, even if USB is never used, and VREG_AVDD must always be powered because it also feeds power-on reset and brown-out detection (p. 443). Power VREG_VIN and VREG_AVDD up together; other rails may sequence freely (p. 444).

- **Core regulator parts** (p. 456, `rp2350-hardware-design.pdf` page 6, `rp2350-hardware-design.pdf` page 8):
  - CIN on VREG_VIN: at least 4.7 µF, at most 50 mΩ parasitic resistance (hw: C6, 4.7 µF 0402 6.3 V X5R).
  - COUT on the 1.1 V output after the inductor: 4.7 µF ±20%, at most 250 mΩ and 6 nH (hw: C7, 4.7 µF 0402 6.3 V X5R).
  - L between VREG_LX and the 1.1 V net: fully shielded, 3.3 µH ±20%, DCR at most 250 mΩ, saturation current at least 1.5 A, marked for polarity. Raspberry Pi recommends Abracon AOTA-B201610S3R3-101-T, 2.0 × 1.6 mm (p. 456, p. 457, p. 458).
  - VREG_AVDD: RC filter, 33 Ω from 3.3 V and 4.7 µF to ground (hw: R3, C9) (`rp2350-hardware-design.pdf` page 6, `rp2350-hardware-design.pdf` page 8, p. 452).
  - VREG_FB is fed from the output of COUT; the 1.1 V net also goes to all three DVDD pins (p. 456, `rp2350-hardware-design.pdf` page 6).

- **External 1.1 V instead** (Figure 21): omit the inductor, connect VREG_FB to ground, keep VREG_VIN and VREG_AVDD powered with one input capacitor, and write the VREG HIZ bit; until then the regulator draws about 400 µA (p. 452, p. 453). Never use the regulator's low-power mode with an external DVDD (p. 449).

- **Decoupling.** 100 nF per power pin is the general rule (`rp2350-hardware-design.pdf` page 9). The datasheet asks for 100 nF on the two DVDD pins nearest the regulator and 4.7 µF on the DVDD pin furthest from it (p. 442), and recommends a second 4.7 µF on the 1.1 V net at DVDD pin 23, away from LX/COUT (p. 456). USB_OTP_VDD and ADC_AVDD each get 100 nF; VREG_VIN gets 4.7 µF (p. 443). The minimal design uses 100 nF on each DVDD pin and seven 100 nF on the 3.3 V pins, with pins 53 and 54 sharing one capacitor (C12) for space (`rp2350-hardware-design.pdf` page 9).

- **Flash and BOOTSEL.** Wire QSPI_SS/SCLK/SD0–SD3 directly to a QSPI flash with short traces; the reference uses W25Q128JVSIQ with 100 nF on VCC (`rp2350-hardware-design.pdf` page 11). The bootrom probes with 03h serial read at about 1 MHz and programs with 02h, 05h, 06h and 20h (`rp2350-hardware-design.pdf` page 12, `rp2350-hardware-design.pdf` page 13). QSPI_SS is sampled shortly after reset: low enters BOOTSEL. Pull it low only through a resistor: hw uses 1 kΩ (R6) to the BOOTSEL button; ds calls 4.7 kΩ "a good intermediate value" (`rp2350-hardware-design.pdf` page 11, p. 375, p. 376). A 10 kΩ pull-up from QSPI_SS to 3.3 V (R1) is DNF for W25Q128JV but may be needed with other flash (`rp2350-hardware-design.pdf` page 11).

- **UART boot.** BOOTSEL with QSPI_SD1 driven high selects UART boot on QSPI_SD2 (TX) and QSPI_SD3 (RX), 1 Mbaud 8n1 (p. 376, p. 417).

- **Crystal.** Abracon ABM8-272-T3, 12 MHz, CL = 10 pF, ESR ≤ 50 Ω, ±30 ppm, drive level 200 µW max (p. 556, `rp2350-hardware-design.pdf` page 14). Circuit: XIN to one crystal terminal, XOUT through 1 kΩ (R2) to the other, 15 pF C0G from each terminal to ground, crystal case pads grounded (`rp2350-hardware-design.pdf` page 14). 15 pF / 2 + 3 pF assumed parasitics = 10.5 pF (`rp2350-hardware-design.pdf` page 14). The circuit is tuned for IOVDD = 3.3 V; any other crystal or IOVDD needs retuning and testing (`rp2350-hardware-design.pdf` page 14, p. 557).

- **RUN.** Active-low chip enable/reset with an internal pull-up at reset (p. 1338). "If RUN is not used, it should be tied high" (p. 498). The minimal design has a reset button SW2 from RUN to ground through 1 kΩ (R4) and no external pull-up (`rp2350-hardware-design.pdf` page 21). Double-tapping RUN can select an alternate boot (p. 498).

- **USB.** USB_DP/USB_DM need 27 Ω series resistors close to the chip; the pull-ups and pull-downs are internal, so add none (p. 1336, `rp2350-hardware-design.pdf` page 16).

- **SWD.** SWCLK and SWDIO have internal pull-ups at reset (p. 1338). Connect probe ground directly as well (p. 1343).

- **ADC pins.** For analog use set IE = 0 and OD = 1 in the pad register (p. 1069).

**Pitfalls.**

- **Table 1432's IOVDD row is wrong.** It lists IOVDD as 11, 20, 30, 38, 45, 54 (p. 1339). Pin 54 is QSPI_IOVDD and pin 1 is IOVDD in Figure 148 (p. 1335) and in the minimal-design symbol (`rp2350-hardware-design.pdf` page 21). The library follows the figure.

- Do not take QFN-80 (RP2350B) pin numbers from Figure 149 or the second column of Tables 1427–1432 (p. 1335, p. 1336).

- GPIO26–GPIO29 (pins 40–43) are not fault-tolerant: their inputs must stay at or below IOVDD, even when ADC_AVDD is higher (p. 1337, p. 443, p. 1069). The other GPIOs tolerate 5.5 V only while IOVDD is powered at 3.3 V (p. 1336, p. 1340).

- With IOVDD at 1.8 V, set VOLTAGE_SELECT. Running IO above 1.8 V with the 1.8 V thresholds selected may damage the chip (p. 442).

- Without a crystal or an XIN clock there is no USB and no BOOTSEL: both USB and UART boot need XOSC (p. 376, p. 1343, `rp2350-hardware-design.pdf` page 14).

- The 1.1 V DVDD net is the inductor's output, not VREG_LX itself (Figure 19, p. 452; Figure 3, `rp2350-hardware-design.pdf` page 6). Software can set the regulator output above DVDD's limit (p. 1346).

- Silicon stepping is not in the MPN: markings carry A2, A3 or A4 (p. 1332). Erratum RP2350-E9 (A2 only, fixed in A3) makes a Bank 0 input source about 120 µA at mid-rail when IE is on; a pull of 8.2 kΩ or less, or IE = 0, avoids it (p. 1367, p. 1368, p. 1369).

- The Table 1446 currents are typical examples, not limits (p. 1348).

- Sum of all GPIO source current is 100 mA, and of QSPI pins 20 mA (p. 1341).
