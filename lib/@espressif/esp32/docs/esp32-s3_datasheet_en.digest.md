# ESP32-S3 Series Datasheet (v2.2, 2026-03-05)

```json
{
  "schema": "pdf-digest/1",
  "class": "mcu",
  "radio": true,
  "devices": [
    {
      "device": "@espressif/esp32::ESP32_S3_SOC",
      "parts": [
        "@espressif/esp32::ESP32_S3"
      ],
      "identities": [
        {
          "mfr": "Espressif",
          "mpn": "ESP32-S3",
          "lcsc": "C2913192"
        }
      ]
    },
    {
      "device": "@espressif/esp32::ESP32_S3R8_SOC",
      "parts": [
        "@espressif/esp32::ESP32_S3R8"
      ],
      "identities": [
        {
          "mfr": "Espressif",
          "mpn": "ESP32-S3R8",
          "lcsc": "C2913194"
        }
      ]
    }
  ],
  "source": {
    "title": "ESP32-S3 Series Datasheet",
    "revision": "v2.2, 2026-03-05",
    "url": "https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf",
    "retrieved_from": null,
    "sha256": "2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f",
    "pages": 87,
    "evidence": "docs/esp32-s3_datasheet_en.pdf"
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

### @espressif/esp32::ESP32_S3_SOC

Page numbers are PDF page indices (`pdftotext -f N -l N`). In this PDF they equal the printed page numbers. The URL is the one recorded in `lib/@espressif/esp32/docs/README.md`; the PDF itself prints `https://www.espressif.com/documentation/esp32-s3_datasheet_en.pdf` (p. 7).

### @espressif/esp32::ESP32_S3R8_SOC

Page numbers are PDF page indices (`pdftotext -f N -l N`). In this PDF they equal the printed page numbers. The URL is the one recorded in `lib/@espressif/esp32/docs/README.md`; the PDF itself prints `https://www.espressif.com/documentation/esp32-s3_datasheet_en.pdf` (p. 7). This note covers what differs from the base chip. The shared electrical, RF and package data are in `ESP32_S3.md`, which cites the same source.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

### @espressif/esp32::ESP32_S3_SOC

- QFN56 7.00 × 7.00 mm body, 0.40 mm pitch, 4.00 × 4.00 mm exposed pad. Pins are numbered anticlockwise from pin 1 in the top view (p. 77).

- The datasheet gives no land-pattern dimensions. It points to a downloadable `.asc` source file instead (p. 77). ESP32-S3FH4R2 needs a larger EPAD; every other variant, including this one and ESP32-S3R8, shares the land pattern (p. 77).

- Layout rules for crystal, RF trace, decoupling and ground are in the ESP32-S3 Hardware Design Guidelines, which this package does not pin (p. 82).

### @espressif/esp32::ESP32_S3R8_SOC

- Use the same QFN56 land pattern as the base ESP32-S3; only ESP32-S3FH4R2 differs (p. 77). The library uses `qfn::ESPRESSIF_QFN56_0P4_7B` for both.

- Treat the VDD_SPI net as a supply. It powers both the in-package PSRAM and the external flash (p. 29). No decoupling value is given.

## 3. Supply current, run/active mode

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Supply current, Wi-Fi TX peak | | 340 | | mA | 802.11b 1 Mbps @ 21 dBm, 100 % duty | p. 66 |
| Supply current, Wi-Fi RX peak | | 88 / 91 | | mA | HT20 / HT40 | p. 66 |
| Supply current, Bluetooth LE TX peak | | 335 | | mA | @ 21.0 dBm | p. 67 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -50 | mV | ADC total error after calibration | Min | 22 | p. 66 |
| -40 | °C | Ambient temperature with PSRAM ECC enabled | Min | 19 | p. 13 |
| -40 | °C | Ambient temperature, ESP32-S3 | Min | 19 | p. 13 |
| -40 | °C | Ambient temperature, ESP32-S3R8 | Min | 19 | p. 13 |
| -40 to 150 | °C | Storage temperature | Limit | 7 | p. 64 |
| -40 to 150 | °C | Storage temperature | Limit | 7 | p. 64 |
| -24.00 | dBm | Bluetooth LE TX power control range | Min | 15 | p. 73 |
| -4 / -8 | LSB | ADC DNL / INL | Min | 22 | p. 66 |
| -0.3 to 3.6 | V | Input power pins (VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU, VDD_SPI as input) | Limit | 7 | p. 29, p. 64 |
| -0.3 to 3.6 | V | Input power pins (VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU, VDD_SPI as input) | Limit | 7 | p. 29, p. 64 |
| 0 | dBm | Bluetooth LE TX power control range | Typ | 15 | p. 73 |
| 0.1 × VDD | V | VOH / VOL | Max | 22 | p. 65 |
| v0.1 / v0.2 |  | Chip revision under this MPN | Typ | 22 | p. 13 |
| v0.1 / v0.2 |  | Chip revision under this MPN | Typ | 22 | p. 13 |
| 0.15 / 0.35 | mm | Terminal width b / length L | Min | 22 | p. 77 |
| 0.20 / 0.40 | mm | Terminal width b / length L | Typ | 22 | p. 77 |
| 0.25 / 0.45 | mm | Terminal width b / length L | Max | 22 | p. 77 |
| 0.25 × VDD | V | CHIP_PU release / reset voltage | Max | 22 | p. 65 |
| 0.25 × VDD | V | VIH / VIL | Max | 22 | p. 65 |
| 0.5 | A | Cumulative input current the supply can deliver | Min | 19 | p. 64 |
| 0.5 | A | Cumulative input current the supply can deliver | Min | 19 | p. 64 |
| 0.75 × VDD | V | CHIP_PU release / reset voltage | Min | 22 | p. 65 |
| 0.75 × VDD | V | VIH / VIL | Min | 22 | p. 65 |
| 0.8 × VDD | V | VOH / VOL | Min | 22 | p. 65 |
| 0.80 | mm | Package height A | Min | 22 | p. 77 |
| 0.85 | mm | Package height A | Typ | 22 | p. 77 |
| 0.90 | mm | Package height A | Max | 22 | p. 77 |
| 1.8 | V | VDD_SPI when used as an input (typ 3.3 V) | Min | 19 | p. 64 |
| 2.7 | V | PSRAM supply (3.3 V part) | Min | 22 | p. 69 |
| 3 | ms | Strapping hold after CHIP_PU high, tH | Min | 12 | p. 33 |
| 3.0 | V | VDD3P3_CPU (typ 3.3 V); ≤ 3.3 V while burning eFuses | Min | 19 | p. 64 |
| 3.0 | V | VDD3P3_RTC (typ 3.3 V); account for the RSPI drop if it feeds VDD_SPI | Min | 19 | p. 64 |
| 3.0 | V | VDDA, VDD3P3 (typ 3.3 V) | Min | 19 | p. 64 |
| 3.0 | V | VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU (typ 3.3 V) | Min | 19 | p. 64 |
| 3.3 | V | VDD_SPI voltage | Typ | 18 | p. 13 |
| 3.3 | V | VDD3P3_CPU while burning eFuses | Max | 19 | p. 64 |
| 3.3 | V | PSRAM supply (3.3 V part) | Typ | 22 | p. 69 |
| 3.6 | V | VDD3P3_CPU (typ 3.3 V); ≤ 3.3 V while burning eFuses | Max | 19 | p. 64 |
| 3.6 | V | VDD3P3_RTC (typ 3.3 V); account for the RSPI drop if it feeds VDD_SPI | Max | 19 | p. 64 |
| 3.6 | V | VDDA, VDD3P3 (typ 3.3 V) | Max | 19 | p. 64 |
| 3.6 | V | VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU (typ 3.3 V) | Max | 19 | p. 64 |
| 3.6 | V | VDD_SPI when used as an input (typ 3.3 V) | Max | 19 | p. 64 |
| 3.6 | V | PSRAM supply (3.3 V part) | Max | 22 | p. 69 |
| 3.95 | mm | Exposed pad D2 × E2 | Min | 22 | p. 77 |
| 3.95 | mm | Exposed pad D2 × E2 | Min | 22 | p. 77 |
| 4 / 8 | LSB | ADC DNL / INL | Max | 22 | p. 66 |
| 4.00 | mm | Exposed pad D2 × E2 | Typ | 22 | p. 77 |
| 4.00 | mm | Exposed pad D2 × E2 | Typ | 22 | p. 77 |
| 4.05 | mm | Exposed pad D2 × E2 | Max | 22 | p. 77 |
| 4.05 | mm | Exposed pad D2 × E2 | Max | 22 | p. 77 |
| 6.95 | mm | Package body D × E | Min | 22 | p. 77 |
| 7.00 | mm | Package body D × E | Typ | 22 | p. 77 |
| 7.05 | mm | Package body D × E | Max | 22 | p. 77 |
| 8 | MB | In-package PSRAM | Typ | 22 | p. 13 |
| 14 | Ω | VDD_SPI output, 3.3 V mode: RSPI | Typ | 18 | p. 65 |
| 14 | Ω | VDD_SPI output, 3.3 V mode: series resistance RSPI | Typ | 18 | p. 65 |
| 15/16 |  | Usable PSRAM with ECC enabled | Typ | 22 | p. 13 |
| 17.5 | MHz | Internal fast RC oscillator | Typ | 22 | p. 41 |
| 18.0 | dBm | Wi-Fi TX power, 802.11n HT40 MCS7 | Typ | 15 | p. 70 |
| 20 | mA | Default drive strength | Typ | 22 | p. 18 |
| 20.00 | dBm | Bluetooth LE TX power control range | Max | 15 | p. 73 |
| 21.0 | dBm | Wi-Fi TX power, 802.11b 1 Mbps | Typ | 15 | p. 70 |
| 40 | mA | VDD_SPI output, 1.8 V mode: current ISPI | Typ | 18 | p. 65 |
| 40 / 28 | mA | IOH / IOL | Typ | 22 | p. 65 |
| 45 | kΩ | Internal weak pull-up / pull-down | Typ | 22 | p. 65 |
| 45 |  | Programmable GPIOs | Typ | 22 | p. 4 |
| 50 | mV | ADC total error after calibration | Max | 22 | p. 66 |
| 50 | µs | CHIP_PU low time to reset, tRST | Min | 22 | p. 30 |
| 50 | µs | Rail stabilisation before CHIP_PU high, tSTBL | Min | 22 | p. 30 |
| 65 | °C | Ambient temperature, ESP32-S3R8 | Max | 19 | p. 13 |
| 80 | MHz | PSRAM clock | Min | 22 | p. 69 |
| 85 | °C | Ambient temperature with PSRAM ECC enabled | Max | 19 | p. 13 |
| 88 / 91 | mA | Supply current, Wi-Fi RX peak | Typ | 3 | p. 66 |
| 91.7 / 107.9 | mA | Modem-sleep current | Typ | 13 | p. 68 |
| 100 | kSPS | ADC sampling rate | Max | 22 | p. 66 |
| 105 | °C | Ambient temperature, ESP32-S3 | Max | 19 | p. 13 |
| 136 | kHz | Internal slow RC oscillator | Typ | 22 | p. 42 |
| 240 | MHz | CPU clock | Max | 22 | p. 3 |
| 240 + 140 | µA | Light-sleep current | Typ | 13 | p. 68 |
| 240 / 7 / 1 | µA | Light-sleep / Deep-sleep / power-off current | Typ | 13 | p. 68 |
| 335 | mA | Supply current, Bluetooth LE TX peak | Typ | 3 | p. 67 |
| 340 | mA | Supply current, Wi-Fi TX peak | Typ | 3 | p. 66 |
| 384 / 512 / 16 | KB | ROM / SRAM / RTC SRAM | Typ | 22 | p. 4 |
| 1500 | mA | Cumulative IO output current | Limit | 7 | p. 64 |
| 1500 | mA | Cumulative IO output current | Limit | 7 | p. 64 |
| ±2000 / ±1000 | V | ESD HBM / CDM | Typ | 22 | p. 69 |
| 2412 | MHz | Wi-Fi channel centre frequency | Min | 22 | p. 70 |
| 2484 | MHz | Wi-Fi channel centre frequency | Max | 22 | p. 70 |
| none |  | In-package flash | Typ | 22 | p. 13 |
| none |  | In-package flash / PSRAM | Typ | 22 | p. 13 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Input power pins (VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU, VDD_SPI as input) | -0.3 to 3.6 | V | p. 29, p. 64 |
| Cumulative IO output current | 1500 | mA | p. 64 |
| Storage temperature | -40 to 150 | °C | p. 64 |

### @espressif/esp32::ESP32_S3R8_SOC

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Input power pins (VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU, VDD_SPI as input) | -0.3 to 3.6 | V | p. 29, p. 64 |
| Cumulative IO output current | 1500 | mA | p. 64 |
| Storage temperature | -40 to 150 | °C | p. 64 |

## 8. Pinout and pin description

### @espressif/esp32::ESP32_S3_SOC

The library names follow the datasheet pin names. Pins 36 and 37 are named `SPICLK_N` and `SPICLK_P` but are GPIO48 and GPIO47. Pins 21 and 22 (`XTAL_32K_P`, `XTAL_32K_N`) are GPIO15 and GPIO16. `MTCK`, `MTDO`, `MTDI` and `MTMS` are GPIO39–GPIO42, and `U0TXD` and `U0RXD` are GPIO43 and GPIO44 (p. 21, p. 22).

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | LNA_IN | LNA_IN | Analog | RF LNA input/output (antenna port) | p. 16, p. 28 |
| 2 | VDD3P3 | VDD3P3 | Power | Analog power domain supply | p. 16, p. 29 |
| 3 | VDD3P3 | VDD3P3 | Power | Analog power domain supply | p. 16, p. 29 |
| 4 | CHIP_PU | CHIP_PU | Input (analog) | High enables the chip, low powers it down; do not leave floating | p. 16, p. 28 |
| 5 | GPIO0 | GPIO0 | I/O (RTC) | RTC_GPIO0, GPIO0, sar_i2c_scl_0; strapping (boot mode), weak pull-up at reset | p. 16, p. 21, p. 23 |
| 6 | GPIO1 | GPIO1 | I/O (RTC) | RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0, sar_i2c_sda_0 | p. 16, p. 21, p. 24 |
| 7 | GPIO2 | GPIO2 | I/O (RTC) | RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1, sar_i2c_scl_1 | p. 16, p. 21, p. 24 |
| 8 | GPIO3 | GPIO3 | I/O (RTC) | RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2, sar_i2c_sda_1; strapping (JTAG source), no pull | p. 16, p. 21, p. 24 |
| 9 | GPIO4 | GPIO4 | I/O (RTC) | RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3 | p. 16, p. 21, p. 24 |
| 10 | GPIO5 | GPIO5 | I/O (RTC) | RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4 | p. 16, p. 21, p. 24 |
| 11 | GPIO6 | GPIO6 | I/O (RTC) | RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5 | p. 16, p. 21, p. 24 |
| 12 | GPIO7 | GPIO7 | I/O (RTC) | RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6 | p. 16, p. 21, p. 24 |
| 13 | GPIO8 | GPIO8 | I/O (RTC) | RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7, SUBSPICS1 | p. 16, p. 21, p. 24 |
| 14 | GPIO9 | GPIO9 | I/O (RTC) | RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, SUBSPIHD, FSPIHD | p. 16, p. 21, p. 24 |
| 15 | GPIO10 | GPIO10 | I/O (RTC) | RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPIIO4, SUBSPICS0, FSPICS0 | p. 16, p. 21, p. 24 |
| 16 | GPIO11 | GPIO11 | I/O (RTC) | RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPIIO5, SUBSPID, FSPID | p. 16, p. 21, p. 24 |
| 17 | GPIO12 | GPIO12 | I/O (RTC) | RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPIIO6, SUBSPICLK, FSPICLK | p. 16, p. 21, p. 24 |
| 18 | GPIO13 | GPIO13 | I/O (RTC) | RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIIO7, SUBSPIQ, FSPIQ | p. 16, p. 21, p. 24 |
| 19 | GPIO14 | GPIO14 | I/O (RTC) | RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIDQS, SUBSPIWP, FSPIWP | p. 17, p. 21, p. 24 |
| 20 | VDD3P3_RTC | VDD3P3_RTC | Power | RTC and part of digital domain, RTC IO; feeds VDD_SPI through RSPI in 3.3 V mode | p. 17, p. 29, p. 34 |
| 21 | XTAL_32K_P | XTAL_32K_P | I/O (RTC) | GPIO15, RTC_GPIO15, U0RTS, ADC2_CH4; 32 kHz crystal P | p. 17, p. 21, p. 24 |
| 22 | XTAL_32K_N | XTAL_32K_N | I/O (RTC) | GPIO16, RTC_GPIO16, U0CTS, ADC2_CH5; 32 kHz crystal N | p. 17, p. 21, p. 24 |
| 23 | GPIO17 | GPIO17 | I/O (RTC) | RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6 | p. 17, p. 21, p. 24 |
| 24 | GPIO18 | GPIO18 | I/O (RTC) | RTC_GPIO18, GPIO18, U1RXD, CLK_OUT3, ADC2_CH7 | p. 17, p. 21, p. 24 |
| 25 | GPIO19 | GPIO19 | I/O (RTC) | RTC_GPIO19, GPIO19, U1RTS, CLK_OUT2, ADC2_CH8, USB_D- | p. 17, p. 21, p. 24 |
| 26 | GPIO20 | GPIO20 | I/O (RTC) | RTC_GPIO20, GPIO20, U1CTS, CLK_OUT1, ADC2_CH9, USB_D+; USB pull-up at reset | p. 17, p. 21, p. 24 |
| 27 | GPIO21 | GPIO21 | I/O (RTC) | RTC_GPIO21, GPIO21 | p. 17, p. 21, p. 23 |
| 28 | SPICS1 | SPICS1 | I/O (VDD_SPI) | GPIO26; SPICS1 = PSRAM CE# (off-package PSRAM, recommended) | p. 17, p. 21, p. 31 |
| 29 | VDD_SPI | VDD_SPI | Power (in/out) | Flash/PSRAM supply and SPI IO domain; input or output | p. 17, p. 29 |
| 30 | SPIHD | SPIHD | I/O (VDD_SPI) | GPIO27; SPIHD = HOLD# / SIO3 / DQ3 | p. 17, p. 21, p. 31 |
| 31 | SPIWP | SPIWP | I/O (VDD_SPI) | GPIO28; SPIWP = WP# / SIO2 / DQ2 | p. 17, p. 21, p. 31 |
| 32 | SPICS0 | SPICS0 | I/O (VDD_SPI) | GPIO29; SPICS0 = flash CS# | p. 17, p. 21, p. 31 |
| 33 | SPICLK | SPICLK | I/O (VDD_SPI) | GPIO30; SPICLK = CLK | p. 17, p. 21, p. 31 |
| 34 | SPIQ | SPIQ | I/O (VDD_SPI) | GPIO31; SPIQ = DO / SIO1 / DQ1 | p. 17, p. 21, p. 31 |
| 35 | SPID | SPID | I/O (VDD_SPI) | GPIO32; SPID = DI / SIO0 / DQ0 | p. 17, p. 22, p. 31 |
| 36 | SPICLK_N | SPICLK_N | I/O (VDD_SPI or VDD3P3_CPU) | GPIO48, SPICLK_N_DIFF, SUBSPICLK_N_DIFF | p. 17, p. 22 |
| 37 | SPICLK_P | SPICLK_P | I/O (VDD_SPI or VDD3P3_CPU) | GPIO47, SPICLK_P_DIFF, SUBSPICLK_P_DIFF | p. 17, p. 22 |
| 38 | GPIO33 | GPIO33 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO33, FSPIHD, SUBSPIHD, SPIIO4; Octal SPI DQ4 if 8-line memory is used | p. 17, p. 22, p. 31 |
| 39 | GPIO34 | GPIO34 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO34, FSPICS0, SUBSPICS0, SPIIO5; Octal SPI DQ5 if 8-line memory is used | p. 17, p. 22, p. 31 |
| 40 | GPIO35 | GPIO35 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO35, FSPID, SUBSPID, SPIIO6; Octal SPI DQ6 if 8-line memory is used | p. 17, p. 22, p. 31 |
| 41 | GPIO36 | GPIO36 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO36, FSPICLK, SUBSPICLK, SPIIO7; Octal SPI DQ7 if 8-line memory is used | p. 17, p. 22, p. 31 |
| 42 | GPIO37 | GPIO37 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO37, FSPIQ, SUBSPIQ, SPIDQS; Octal SPI DQS/DM if 8-line memory is used | p. 17, p. 22, p. 31 |
| 43 | GPIO38 | GPIO38 | I/O (VDD3P3_CPU) | GPIO38, FSPIWP, SUBSPIWP | p. 17, p. 22 |
| 44 | MTCK | MTCK | I/O (VDD3P3_CPU) | MTCK (JTAG), GPIO39, CLK_OUT3, SUBSPICS1 | p. 17, p. 22 |
| 45 | MTDO | MTDO | I/O (VDD3P3_CPU) | MTDO (JTAG), GPIO40, CLK_OUT2 | p. 17, p. 22 |
| 46 | VDD3P3_CPU | VDD3P3_CPU | Power | Digital power domain and digital IO | p. 17, p. 29 |
| 47 | MTDI | MTDI | I/O (VDD3P3_CPU) | MTDI (JTAG), GPIO41, CLK_OUT1 | p. 17, p. 22 |
| 48 | MTMS | MTMS | I/O (VDD3P3_CPU) | MTMS (JTAG), GPIO42 | p. 17, p. 22 |
| 49 | U0TXD | U0TXD | I/O (VDD3P3_CPU) | U0TXD, GPIO43, CLK_OUT1; weak pull-up at reset | p. 17, p. 22 |
| 50 | U0RXD | U0RXD | I/O (VDD3P3_CPU) | U0RXD, GPIO44, CLK_OUT2; weak pull-up at reset | p. 17, p. 22 |
| 51 | GPIO45 | GPIO45 | I/O (VDD3P3_CPU) | GPIO45; strapping (VDD_SPI voltage), weak pull-down at reset | p. 17, p. 22, p. 32 |
| 52 | GPIO46 | GPIO46 | I/O (VDD3P3_CPU) | GPIO46; strapping (boot mode, ROM messages), weak pull-down at reset | p. 17, p. 22, p. 32 |
| 53 | XTAL_N | XTAL_N | Analog | Main crystal / oscillator, negative | p. 17, p. 28 |
| 54 | XTAL_P | XTAL_P | Analog | Main crystal / oscillator, positive | p. 17, p. 28 |
| 55 | VDDA | VDDA | Power | Analog power domain supply | p. 17, p. 29 |
| 56 | VDDA | VDDA | Power | Analog power domain supply | p. 17, p. 29 |
| 57 | GND | GND | Power | Exposed pad, external ground connection | p. 17, p. 29 |

### @espressif/esp32::ESP32_S3R8_SOC

Same pad-out and names as ESP32-S3 (p. 15). The library makes SPICS1 and GPIO33–GPIO37 `required` here, where the base chip has them optional, so a design must net them or mark them `nc`.

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | LNA_IN | LNA_IN | Analog | RF LNA input/output (antenna port) | p. 16, p. 28 |
| 2 | VDD3P3 | VDD3P3 | Power | Analog power domain supply | p. 16, p. 29 |
| 3 | VDD3P3 | VDD3P3 | Power | Analog power domain supply | p. 16, p. 29 |
| 4 | CHIP_PU | CHIP_PU | Input (analog) | High enables the chip, low powers it down; do not leave floating | p. 16, p. 28 |
| 5 | GPIO0 | GPIO0 | I/O (RTC) | RTC_GPIO0, GPIO0, sar_i2c_scl_0; strapping (boot mode), weak pull-up at reset | p. 16, p. 21, p. 23 |
| 6 | GPIO1 | GPIO1 | I/O (RTC) | RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0, sar_i2c_sda_0 | p. 16, p. 21, p. 24 |
| 7 | GPIO2 | GPIO2 | I/O (RTC) | RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1, sar_i2c_scl_1 | p. 16, p. 21, p. 24 |
| 8 | GPIO3 | GPIO3 | I/O (RTC) | RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2, sar_i2c_sda_1; strapping (JTAG source), no pull | p. 16, p. 21, p. 24 |
| 9 | GPIO4 | GPIO4 | I/O (RTC) | RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3 | p. 16, p. 21, p. 24 |
| 10 | GPIO5 | GPIO5 | I/O (RTC) | RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4 | p. 16, p. 21, p. 24 |
| 11 | GPIO6 | GPIO6 | I/O (RTC) | RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5 | p. 16, p. 21, p. 24 |
| 12 | GPIO7 | GPIO7 | I/O (RTC) | RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6 | p. 16, p. 21, p. 24 |
| 13 | GPIO8 | GPIO8 | I/O (RTC) | RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7, SUBSPICS1 | p. 16, p. 21, p. 24 |
| 14 | GPIO9 | GPIO9 | I/O (RTC) | RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, SUBSPIHD, FSPIHD | p. 16, p. 21, p. 24 |
| 15 | GPIO10 | GPIO10 | I/O (RTC) | RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPIIO4, SUBSPICS0, FSPICS0 | p. 16, p. 21, p. 24 |
| 16 | GPIO11 | GPIO11 | I/O (RTC) | RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPIIO5, SUBSPID, FSPID | p. 16, p. 21, p. 24 |
| 17 | GPIO12 | GPIO12 | I/O (RTC) | RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPIIO6, SUBSPICLK, FSPICLK | p. 16, p. 21, p. 24 |
| 18 | GPIO13 | GPIO13 | I/O (RTC) | RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIIO7, SUBSPIQ, FSPIQ | p. 16, p. 21, p. 24 |
| 19 | GPIO14 | GPIO14 | I/O (RTC) | RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIDQS, SUBSPIWP, FSPIWP | p. 17, p. 21, p. 24 |
| 20 | VDD3P3_RTC | VDD3P3_RTC | Power | RTC and part of digital domain, RTC IO; feeds VDD_SPI through RSPI in 3.3 V mode | p. 17, p. 29, p. 34 |
| 21 | XTAL_32K_P | XTAL_32K_P | I/O (RTC) | GPIO15, RTC_GPIO15, U0RTS, ADC2_CH4; 32 kHz crystal P | p. 17, p. 21, p. 24 |
| 22 | XTAL_32K_N | XTAL_32K_N | I/O (RTC) | GPIO16, RTC_GPIO16, U0CTS, ADC2_CH5; 32 kHz crystal N | p. 17, p. 21, p. 24 |
| 23 | GPIO17 | GPIO17 | I/O (RTC) | RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6 | p. 17, p. 21, p. 24 |
| 24 | GPIO18 | GPIO18 | I/O (RTC) | RTC_GPIO18, GPIO18, U1RXD, CLK_OUT3, ADC2_CH7 | p. 17, p. 21, p. 24 |
| 25 | GPIO19 | GPIO19 | I/O (RTC) | RTC_GPIO19, GPIO19, U1RTS, CLK_OUT2, ADC2_CH8, USB_D- | p. 17, p. 21, p. 24 |
| 26 | GPIO20 | GPIO20 | I/O (RTC) | RTC_GPIO20, GPIO20, U1CTS, CLK_OUT1, ADC2_CH9, USB_D+; USB pull-up at reset | p. 17, p. 21, p. 24 |
| 27 | GPIO21 | GPIO21 | I/O (RTC) | RTC_GPIO21, GPIO21 | p. 17, p. 21, p. 23 |
| 28 | SPICS1 | SPICS1 | I/O (VDD_SPI) | GPIO26; SPICS1 = CE# of the in-package PSRAM; do not use | p. 17, p. 21, p. 31 |
| 29 | VDD_SPI | VDD_SPI | Power (in/out) | Flash/PSRAM supply and SPI IO domain; input or output | p. 17, p. 29 |
| 30 | SPIHD | SPIHD | I/O (VDD_SPI) | GPIO27; SPIHD = HOLD# / SIO3 / DQ3 | p. 17, p. 21, p. 31 |
| 31 | SPIWP | SPIWP | I/O (VDD_SPI) | GPIO28; SPIWP = WP# / SIO2 / DQ2 | p. 17, p. 21, p. 31 |
| 32 | SPICS0 | SPICS0 | I/O (VDD_SPI) | GPIO29; SPICS0 = flash CS# | p. 17, p. 21, p. 31 |
| 33 | SPICLK | SPICLK | I/O (VDD_SPI) | GPIO30; SPICLK = CLK | p. 17, p. 21, p. 31 |
| 34 | SPIQ | SPIQ | I/O (VDD_SPI) | GPIO31; SPIQ = DO / SIO1 / DQ1 | p. 17, p. 21, p. 31 |
| 35 | SPID | SPID | I/O (VDD_SPI) | GPIO32; SPID = DI / SIO0 / DQ0 | p. 17, p. 22, p. 31 |
| 36 | SPICLK_N | SPICLK_N | I/O (VDD_SPI or VDD3P3_CPU) | GPIO48, SPICLK_N_DIFF, SUBSPICLK_N_DIFF | p. 17, p. 22 |
| 37 | SPICLK_P | SPICLK_P | I/O (VDD_SPI or VDD3P3_CPU) | GPIO47, SPICLK_P_DIFF, SUBSPICLK_P_DIFF | p. 17, p. 22 |
| 38 | GPIO33 | GPIO33 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO33, FSPIHD, SUBSPIHD, SPIIO4; Octal DQ4 of the in-package PSRAM; do not use | p. 17, p. 22, p. 31 |
| 39 | GPIO34 | GPIO34 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO34, FSPICS0, SUBSPICS0, SPIIO5; Octal DQ5 of the in-package PSRAM; do not use | p. 17, p. 22, p. 31 |
| 40 | GPIO35 | GPIO35 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO35, FSPID, SUBSPID, SPIIO6; Octal DQ6 of the in-package PSRAM; do not use | p. 17, p. 22, p. 31 |
| 41 | GPIO36 | GPIO36 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO36, FSPICLK, SUBSPICLK, SPIIO7; Octal DQ7 of the in-package PSRAM; do not use | p. 17, p. 22, p. 31 |
| 42 | GPIO37 | GPIO37 | I/O (VDD_SPI or VDD3P3_CPU) | GPIO37, FSPIQ, SUBSPIQ, SPIDQS; Octal DQS/DM of the in-package PSRAM; do not use | p. 17, p. 22, p. 31 |
| 43 | GPIO38 | GPIO38 | I/O (VDD3P3_CPU) | GPIO38, FSPIWP, SUBSPIWP | p. 17, p. 22 |
| 44 | MTCK | MTCK | I/O (VDD3P3_CPU) | MTCK (JTAG), GPIO39, CLK_OUT3, SUBSPICS1 | p. 17, p. 22 |
| 45 | MTDO | MTDO | I/O (VDD3P3_CPU) | MTDO (JTAG), GPIO40, CLK_OUT2 | p. 17, p. 22 |
| 46 | VDD3P3_CPU | VDD3P3_CPU | Power | Digital power domain and digital IO | p. 17, p. 29 |
| 47 | MTDI | MTDI | I/O (VDD3P3_CPU) | MTDI (JTAG), GPIO41, CLK_OUT1 | p. 17, p. 22 |
| 48 | MTMS | MTMS | I/O (VDD3P3_CPU) | MTMS (JTAG), GPIO42 | p. 17, p. 22 |
| 49 | U0TXD | U0TXD | I/O (VDD3P3_CPU) | U0TXD, GPIO43, CLK_OUT1; weak pull-up at reset | p. 17, p. 22 |
| 50 | U0RXD | U0RXD | I/O (VDD3P3_CPU) | U0RXD, GPIO44, CLK_OUT2; weak pull-up at reset | p. 17, p. 22 |
| 51 | GPIO45 | GPIO45 | I/O (VDD3P3_CPU) | GPIO45; strapping (VDD_SPI voltage), weak pull-down at reset | p. 17, p. 22, p. 32 |
| 52 | GPIO46 | GPIO46 | I/O (VDD3P3_CPU) | GPIO46; strapping (boot mode, ROM messages), weak pull-down at reset | p. 17, p. 22, p. 32 |
| 53 | XTAL_N | XTAL_N | Analog | Main crystal / oscillator, negative | p. 17, p. 28 |
| 54 | XTAL_P | XTAL_P | Analog | Main crystal / oscillator, positive | p. 17, p. 28 |
| 55 | VDDA | VDDA | Power | Analog power domain supply | p. 17, p. 29 |
| 56 | VDDA | VDDA | Power | Analog power domain supply | p. 17, p. 29 |
| 57 | GND | GND | Power | Exposed pad, external ground connection | p. 17, p. 29 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Strapping hold after CHIP_PU high, tH | 3 | | | ms | | p. 33 |

## 13. Supply current, low-power modes

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Modem-sleep current | | 91.7 / 107.9 | | mA | 240 MHz, both cores 128-bit access; peripheral clocks off / on | p. 68 |
| Light-sleep / Deep-sleep / power-off current | | 240 / 7 / 1 | | µA | Deep-sleep: RTC memory on, RTC peripherals off | p. 68 |

### @espressif/esp32::ESP32_S3R8_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Light-sleep current | | 240 + 140 | | µA | base figure plus 8 MB 8-line PSRAM (3.3 V) | p. 68 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Wi-Fi TX power, 802.11b 1 Mbps | | 21.0 | | dBm | 0 Ω front end, 3.3 V, 25 °C | p. 70 |
| Wi-Fi TX power, 802.11n HT40 MCS7 | | 18.0 | | dBm | | p. 70 |
| Bluetooth LE TX power control range | -24.00 | 0 | 20.00 | dBm | 3 dB steps | p. 73 |

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VDD_SPI output, 3.3 V mode: series resistance RSPI | | 14 | | Ω | from VDD3P3_RTC | p. 65 |
| VDD_SPI output, 1.8 V mode: current ISPI | | 40 | | mA | flash voltage regulator | p. 65 |

### @espressif/esp32::ESP32_S3R8_SOC

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VDD_SPI voltage | | 3.3 | | V | ESP32-S3R8 | p. 13 |
| VDD_SPI output, 3.3 V mode: RSPI | | 14 | | Ω | from VDD3P3_RTC | p. 65 |

## 19. Recommended operating conditions

### @espressif/esp32::ESP32_S3_SOC

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| VDDA, VDD3P3 (typ 3.3 V) | 3.0 | 3.6 | V | p. 64 |
| VDD3P3_RTC (typ 3.3 V); account for the RSPI drop if it feeds VDD_SPI | 3.0 | 3.6 | V | p. 64 |
| VDD3P3_CPU (typ 3.3 V); ≤ 3.3 V while burning eFuses | 3.0 | 3.6 | V | p. 64 |
| VDD_SPI when used as an input (typ 3.3 V) | 1.8 | 3.6 | V | p. 64 |
| Cumulative input current the supply can deliver | 0.5 | | A | p. 64 |
| Ambient temperature, ESP32-S3 | -40 | 105 | °C | p. 13 |

### @espressif/esp32::ESP32_S3R8_SOC

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| VDDA, VDD3P3, VDD3P3_RTC, VDD3P3_CPU (typ 3.3 V) | 3.0 | 3.6 | V | p. 64 |
| VDD3P3_CPU while burning eFuses | | 3.3 | V | p. 64 |
| Cumulative input current the supply can deliver | 0.5 | | A | p. 64 |
| Ambient temperature, ESP32-S3R8 | -40 | 65 | °C | p. 13 |
| Ambient temperature with PSRAM ECC enabled | -40 | 85 | °C | p. 13 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

### @espressif/esp32::ESP32_S3_SOC

- **VDD_SPI is declared output-only.** The library declares it `required ... [power_out]`, and the source comment says "configurable input/output; default is 3.3 V output". The datasheet allows it as an input of 1.8–3.6 V (p. 29, p. 64). An agent that feeds VDD_SPI from an external rail will get a power-output pin on a supply net.

- **The main crystal frequency and its load capacitors are not given.** This datasheet states only that the crystal is required (p. 42). Do not take the 40 MHz from the module datasheet: that is another part's document.

- **Decoupling, the CHIP_PU RC delay, the RF matching network and the antenna are not specified.** All are deferred to the ESP32-S3 Hardware Design Guidelines (p. 82), which this package does not pin.

- **The land pattern cannot be checked against this PDF.** It is only in the `.asc` file (p. 77). The library EPAD for `qfn::ESPRESSIF_QFN56_0P4_7B` is nine 1.0 mm copper squares on a 1.5 mm grid (4.0 mm overall, matching D2/E2 = 4.00 mm nominal) plus sixteen 0.4 mm / 0.25 mm-drill vias, taken from the `.asc`.

- **The datasheet gives no thermal resistance and no junction-temperature limit.**

- **Chip revisions are not distinguished.** Revisions v0.1 and v0.2 ship under the same MPN (p. 13), and the library does not tell them apart. The errata and the ESP-IDF version support are in other documents (p. 14).

- **Datasheet inconsistencies:**
  - The modem-sleep note names ESP32-S3FH8 and ESP32-S3FN4R2 (p. 67), but the comparison table lists ESP32-S3FN8 and ESP32-S3FH4R2 (p. 13).
  - Bluetooth LE is "up to 20 dBm" (p. 3, p. 73), yet the current table has a "@ 21.0 dBm" row (p. 67).

- **The other memory variants are not modeled.** The library models only ESP32-S3 and ESP32-S3R8 among the bare chips. ESP32-S3FN8, ESP32-S3RH2, ESP32-S3R16V and ESP32-S3FH4R2 (p. 13) are omitted, per `docs/esp32-part-catalog.md`.

### @espressif/esp32::ESP32_S3R8_SOC

- **The datasheet does not say whether ESP32-S3R8 leaves the factory with EFUSE_VDD_SPI_FORCE / EFUSE_VDD_SPI_TIEH burnt.** VDD_SPI is listed as 3.3 V (p. 13), but the control table still lets GPIO45 choose the voltage when the force bit is 0 (p. 34). The README and the `VDD_SPI` comment state "fixed at 3.3 V"; the datasheet gives the required voltage but not the mechanism that fixes it.

- **VDD_SPI is declared output-only.** The library declares it `[power_out]`, but the datasheet allows VDD_SPI as an input (1.8–3.6 V) as well (p. 29, p. 64).

- **The required/nc choice is the library's, not the datasheet's.** The library makes SPICS1 and GPIO33–GPIO37 `required` so that a design must acknowledge them. The datasheet says only "do not use for any other purposes" (p. 31). It does not say whether the package pads may be connected to anything.

- **The in-package PSRAM part number, its current and its timing are not given** beyond the supply range and the 80 MHz clock (p. 69). The size of the ECC penalty is given only as "1/16" (p. 13).

- **The datasheet does not say whether the external flash may run in Octal mode alongside the in-package Octal PSRAM.** Table 2-14 lists the pins for each mode only (p. 31).

- **The crystal frequency, decoupling, the CHIP_PU RC delay and RF matching are not specified** (see `ESP32_S3.md`). The datasheet gives no thermal resistance.

- **ESP32-S3R8V (1.8 V, EOL) and ESP32-S3R16V are not modeled in the library** (p. 13). Do not substitute either for this part: their VDD_SPI is 1.8 V (p. 13, p. 18).

**From the part note on `@espressif/esp32::ESP32_S3_WROOM_1`, whose main source is `esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf`.**

- **Which chip is inside each part is not stated per MPN.** The block diagrams list ESP32-S3, ESP32-S3R2, ESP32-S3R8 and ESP32-S3R16V as possible chips (`esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf` page 9). The SoC datasheet lists ESP32-S3R2 as EOL, upgraded to ESP32-S3RH2 (p. 13).

## 22. Usage notes

### @espressif/esp32::ESP32_S3_SOC

The ESP32-S3 is Espressif's 2.4 GHz Wi-Fi (802.11b/g/n) + Bluetooth LE 5 SoC. It has a dual-core Xtensa LX7 at up to 240 MHz, 512 KB SRAM, 384 KB ROM and 45 programmable GPIOs, and comes in a 7 × 7 mm QFN56 (p. 3, p. 4, p. 77). This base variant has no flash or PSRAM in the package, so a board must add SPI flash on the SPI0/1 pins, which are powered from VDD_SPI. It is rated -40 to 105 °C ambient (p. 13, p. 31). The chip also needs an external main crystal (p. 42), and LNA_IN must reach an antenna through a matching network that this datasheet does not specify (p. 28, p. 70). Choose it over a module only if you will do the RF, crystal and flash design and the certification yourself. Otherwise use an ESP32-S3-WROOM-1 part (see `ESP32_S3_WROOM_1_SERIES.md`).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| CPU clock | | | 240 | MHz | Xtensa dual-core LX7 | p. 3 |
| ROM / SRAM / RTC SRAM | | 384 / 512 / 16 | | KB | | p. 4 |
| Programmable GPIOs | | 45 | | | 4 are strapping pins | p. 4 |
| In-package flash / PSRAM | | none | | | ESP32-S3 base variant | p. 13 |
| Chip revision under this MPN | | v0.1 / v0.2 | | | | p. 13 |
| Internal fast RC oscillator | | 17.5 | | MHz | "typically about", adjustable | p. 41 |
| Internal slow RC oscillator | | 136 | | kHz | "typically about", adjustable | p. 42 |
| Wi-Fi channel centre frequency | 2412 | | 2484 | MHz | | p. 70 |
| VIH / VIL | 0.75 × VDD | | 0.25 × VDD | V | VIH min / VIL max; VDD of the pin's power domain | p. 65 |
| VOH / VOL | 0.8 × VDD | | 0.1 × VDD | V | VOH min / VOL max | p. 65 |
| IOH / IOL | | 40 / 28 | | mA | VDD = 3.3 V, PAD_DRIVER = 3 | p. 65 |
| Default drive strength | | 20 | | mA | GPIO17/18: 10 mA; GPIO19/20: 40 mA | p. 18 |
| Internal weak pull-up / pull-down | | 45 | | kΩ | | p. 65 |
| CHIP_PU release / reset voltage | 0.75 × VDD | | 0.25 × VDD | V | VIH_nRST min / VIL_nRST max | p. 65 |
| Rail stabilisation before CHIP_PU high, tSTBL | 50 | | | µs | | p. 30 |
| CHIP_PU low time to reset, tRST | 50 | | | µs | | p. 30 |
| ADC DNL / INL | -4 / -8 | | 4 / 8 | LSB | 100 nF on input, 25 °C, Wi-Fi off | p. 66 |
| ADC sampling rate | | | 100 | kSPS | | p. 66 |
| ADC total error after calibration | -50 | | 50 | mV | ATTEN3, 0–2900 mV (±5 mV at ATTEN0, 0–850 mV) | p. 66 |
| ESD HBM / CDM | | ±2000 / ±1000 | | V | JS-001 / JS-002 | p. 69 |
| Package body D × E | 6.95 | 7.00 | 7.05 | mm | QFN56, 0.40 mm pitch | p. 77 |
| Exposed pad D2 × E2 | 3.95 | 4.00 | 4.05 | mm | all variants except ESP32-S3FH4R2 | p. 77 |
| Package height A | 0.80 | 0.85 | 0.90 | mm | | p. 77 |
| Terminal width b / length L | 0.15 / 0.35 | 0.20 / 0.40 | 0.25 / 0.45 | mm | | p. 77 |

**Typical application.**

- Power: VDDA (55, 56), VDD3P3 (2, 3), VDD3P3_RTC (20) and VDD3P3_CPU (46) from 3.0–3.6 V. A single supply should be able to deliver at least 500 mA (p. 64). This datasheet gives no decoupling values.

- Exposed pad 57 is the only GND pin in the pin list, so it must be soldered to ground (p. 29).

- CHIP_PU: never leave it floating (p. 28). Hold it low until all rails have been above 2.8 V for tSTBL ≥ 50 µs; pulling it low for ≥ 50 µs resets the chip (p. 30). This datasheet gives no RC values.

- Main crystal on XTAL_P/XTAL_N is mandatory: "ESP32-S3 is unable to operate without an external main crystal clock" (p. 28, p. 42).

- External flash: the base ESP32-S3 has no in-package memory (p. 13). Connect SPI flash as in Table 2-14: SPICS0 = CS#, SPICLK = CLK, SPID = DI/SIO0, SPIQ = DO/SIO1, SPIWP = WP#/SIO2, SPIHD = HOLD#/SIO3. An external PSRAM goes on SPICS1 = CE# (p. 31). Power the memory from VDD_SPI (p. 29).

- VDD_SPI voltage: by default it is 3.3 V, taken from VDD3P3_RTC through RSPI = 14 Ω. With GPIO45 high at reset (eFuse not burnt) it is 1.8 V from the flash regulator, good for 40 mA (p. 34, p. 65). In 3.3 V mode, VDD3P3_RTC must exceed VDD_flash_min + I_flash_max × RSPI (p. 65).

- Boot strapping: GPIO0 has a weak pull-up (1 = SPI boot). GPIO0 = 0 with GPIO46 = 0 selects joint download boot, over UART0 or USB (p. 32, p. 33). GPIO3 floats and needs an external level only if EFUSE_STRAP_JTAG_SEL is burnt (p. 34, p. 35). Hold the levels for tH ≥ 3 ms after CHIP_PU goes high (p. 33).

- USB: GPIO19 = USB_D-, GPIO20 = USB_D+, internal PHY (p. 24, p. 27).

- Optional 32 kHz crystal on XTAL_32K_P/XTAL_32K_N (GPIO15/GPIO16) for the RTC slow clock (p. 24, p. 42).

- RF: LNA_IN (pin 1) is the RF input/output (p. 28). The RF figures are measured with a 0 Ω front end (p. 70). The matching network and antenna are not in this datasheet.

**Pitfalls.**

- SPICS0, SPICLK, SPID, SPIQ, SPIWP and SPIHD (GPIO26–GPIO32 with SPICS1) are reserved for flash/PSRAM. The datasheet ranks them priority 4, "not recommended" as GPIO (p. 26).

- GPIO33–GPIO37 are free only if no 8-line (Octal) flash or PSRAM is attached (p. 25, p. 26).

- GPIO33–GPIO37 and GPIO47/GPIO48 are powered from VDD_SPI or VDD3P3_CPU, chosen by eFuse (p. 17, p. 18). The SPI pins (28, 30–35) always swing at VDD_SPI, so they are at 1.8 V when GPIO45 selects the 1.8 V mode (p. 17).

- If a 3.3 V flash is used, GPIO45 must read 0 at reset. A board pull-up or an external driver on GPIO45 sets VDD_SPI to 1.8 V (p. 34).

- GPIO19/GPIO20 come up as USB Serial/JTAG with the USB pull-up enabled and glitch high twice at power-up (p. 17, p. 19). GPIO1–GPIO18 show a 60 µs low-level glitch at power-up (p. 18).

- U0TXD/U0RXD carry ROM boot messages by default (p. 34).

- Do not exceed 3.3 V on VDD3P3_CPU while burning eFuses (p. 64).

- The library pin names `SPICLK_N`/`SPICLK_P` hide that they are GPIO48/GPIO47, and `XTAL_32K_P`/`XTAL_32K_N` that they are GPIO15/GPIO16 (p. 21, p. 22).

### @espressif/esp32::ESP32_S3R8_SOC

The ESP32-S3R8 is the ESP32-S3 SoC with 8 MB of Octal SPI PSRAM inside the package. It has no in-package flash, its VDD_SPI is 3.3 V, and it is rated -40 to 65 °C ambient (p. 13). With the PSRAM ECC function enabled, the ambient maximum rises to 85 °C, but only 15/16 of the PSRAM remains usable (p. 13). The PSRAM occupies SPICS1 and GPIO33–GPIO37 and shares SPICLK, SPID, SPIQ, SPIWP and SPIHD with the external flash. Those pins are not available for anything else (p. 31). The chip uses the same QFN56 land pattern as the base ESP32-S3 (p. 77). Choose it when a bare-chip design needs 8 MB of fast PSRAM and can live within 65 °C, or 85 °C with ECC. Above that, use ESP32-S3 with external memory, or a module.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| In-package PSRAM | | 8 | | MB | Octal SPI | p. 13 |
| In-package flash | | none | | | external SPI flash required | p. 13 |
| PSRAM supply (3.3 V part) | 2.7 | 3.3 | 3.6 | V | vendor data, not production-tested | p. 69 |
| PSRAM clock | 80 | | | MHz | "maximum clock frequency", listed as Min | p. 69 |
| Chip revision under this MPN | | v0.1 / v0.2 | | | | p. 13 |
| Usable PSRAM with ECC enabled | | 15/16 | | | permits 85 °C ambient | p. 13 |
| Exposed pad D2 × E2 | 3.95 | 4.00 | 4.05 | mm | same land pattern as ESP32-S3 | p. 77 |

**Typical application.**

- Everything in `ESP32_S3.md` under "Typical application" applies: supplies, CHIP_PU timing, main crystal, strapping, USB and RF (p. 28, p. 30, p. 32, p. 42, p. 64).

- External flash on SPICS0 / SPICLK / SPID / SPIQ / SPIWP / SPIHD, powered from VDD_SPI (p. 29, p. 31). VDD_SPI is 3.3 V on this chip (p. 13), so use a 3.3 V flash.

- Leave SPICS1 and GPIO33–GPIO37 unconnected on the board. Mark them `nc` in the design: the datasheet says not to use pins connected to in-package PSRAM for anything else (p. 31).

- Keep GPIO45 low at reset. With the VDD_SPI eFuse not burnt, GPIO45 = 1 selects 1.8 V (p. 34), below the 2.7 V minimum of the 3.3 V PSRAM (p. 69).

**Pitfalls.**

- The 65 °C ambient rating, 85 °C only with ECC, is well below the base ESP32-S3's 105 °C (p. 13). This is easy to miss when swapping in ESP32-S3R8 for memory.

- SPICLK, SPID, SPIQ, SPIWP and SPIHD carry PSRAM traffic as DQ0–DQ3 and CLK as well as flash traffic (p. 31). Keep stubs short. The library comments describe them only as flash pins.

- The current-consumption tables were measured on ESP32-S3 / "ESP32-S3FH8". Chips with PSRAM may draw more (p. 67), and light-sleep needs +140 µA for this PSRAM (p. 68).

- GPIO33–GPIO37 are not free GPIOs on this chip, although they are on the base ESP32-S3 (p. 26, p. 31).

**From the part note on `@espressif/esp32::ESP32_S3_WROOM_1`, whose main source is `esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf`.**

**Pitfalls.**

- IO19/IO20 come up as USB Serial/JTAG with the USB pull-up enabled and glitch high at power-up. Re-assign them in firmware before using them as GPIO (p. 17, p. 19, p. 25).
