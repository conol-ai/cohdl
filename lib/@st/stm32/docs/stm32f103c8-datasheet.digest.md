# STM32F103C8T6 — Arm Cortex-M3 MCU, 72 MHz, 64 KB flash, 20 KB SRAM, USB FS device and CAN, LQFP48 7x7 mm

```json
{
  "schema": "pdf-digest/1",
  "class": "mcu",
  "radio": false,
  "device": "@st/stm32::STM32F103C8Tx",
  "parts": [
    "@st/stm32::MCU_STM32F103C8T6"
  ],
  "identities": [
    {
      "mfr": "STMicroelectronics",
      "mpn": "STM32F103C8T6",
      "lcsc": "C8734"
    },
    {
      "mfr": "STMicroelectronics",
      "mpn": "STM32F103C8T6TR",
      "lcsc": "C2969777"
    }
  ],
  "source": {
    "title": "STM32F103x8 STM32F103xB datasheet: Medium-density performance line Arm-based 32-bit MCU with 64 or 128 KB Flash, USB, CAN, 7 timers, 2 ADCs, 9 com. interfaces",
    "revision": "DS5319 Rev 18, March 2022 (29-Mar-2022)",
    "url": "https://www.st.com/resource/en/datasheet/stm32f103c8.pdf",
    "retrieved_from": "https://datasheet.lcsc.com/datasheet/pdf/ac66debd4c13334db1d28037926f8881.pdf",
    "sha256": "0596dd57693c93d214c9cb69186429883c853bad8650926def57c1ed3cdf2e9f",
    "pages": 116,
    "evidence": "docs/stm32f103c8-datasheet.evidence.md"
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

**Source file.** The PDF is ST-authored (PDF Author "STMICROELECTRONICS", 116 pages, marked "Datasheet - production data"). It was retrieved from LCSC (part page <https://www.lcsc.com/datasheet/C8734.pdf>) because st.com's robots.txt was unavailable to the policy-bound client on 2026-11-07. The `url` is the official ST URL recorded in `lib/@st/stm32/docs/stm32-part-catalog.md`. Nothing was fetched from st.com, so whether that URL serves the same revision is not established. The PDF is not in the repository; the SHA-256 is of the file that was read.

**Page numbers** are one-based PDF page indices. In this file they equal the printed page numbers ("N/116").

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- ST's recommended land (Figure 63) is 0.50 mm pitch, 0.30 x 1.20 mm pads, 9.70 mm outer span, 7.30 mm inner span, 5.80 mm pad-row length (p. 102). The library uses a different land: see "Not established by the sources".

- Package: body D1 = E1 = 7.000 mm nominal, D = E = 9.000 mm over leads, lead width b = 0.17–0.27 mm, height A = 1.600 mm max (p. 101, p. 102). No exposed pad.

- Place crystals and load capacitors as close as possible to the oscillator pins (p. 52, p. 53).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -65 to +150 | °C | Storage temperature | Limit | 7 | p. 37 |
| -40 | °C | Ambient temperature, suffix 6, low dissipation | Min | 19 | p. 38 |
| -40 | °C | Ambient temperature, suffix 6, maximum dissipation | Min | 19 | p. 38 |
| -40 | °C | Junction temperature, suffix 6 | Min | 19 | p. 38 |
| -5 / +0 | mA | Injected current, 5 V-tolerant pins | Limit | 7 | p. 37 |
| -2 | % | HSI accuracy, factory calibrated | Min | 22 | p. 54 |
| -1.1 | % | HSI accuracy, factory calibrated | Min | 22 | p. 54 |
| -0.5 | V | NRST input low level VIL(NRST) | Min | 22 | p. 66 |
| -0.3 | V | VIN, FT I/O, 2 V < VDD ≤ 3.6 V | Min | 19 | p. 38 |
| -0.3 | V | VIN, FT I/O, VDD = 2 V | Min | 19 | p. 38 |
| -0.3 | V | VIN, standard I/O | Min | 19 | p. 38 |
| -0.3 to 4.0 | V | VDD - VSS (including VDDA and VDD) | Limit | 7 | p. 37 |
| 0 | V | VIN, BOOT0 | Min | 19 | p. 38 |
| 0 | MHz | AHB / APB2 clock | Min | 22 | p. 38 |
| 0 | MHz | APB1 clock | Min | 22 | p. 38 |
| VDD + 0.3 | V | VIN, standard I/O | Max | 19 | p. 38 |
| VSS - 0.3 to 4.0 | V | VIN on any other pin | Limit | 7 | p. 37 |
| VSS - 0.3 to VDD + 4.0 | V | VIN on 5 V-tolerant pins | Limit | 7 | p. 37 |
| VDD + 0.5 | V | NRST input high level VIH(NRST) | Max | 22 | p. 66 |
| 0.8 | V | NRST input low level VIL(NRST) | Max | 22 | p. 66 |
| 1.0 | ms | Reset temporization | Min | 22 | p. 39 |
| 1.4 | µA | VBAT current, RTC on | Typ | 22 | p. 44 |
| 1.8 | V | VBAT | Min | 19 | p. 38 |
| 1.8 | % | HSI accuracy, factory calibrated | Max | 22 | p. 54 |
| 1.8 | V | POR/PDR threshold, falling | Min | 22 | p. 39 |
| 1.84 | V | POR/PDR threshold, rising | Min | 22 | p. 39 |
| 1.88 | V | POR/PDR threshold, falling | Typ | 22 | p. 39 |
| 1.9 | µA | VBAT current, RTC on | Max | 22 | p. 44 |
| 1.92 | V | POR/PDR threshold, rising | Typ | 22 | p. 39 |
| 1.96 | V | POR/PDR threshold, falling | Max | 22 | p. 39 |
| 2 | V | VDD | Min | 19 | p. 38 |
| 2 | V | VDDA, ADC not used (same potential as VDD) | Min | 19 | p. 38 |
| 2 | ms | HSE startup time | Typ | 22 | p. 52 |
| 2 | V | NRST input high level VIH(NRST) | Min | 22 | p. 66 |
| 2.0 | V | POR/PDR threshold, rising | Max | 22 | p. 39 |
| 2.4 | V | VDDA, ADC used | Min | 19 | p. 38 |
| 2.5 | % | HSI accuracy, factory calibrated | Max | 22 | p. 54 |
| 2.5 | s | LSE startup time | Typ | 22 | p. 53 |
| 2.5 | ms | Reset temporization | Typ | 22 | p. 39 |
| 3.0 | V | USB operating VDD | Min | 18 | p. 73 |
| 3.6 | V | USB operating VDD | Max | 18 | p. 73 |
| 3.6 | V | VBAT | Max | 19 | p. 38 |
| 3.6 | V | VDD | Max | 19 | p. 38 |
| 3.6 | V | VDDA, ADC not used (same potential as VDD) | Max | 19 | p. 38 |
| 3.6 | V | VDDA, ADC used | Max | 19 | p. 38 |
| 4 | MHz | HSE crystal/resonator frequency | Min | 16 | p. 52 |
| 4.5 | ms | Reset temporization | Max | 22 | p. 39 |
| ±5 | mA | Injected current, any other pin | Limit | 7 | p. 37 |
| 5.2 | V | VIN, FT I/O, VDD = 2 V | Max | 19 | p. 38 |
| 5.5 | V | VIN, BOOT0 | Max | 19 | p. 38 |
| 5.5 | V | VIN, FT I/O, 2 V < VDD ≤ 3.6 V | Max | 19 | p. 38 |
| 8 | MHz | HSE crystal/resonator frequency | Typ | 16 | p. 52 |
| 16 | MHz | HSE crystal/resonator frequency | Max | 16 | p. 52 |
| 25 / -25 | mA | Current per I/O pin, sunk / sourced | Limit | 7 | p. 37 |
| ±25 | mA | Total injected current | Limit | 7 | p. 37 |
| 30 | kΩ | I/O weak pull-up / pull-down | Min | 22 | p. 61 |
| 30 | kΩ | NRST weak pull-up | Min | 22 | p. 66 |
| 36 | MHz | APB1 clock | Max | 22 | p. 38 |
| 37 |  | GPIO count | Typ | 22 | p. 10 |
| 40 | kΩ | I/O weak pull-up / pull-down | Typ | 22 | p. 61 |
| 40 | kΩ | NRST weak pull-up | Typ | 22 | p. 66 |
| 50 | kΩ | I/O weak pull-up / pull-down | Max | 22 | p. 61 |
| 50 | kΩ | NRST weak pull-up | Max | 22 | p. 66 |
| 50 / 50 | mV | Variation between VDD pins / between ground pins | Limit | 7 | p. 37 |
| 50.0 | mA | Run current | Max | 22 | p. 41 |
| 55 | °C/W | Thermal resistance θJA | Typ | 20 | p. 104 |
| 64 / 20 | KB | Flash / SRAM | Typ | 22 | p. 10 |
| 72 | MHz | AHB / APB2 clock | Max | 22 | p. 38 |
| 85 | °C | Ambient temperature, suffix 6, maximum dissipation | Max | 19 | p. 38 |
| 105 | °C | Ambient temperature, suffix 6, low dissipation | Max | 19 | p. 38 |
| 105 | °C | Junction temperature, suffix 6 | Max | 19 | p. 38 |
| 150 | °C | Junction temperature | Limit | 7 | p. 37 |
| 150 / 150 | mA | Total current into VDD/VDDA / out of VSS | Limit | 7 | p. 37 |
| 363 | mW | Power dissipation, LQFP48, TA = 85 °C (suffix 6) | Max | 19 | p. 38 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| VDD - VSS (including VDDA and VDD) | -0.3 to 4.0 | V | p. 37 |
| VIN on 5 V-tolerant pins | VSS - 0.3 to VDD + 4.0 | V | p. 37 |
| VIN on any other pin | VSS - 0.3 to 4.0 | V | p. 37 |
| Variation between VDD pins / between ground pins | 50 / 50 | mV | p. 37 |
| Total current into VDD/VDDA / out of VSS | 150 / 150 | mA | p. 37 |
| Current per I/O pin, sunk / sourced | 25 / -25 | mA | p. 37 |
| Injected current, 5 V-tolerant pins | -5 / +0 | mA | p. 37 |
| Injected current, any other pin | ±5 | mA | p. 37 |
| Total injected current | ±25 | mA | p. 37 |
| Junction temperature | 150 | °C | p. 37 |
| Storage temperature | -65 to +150 | °C | p. 37 |

## 8. Pinout and pin description

Checked pad by pad against Figure 8, "STM32F103xx performance line LQFP48 pinout" (p. 26, a top view with the pin-1 dot at pad 1), and the LQFP48/UFQFPN48 column of Table 5 (pp. 28–33). All 48 pads carry the signal the library gives them. "Default" and "remap" are Table 5's alternate-function columns.

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | VBAT | VBAT | Power | Backup supply (RTC, LSE, backup registers) | p. 28 |
| 2 | PC13 | PC13-TAMPER-RTC | I/O | TAMPER-RTC | p. 28 |
| 3 | PC14 | PC14-OSC32_IN | I/O | OSC32_IN (LSE) | p. 28 |
| 4 | PC15 | PC15-OSC32_OUT | I/O | OSC32_OUT (LSE) | p. 28 |
| 5 | PD0 | OSC_IN | Input | OSC_IN (HSE) after reset; PD0 by remap | p. 28 |
| 6 | PD1 | OSC_OUT | Output | OSC_OUT (HSE) after reset; PD1 by remap | p. 28 |
| 7 | NRST | NRST | I/O | Reset, active low | p. 28 |
| 8 | VSSA | VSSA | Power | Analog ground | p. 28 |
| 9 | VDDA | VDDA | Power | Analog supply | p. 28 |
| 10 | PA0 | PA0-WKUP | I/O | WKUP, USART2_CTS, ADC12_IN0, TIM2_CH1_ETR | p. 29 |
| 11 | PA1 | PA1 | I/O | USART2_RTS, ADC12_IN1, TIM2_CH2 | p. 29 |
| 12 | PA2 | PA2 | I/O | USART2_TX, ADC12_IN2, TIM2_CH3 | p. 29 |
| 13 | PA3 | PA3 | I/O | USART2_RX, ADC12_IN3, TIM2_CH4 | p. 29 |
| 14 | PA4 | PA4 | I/O | SPI1_NSS, USART2_CK, ADC12_IN4 | p. 29 |
| 15 | PA5 | PA5 | I/O | SPI1_SCK, ADC12_IN5 | p. 29 |
| 16 | PA6 | PA6 | I/O | SPI1_MISO, ADC12_IN6, TIM3_CH1; remap TIM1_BKIN | p. 29 |
| 17 | PA7 | PA7 | I/O | SPI1_MOSI, ADC12_IN7, TIM3_CH2; remap TIM1_CH1N | p. 29 |
| 18 | PB0 | PB0 | I/O | ADC12_IN8, TIM3_CH3; remap TIM1_CH2N | p. 29 |
| 19 | PB1 | PB1 | I/O | ADC12_IN9, TIM3_CH4; remap TIM1_CH3N | p. 29 |
| 20 | PB2 | PB2 | I/O (FT) | PB2/BOOT1 | p. 30 |
| 21 | PB10 | PB10 | I/O (FT) | I2C2_SCL, USART3_TX; remap TIM2_CH3 | p. 30 |
| 22 | PB11 | PB11 | I/O (FT) | I2C2_SDA, USART3_RX; remap TIM2_CH4 | p. 30 |
| 23 | VSS | VSS_1 | Power | Ground | p. 30 |
| 24 | VDD | VDD_1 | Power | Digital supply | p. 30 |
| 25 | PB12 | PB12 | I/O (FT) | SPI2_NSS, I2C2_SMBAl, USART3_CK, TIM1_BKIN | p. 30 |
| 26 | PB13 | PB13 | I/O (FT) | SPI2_SCK, USART3_CTS, TIM1_CH1N | p. 30 |
| 27 | PB14 | PB14 | I/O (FT) | SPI2_MISO, USART3_RTS, TIM1_CH2N | p. 30 |
| 28 | PB15 | PB15 | I/O (FT) | SPI2_MOSI, TIM1_CH3N | p. 30 |
| 29 | PA8 | PA8 | I/O (FT) | USART1_CK, TIM1_CH1, MCO | p. 31 |
| 30 | PA9 | PA9 | I/O (FT) | USART1_TX, TIM1_CH2 | p. 31 |
| 31 | PA10 | PA10 | I/O (FT) | USART1_RX, TIM1_CH3 | p. 31 |
| 32 | PA11 | PA11 | I/O (FT) | USBDM, CANRX, USART1_CTS, TIM1_CH4 | p. 31 |
| 33 | PA12 | PA12 | I/O (FT) | USBDP, CANTX, USART1_RTS, TIM1_ETR | p. 31 |
| 34 | PA13 | PA13 | I/O (FT) | JTMS/SWDIO after reset; PA13 by remap | p. 31 |
| 35 | VSS | VSS_2 | Power | Ground | p. 31 |
| 36 | VDD | VDD_2 | Power | Digital supply | p. 31 |
| 37 | PA14 | PA14 | I/O (FT) | JTCK/SWCLK after reset; PA14 by remap | p. 32 |
| 38 | PA15 | PA15 | I/O (FT) | JTDI after reset; remap TIM2_CH1_ETR, PA15, SPI1_NSS | p. 32 |
| 39 | PB3 | PB3 | I/O (FT) | JTDO after reset; remap TIM2_CH2, PB3, TRACESWO, SPI1_SCK | p. 32 |
| 40 | PB4 | PB4 | I/O (FT) | NJTRST after reset; remap TIM3_CH1, PB4, SPI1_MISO | p. 32 |
| 41 | PB5 | PB5 | I/O | I2C1_SMBAl; remap TIM3_CH2, SPI1_MOSI | p. 32 |
| 42 | PB6 | PB6 | I/O (FT) | I2C1_SCL, TIM4_CH1; remap USART1_TX | p. 32 |
| 43 | PB7 | PB7 | I/O (FT) | I2C1_SDA, TIM4_CH2; remap USART1_RX | p. 32 |
| 44 | BOOT0 | BOOT0 | Input | Boot memory selection | p. 32 |
| 45 | PB8 | PB8 | I/O (FT) | TIM4_CH3; remap I2C1_SCL, CANRX | p. 33 |
| 46 | PB9 | PB9 | I/O (FT) | TIM4_CH4; remap I2C1_SDA, CANTX | p. 33 |
| 47 | VSS | VSS_3 | Power | Ground | p. 33 |
| 48 | VDD | VDD_3 | Power | Digital supply | p. 33 |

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

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| HSE crystal/resonator frequency | 4 | 8 | 16 | MHz | fOSC_IN | p. 52 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| USB operating VDD | 3.0 | | 3.6 | V | full USB electrical spec | p. 73 |

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| VDD | 2 | 3.6 | V | p. 38 |
| VDDA, ADC not used (same potential as VDD) | 2 | 3.6 | V | p. 38 |
| VDDA, ADC used | 2.4 | 3.6 | V | p. 38 |
| VBAT | 1.8 | 3.6 | V | p. 38 |
| VIN, standard I/O | -0.3 | VDD + 0.3 | V | p. 38 |
| VIN, FT I/O, 2 V < VDD ≤ 3.6 V | -0.3 | 5.5 | V | p. 38 |
| VIN, FT I/O, VDD = 2 V | -0.3 | 5.2 | V | p. 38 |
| VIN, BOOT0 | 0 | 5.5 | V | p. 38 |
| Power dissipation, LQFP48, TA = 85 °C (suffix 6) | | 363 | mW | p. 38 |
| Ambient temperature, suffix 6, maximum dissipation | -40 | 85 | °C | p. 38 |
| Ambient temperature, suffix 6, low dissipation | -40 | 105 | °C | p. 38 |
| Junction temperature, suffix 6 | -40 | 105 | °C | p. 38 |

## 20. Thermal

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Thermal resistance θJA | | 55 | | °C/W | LQFP48 7 x 7 mm | p. 104 |

## 21. Gaps

- **Library land is KiCad's, not ST's.** `qfp::KICAD_LQFP_48_7X7MM_P0_5MM` has 0.30 x 1.475 mm pads with centres at ±4.1625 mm, so its outer span is 9.80 mm and its inner span 6.85 mm. ST's Figure 63 gives 0.30 x 1.20 mm pads, 9.70 mm outer and 7.30 mm inner (p. 102). The library pads reach 0.225 mm further inward and 0.05 mm further outward per side. Pitch (0.50 mm), pad width (0.30 mm) and pad-row length (5.80 mm) agree. Pin 1 is at the lower left with numbering counter-clockwise in top view in both the library (+y-down frame, after its quarter turn) and Figure 63.

- **Pad 5 and 6 names.** The library calls them `PD0` and `PD1`; the datasheet's pin names are OSC_IN and OSC_OUT, with PD0/PD1 only by remap (p. 28, p. 33). The pads are right; the names hide the oscillator function.

- **NRST is typed `input` in the library**; Table 5 types it I/O (p. 28).

- **BOOT0/BOOT1 truth table.** The datasheet lists three boot sources and names BOOT1 on PB2, but gives no truth table and refers to AN2606 (p. 15, p. 30). No BOOT0 resistor value is given.

- **VBAT with no battery.** The datasheet gives VBAT's range and purpose but no rule for tying it to VDD when no battery is used, and no VBAT decoupling value (p. 15, p. 36).

- **Decoupling count.** Figure 14 is drawn for five VDD pins (p. 36); the LQFP48 has three (pads 24, 36, 48).

- **BOOT0 input thresholds.** Table 35 gives levels for "all I/Os except BOOT0" only (p. 61); no BOOT0 VIL/VIH is given.

- **The 5 V-tolerant pins are not marked in the library.** All GPIOs are typed `bidirectional`.

- No USB ESD protection, VBUS sensing or crystal ESR limit is specified; the datasheet points to AN2867 for crystals (p. 53).

## 22. Usage notes

The STM32F103C8T6 is a 72 MHz Arm Cortex-M3 microcontroller with 64 KB flash and 20 KB SRAM in a 7 x 7 mm LQFP48, for -40 to 85 °C ambient (suffix 6) (p. 1, p. 10, p. 107). It has a USB 2.0 full-speed device, CAN 2.0B, three USARTs, two SPIs, two I2Cs, two 12-bit ADCs on 10 channels and 37 GPIOs (p. 10, p. 19). It runs from 2.0–3.6 V, with VDDA tied to VDD and a separate VBAT for the RTC and backup registers (p. 15, p. 38). USB needs an HSE crystal (the 48 MHz USB clock comes from the PLL) and an external 1.5 kΩ D+ pull-up (p. 19, p. 73). Do not choose it for crystal-less USB, USB host, or more than 72 MHz (p. 19, p. 38).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| AHB / APB2 clock | 0 | | 72 | MHz | fHCLK, fPCLK2 | p. 38 |
| APB1 clock | 0 | | 36 | MHz | fPCLK1 | p. 38 |
| Flash / SRAM | | 64 / 20 | | KB | STM32F103C8 | p. 10 |
| GPIO count | | 37 | | | STM32F103Cx | p. 10 |
| HSE startup time | | 2 | | ms | VDD stabilized | p. 52 |
| LSE startup time | | 2.5 | | s | TA = 25 °C | p. 53 |
| HSI accuracy, factory calibrated | -2 | | 2.5 | % | TA = -40 to 105 °C | p. 54 |
| HSI accuracy, factory calibrated | -1.1 | | 1.8 | % | TA = 25 °C | p. 54 |
| POR/PDR threshold, falling | 1.8 | 1.88 | 1.96 | V | | p. 39 |
| POR/PDR threshold, rising | 1.84 | 1.92 | 2.0 | V | | p. 39 |
| Reset temporization | 1.0 | 2.5 | 4.5 | ms | TRSTTEMPO | p. 39 |
| NRST weak pull-up | 30 | 40 | 50 | kΩ | VIN = VSS | p. 66 |
| NRST input low level VIL(NRST) | -0.5 | | 0.8 | V | design | p. 66 |
| NRST input high level VIH(NRST) | 2 | | VDD + 0.5 | V | design | p. 66 |
| I/O weak pull-up / pull-down | 30 | 40 | 50 | kΩ | | p. 61 |
| Run current | | | 50.0 | mA | 72 MHz, external clock, all peripherals on, from flash, TA = 85 °C | p. 41 |
| VBAT current, RTC on | | 1.4 | 1.9 | µA | VBAT = 3.3 V typ, max at 85 °C | p. 44 |

**Typical application.**

- Decouple VDD with 100 nF per pin plus one 4.7 µF; Figure 14 draws 5 x 100 nF + 1 x 4.7 µF for VDD1–5, and the 4.7 µF must go on VDD3 (pad 48 on the LQFP48) (p. 36, p. 33). Decouple VDDA with 10 nF + 1 µF (p. 36).

- Connect every VDD, VDDA, VSS and VSSA pin; VDDA and VSSA must be connected to VDD and VSS (p. 15, p. 37). Power VDD and VDDA from the same source; at most 300 mV between them in power-up and operation (p. 38).

- VBAT: 1.8–3.6 V powers the RTC, LSE and backup registers through a power switch when VDD is absent (p. 15).

- NRST has an internal 30–50 kΩ pull-up. Figure 31 adds 0.1 µF from NRST to ground (p. 66, p. 67).

- Boot: BOOT0 (pad 44) and BOOT1, which is shared with PB2 (pad 20), select flash, system memory or SRAM. The system-memory bootloader reprograms flash over USART1 (p. 15, p. 30). Strap BOOT0 low for flash boot.

- HSE: a 4–16 MHz crystal on OSC_IN/OSC_OUT with CL1 = CL2 in the 5–25 pF range, sized with about 10 pF of pin and board capacitance (p. 52, p. 53). It is required for USB (p. 12, p. 19).

- LSE: a 32.768 kHz crystal on PC14/PC15 with CL1 = CL2 in 5–15 pF. ST recommends a crystal with CL ≤ 7 pF and never one with CL = 12.5 pF (p. 54).

- USB: PA11 = USBDM, PA12 = USBDP (p. 31). For full-speed compliance, pull D+ up with 1.5 kΩ to 3.0–3.6 V, and keep VDD at 3.0–3.6 V (p. 73).

- Debug: SWD on PA13 (SWDIO) and PA14 (SWCLK); full JTAG also takes PA15, PB3 and PB4 after reset (pp. 31–32, p. 20).

**Pitfalls.**

- Not every pin is 5 V tolerant. On the LQFP48, PC13–PC15, OSC_IN/OSC_OUT, NRST, PA0–PA7, PB0, PB1 and PB5 have no FT marking (pp. 28–32). FT inputs above VDD + 0.3 V need the internal pull-up/down disabled (p. 38).

- PB2 is also BOOT1 (p. 30). The datasheet leaves its boot role to AN2606 (p. 15), so treat PB2's level at reset as part of the boot strap rather than as a free GPIO.

- PA13–PA15, PB3 and PB4 come out of reset as JTAG/SWD pins (pp. 31–32). Using PA15, PB3 or PB4 as GPIO needs a remap in software.

- Pads 5 and 6 are OSC_IN/OSC_OUT after reset. PD0/PD1 are reached only by remap, and as outputs they are limited to the 50 MHz output mode (p. 33).

- PC13–PC15 are behind the backup power switch: at most 3 mA sink, 2 MHz, 30 pF, and never as a current source such as an LED driver (p. 33).

- The USB clock needs HSE and the PLL; HSI cannot clock USB (p. 12, p. 19).

- An external reset circuit must pull NRST below VIL(NRST) max (0.8 V), or the reset is ignored (p. 66, p. 67).
