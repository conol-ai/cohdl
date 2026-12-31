# ESP32-S3-WROOM-1 / WROOM-1U series — 2.4 GHz Wi-Fi + Bluetooth LE module, ESP32-S3, 4–16 MB flash, optional 2 MB PSRAM

```json
{
  "schema": "pdf-digest/1",
  "class": "mcu",
  "radio": true,
  "device": "@espressif/esp32::ESP32_S3_WROOM_1",
  "parts_pattern": "ESP32_S3_WROOM_1U?_[NH]\\d+(R2)?",
  "identities": [
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-N4",
      "lcsc": "C2913197"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-N8",
      "lcsc": "C2913198"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-N16",
      "lcsc": "C2913199"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-H4",
      "lcsc": null
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-N4R2",
      "lcsc": "C2913203"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-N8R2",
      "lcsc": "C2913204"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1-N16R2",
      "lcsc": "C2913205"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1U-N4",
      "lcsc": "C2980296"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1U-N8",
      "lcsc": "C2980297"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1U-N16",
      "lcsc": "C2980298"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1U-N4R2",
      "lcsc": "C3013942"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1U-N8R2",
      "lcsc": "C3013944"
    },
    {
      "mfr": "Espressif",
      "mpn": "ESP32-S3-WROOM-1U-N16R2",
      "lcsc": "C3013945"
    }
  ],
  "source": {
    "title": "ESP32-S3-WROOM-1 / ESP32-S3-WROOM-1U Datasheet",
    "revision": "v1.8, 2026-03-02",
    "url": "https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf",
    "retrieved_from": null,
    "sha256": "27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435",
    "pages": 53,
    "evidence": "docs/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf"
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

Page numbers are PDF page indices (`pdftotext -f N -l N`). In both PDFs they equal the printed page numbers. The URLs are the ones recorded in `lib/@espressif/esp32/docs/README.md`; the PDFs themselves print the shorter `https://www.espressif.com/documentation/<file>.pdf` form (p. 2, `esp32-s3_datasheet_en.pdf` page 7).

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Land pattern (both variants): 40 castellation lands, 1.5 × 0.9 mm on a 1.27 mm pitch. The left and right columns are 17.5 mm apart, and the 12 bottom lands span 13.97 mm centre to centre (p. 42, p. 45, p. 46).

- Exposed pad 41: a 3.7 × 3.7 mm array of 3 × 3 0.9 mm copper islands with vias for the thermal pad. Its centre is 7.5 mm from the left module edge and 10.29 mm from the bottom edge (p. 45, p. 46).

- WROOM-1: the 6 mm antenna area at the top of the 18 × 25.5 mm outline must stay free. Pad 1 is 7.49 mm from the top edge (p. 45). Placement and further keep-out rules are in the ESP32-S3 Hardware Design Guidelines, which this note does not pin (p. 10, p. 46).

- WROOM-1U has no antenna keep-out zone (p. 10). Pad 1 is 1.19 mm from the top edge of the 18 × 19.2 mm outline (p. 46).

- Soldering the EPAD is optional but improves heat transfer. Too much paste there lifts the module and weakens the castellated joints (p. 41).

- One reflow only: peak 235–250 °C for 30–70 s, 60–90 s above 217 °C, SAC305 solder (p. 47). Keep the module away from ultrasonic welding or cleaning, which can damage the crystal (p. 48).

## 3. Supply current, run/active mode

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Supply current, Wi-Fi TX peak | | 355 | | mA | 802.11b 1 Mbps @ 20.5 dBm, 100 % duty, 3.3 V, 25 °C | p. 28 |
| Supply current, Wi-Fi RX peak | | 95 / 97 | | mA | HT20 / HT40 | p. 28 |
| Supply current, Bluetooth LE TX peak | | 344 | | mA | @ 20.0 dBm | p. 28 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -98.2 | dBm | Wi-Fi RX sensitivity, 802.11b 1 Mbps | Typ | 22 | p. 33 |
| -40 | °C | Ambient temperature, H4 (105 °C version) | Min | 19 | p. 3, p. 27 |
| -40 | °C | Ambient temperature, N and R2 parts (85 °C version) | Min | 19 | p. 3, p. 27 |
| -40 to 105 | °C | Storage temperature | Limit | 7 | p. 27 |
| -24.0 | dBm | Bluetooth LE TX power range | Min | 15 | p. 34 |
| -0.3 | V | EN reset voltage VIL_nRST | Min | 22 | p. 28 |
| -0.3 to 3.6 | V | Supply voltage VDD33 (pad 2) | Limit | 7 | p. 27 |
| 0.1 × VDD | V | VOH / VOL | Max | 22 | p. 27 |
| 0.25 × VDD | V | EN reset voltage VIL_nRST | Max | 22 | p. 28 |
| 0.25 × VDD | V | VIH / VIL | Max | 22 | p. 27 |
| VDD + 0.3 | V | EN reset release voltage VIH_nRST | Max | 22 | p. 28 |
| 0.5 | A | Current the external supply can deliver | Min | 19 | p. 27 |
| 0.75 × VDD | V | EN reset release voltage VIH_nRST | Min | 22 | p. 28 |
| 0.75 × VDD | V | VIH / VIL | Min | 22 | p. 27 |
| 0.8 × VDD | V | VOH / VOL | Min | 22 | p. 27 |
| 1 | µA | Power-off current | Typ | 22 | p. 30 |
| 2 | MB | PSRAM (Quad SPI, in chip package) | Typ | 22 | p. 3, p. 4 |
| 3 | ms | Strapping hold time after EN high, tH | Min | 12 | p. 14 |
| 3 |  | Moisture sensitivity level | Typ | 22 | p. 47 |
| 3.0 | V | Supply voltage VDD33 (typ 3.3 V) | Min | 19 | p. 27 |
| 3.6 | V | Supply voltage VDD33 (typ 3.3 V) | Max | 19 | p. 27 |
| 4 / 8 / 16 | MB | Flash (Quad SPI) | Typ | 22 | p. 3 |
| 7 | µA | Deep-sleep current | Typ | 13 | p. 30 |
| 17.0 | dBm | Wi-Fi TX power, 802.11n HT40 MCS7 | Typ | 15 | p. 32 |
| 18.0 × 19.2 × 3.2 | mm | Module size, WROOM-1U | Typ | 22 | p. 42 |
| 18.0 × 25.5 × 3.1 | mm | Module size, WROOM-1 | Typ | 22 | p. 42 |
| 20.0 | dBm | Bluetooth LE TX power range | Max | 15 | p. 34 |
| 20.5 | dBm | Wi-Fi TX power, 802.11b 1 Mbps | Typ | 15 | p. 32 |
| 36 |  | GPIOs on pads | Typ | 22 | p. 2 |
| 40 | MHz | On-module crystal | Typ | 16 | p. 2 |
| 40 / 28 | mA | IOH (source) / IOL (sink) | Typ | 22 | p. 27 |
| < 40 °C, 90 %RH | — | Storage in sealed moisture barrier bag | Max | 19 | p. 47 |
| 45 | kΩ | Internal weak pull-up / pull-down | Typ | 22 | p. 27 |
| 50 | µs | EN low time to reset, tRST | Min | 22 | p. 16 |
| 50 | µs | Rail stabilisation before EN high, tSTBL | Min | 22 | p. 16 |
| 80 | MHz | Flash clock | Max | 22 | p. 4, p. 30 |
| 85 | °C | Ambient temperature, N and R2 parts (85 °C version) | Max | 19 | p. 3, p. 27 |
| 91.7 / 107.9 | mA | Modem-sleep current | Typ | 13 | p. 29 |
| 95 / 97 | mA | Supply current, Wi-Fi RX peak | Typ | 3 | p. 28 |
| 105 | °C | Ambient temperature, H4 (105 °C version) | Max | 19 | p. 3, p. 27 |
| 235 to 250, 30 to 70 s | °C | Reflow peak temperature (single reflow, SAC305) | Limit | 7 | p. 47 |
| 240 | µA | Light-sleep current | Typ | 13 | p. 30 |
| 240 | MHz | CPU clock | Max | 22 | p. 2 |
| 344 | mA | Supply current, Bluetooth LE TX peak | Typ | 3 | p. 28 |
| 355 | mA | Supply current, Wi-Fi TX peak | Typ | 3 | p. 28 |
| 384 / 512 / 16 | KB | ROM / SRAM / RTC SRAM | Typ | 22 | p. 2 |
| ±2000 / ±500 | V | ESD, HBM / CDM | Typ | 22 | p. 47 |
| 2412 | MHz | Wi-Fi channel centre frequency | Min | 22 | p. 32 |
| 2484 | MHz | Wi-Fi channel centre frequency | Max | 22 | p. 32 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Supply voltage VDD33 (pad 2) | -0.3 to 3.6 | V | p. 27 |
| Storage temperature | -40 to 105 | °C | p. 27 |
| Reflow peak temperature (single reflow, SAC305) | 235 to 250, 30 to 70 s | °C | p. 47 |

## 8. Pinout and pin description

The library pin `VDD` is the datasheet's `3V3`. Pads 1, 40 and 41 (EPAD) all map to the library pin `GND`.

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | GND | GND | Power | Ground | p. 11 |
| 2 | VDD | 3V3 | Power | 3.3 V supply | p. 11 |
| 3 | EN | EN | Input | High enables the chip, low powers it off; do not leave floating | p. 11 |
| 4 | IO4 | IO4 | I/O/T | RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3 | p. 11 |
| 5 | IO5 | IO5 | I/O/T | RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4 | p. 11 |
| 6 | IO6 | IO6 | I/O/T | RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5 | p. 11 |
| 7 | IO7 | IO7 | I/O/T | RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6 | p. 11 |
| 8 | IO15 | IO15 | I/O/T | RTC_GPIO15, GPIO15, U0RTS, ADC2_CH4, XTAL_32K_P | p. 11 |
| 9 | IO16 | IO16 | I/O/T | RTC_GPIO16, GPIO16, U0CTS, ADC2_CH5, XTAL_32K_N | p. 11 |
| 10 | IO17 | IO17 | I/O/T | RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6 | p. 11 |
| 11 | IO18 | IO18 | I/O/T | RTC_GPIO18, GPIO18, U1RXD, ADC2_CH7, CLK_OUT3 | p. 11 |
| 12 | IO8 | IO8 | I/O/T | RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7, SUBSPICS1 | p. 11 |
| 13 | IO19 | IO19 | I/O/T | RTC_GPIO19, GPIO19, U1RTS, ADC2_CH8, CLK_OUT2, USB_D- | p. 11 |
| 14 | IO20 | IO20 | I/O/T | RTC_GPIO20, GPIO20, U1CTS, ADC2_CH9, CLK_OUT1, USB_D+ | p. 11 |
| 15 | IO3 | IO3 | I/O/T | RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2; strapping (JTAG source) | p. 11, p. 13 |
| 16 | IO46 | IO46 | I/O/T | GPIO46; strapping (boot mode, ROM messages) | p. 11, p. 13 |
| 17 | IO9 | IO9 | I/O/T | RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, FSPIHD, SUBSPIHD | p. 11 |
| 18 | IO10 | IO10 | I/O/T | RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPICS0, FSPIIO4, SUBSPICS0 | p. 11 |
| 19 | IO11 | IO11 | I/O/T | RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPID, FSPIIO5, SUBSPID | p. 11 |
| 20 | IO12 | IO12 | I/O/T | RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPICLK, FSPIIO6, SUBSPICLK | p. 11 |
| 21 | IO13 | IO13 | I/O/T | RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIQ, FSPIIO7, SUBSPIQ | p. 11 |
| 22 | IO14 | IO14 | I/O/T | RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIWP, FSPIDQS, SUBSPIWP | p. 11 |
| 23 | IO21 | IO21 | I/O/T | RTC_GPIO21, GPIO21 | p. 11 |
| 24 | IO47 | IO47 | I/O/T | SPICLK_P_DIFF, GPIO47, SUBSPICLK_P_DIFF | p. 11 |
| 25 | IO48 | IO48 | I/O/T | SPICLK_N_DIFF, GPIO48, SUBSPICLK_N_DIFF | p. 11 |
| 26 | IO45 | IO45 | I/O/T | GPIO45; strapping (VDD_SPI voltage) | p. 11, p. 13 |
| 27 | IO0 | IO0 | I/O/T | RTC_GPIO0, GPIO0; strapping (boot mode) | p. 11, p. 13 |
| 28 | IO35 | IO35 | I/O/T | SPIIO6, GPIO35, FSPID, SUBSPID; default function set by eFuse | p. 11, p. 12 |
| 29 | IO36 | IO36 | I/O/T | SPIIO7, GPIO36, FSPICLK, SUBSPICLK; default function set by eFuse | p. 11, p. 12 |
| 30 | IO37 | IO37 | I/O/T | SPIDQS, GPIO37, FSPIQ, SUBSPIQ; default function set by eFuse | p. 11, p. 12 |
| 31 | IO38 | IO38 | I/O/T | GPIO38, FSPIWP, SUBSPIWP | p. 11 |
| 32 | IO39 | IO39 | I/O/T | MTCK, GPIO39, CLK_OUT3, SUBSPICS1 | p. 12 |
| 33 | IO40 | IO40 | I/O/T | MTDO, GPIO40, CLK_OUT2 | p. 12 |
| 34 | IO41 | IO41 | I/O/T | MTDI, GPIO41, CLK_OUT1 | p. 12 |
| 35 | IO42 | IO42 | I/O/T | MTMS, GPIO42 | p. 12 |
| 36 | RXD0 | RXD0 | I/O/T | U0RXD, GPIO44, CLK_OUT2 | p. 12 |
| 37 | TXD0 | TXD0 | I/O/T | U0TXD, GPIO43, CLK_OUT1 | p. 12 |
| 38 | IO2 | IO2 | I/O/T | RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1 | p. 12 |
| 39 | IO1 | IO1 | I/O/T | RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0 | p. 12 |
| 40 | GND | GND | Power | Ground | p. 12 |
| 41 | GND | EPAD | Power | Ground (exposed pad, 3 × 3 copper islands) | p. 12 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Strapping hold time after EN high, tH | 3 | | | ms | setup time tSU = 0 ms min | p. 14 |

## 13. Supply current, low-power modes

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Modem-sleep current | | 91.7 / 107.9 | | mA | 240 MHz, both cores 128-bit access; peripheral clocks off / on | p. 29 |
| Light-sleep current | | 240 | | µA | add 40 µA for 2 MB 4-line PSRAM (R2) | p. 30 |
| Deep-sleep current | | 7 | | µA | RTC memory on, RTC peripherals off | p. 30 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Wi-Fi TX power, 802.11b 1 Mbps | | 20.5 | | dBm | spectral mask and EVM met | p. 32 |
| Wi-Fi TX power, 802.11n HT40 MCS7 | | 17.0 | | dBm | spectral mask and EVM met | p. 32 |
| Bluetooth LE TX power range | -24.0 | | 20.0 | dBm | | p. 34 |

## 16. Crystal and load capacitance

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| On-module crystal | | 40 | | MHz | | p. 2 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VDD33 (typ 3.3 V) | 3.0 | 3.6 | V | p. 27 |
| Current the external supply can deliver | 0.5 | | A | p. 27 |
| Ambient temperature, N and R2 parts (85 °C version) | -40 | 85 | °C | p. 3, p. 27 |
| Ambient temperature, H4 (105 °C version) | -40 | 105 | °C | p. 3, p. 27 |
| Storage in sealed moisture barrier bag | | < 40 °C, 90 %RH | — | p. 47 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **R8 / R16VA modules are not modeled.** The datasheet lists WROOM-1(U)-N4R8, -N8R8, -N16R8 and -N16R16VA (p. 3). The library leaves them out (`docs/esp32-part-catalog.md`: "memory variant changes pin availability or I/O voltage"). Because `ESP32_S3_WROOM_1` declares IO35–IO37 as optional free GPIOs, an R8 MPN must not be added to this device.

- **ESP32-S3-WROOM-1U-H4 is missing.** The datasheet lists it with -40 to 105 °C (p. 3), but the library has no part for it. The package's frozen product-selector catalog does not list it either, not even among the omitted MPNs.

- **H4 has no LCSC number.** ESP32-S3-WROOM-1-H4 is the only part here that `lcsc_map.json` does not map. The other twelve map to the C numbers in Identity.

- **The WROOM-1U footprint has no thermal vias.** Figure 11-2 draws the "via for thermal pad" ring in the WROOM-1U EPAD the same way Figure 11-1 does for WROOM-1 (p. 45, p. 46). `FP_ESP32_S3_WROOM_1` has the twelve vias, but `FP_ESP32_S3_WROOM_1U` (generated from Espressif's KiCad library) has only the nine 0.9 mm islands. The 0.5 mm via lands and 0.25 mm drills in `FP_ESP32_S3_WROOM_1` come from the CAD file, not from the datasheet.

- **The datasheet does not require pad 41.** The library declares EPAD as part of the required `GND` pin, while the datasheet calls soldering it optional (p. 41). The library choice is the safe one; it is not a datasheet requirement.

- **The library comment omits the EN capacitor.** `wroom_s3.cohdl` says a design "needs only power, EN pull-up, and decoupling". The datasheet asks for an RC delay on EN, not a bare pull-up (p. 41).

- **The decoupling values come from a figure, not a stated rule.** 22 µF + 0.1 µF are the values shown in Figure 9-1 (p. 41). R1/C2 on EN, C5/C6 on USB and the antenna matching parts are "TBD" there (p. 39, p. 41).

- **Not in these two PDFs:** antenna keep-out size beyond the 6 mm antenna area, ground-plane rules, the board-edge position of the antenna, and RF layout. They are in the ESP32-S3 Hardware Design Guidelines, which the library does not pin (p. 10, p. 46).

- **Which chip is inside each part is not stated per MPN.** The block diagrams list ESP32-S3, ESP32-S3R2, ESP32-S3R8 and ESP32-S3R16V as possible chips (p. 9). The SoC datasheet lists ESP32-S3R2 as EOL, upgraded to ESP32-S3RH2 (`esp32-s3_datasheet_en.pdf` page 13).

- **The module datasheet gives no thermal resistance, no junction-temperature limit and no per-pin current limit.**

- **The datasheet contradicts itself on a part name.** Figure 9-1 still names "ESP32-S3-WROOM-1-N16R16V" (p. 41), although v1.5 renamed that part N16R16VA (p. 51).

- **ESP32-S3-MINI-1 / MINI-1U are not covered.** ESP32-S3-MINI-1-N8 (C2913206) and ESP32-S3-MINI-1U-N8 (C2980299) are also LCSC-mapped S3 modules in this package (`DEV_ESP32_S3_MINI_1`). The package does not ship their datasheet, so this note does not cover them.

## 22. Usage notes

ESP32-S3-WROOM-1 and ESP32-S3-WROOM-1U are 41-pad Wi-Fi (802.11b/g/n) + Bluetooth LE 5 modules built on the ESP32-S3 SoC (dual-core Xtensa LX7, up to 240 MHz). Each carries a 40 MHz crystal, Quad SPI flash and RF matching (p. 2, p. 9). WROOM-1 has a PCB antenna and is 18.0 × 25.5 × 3.1 mm; WROOM-1U has an external-antenna connector and is 18.0 × 19.2 × 3.2 mm. Both share one pinout (p. 3, p. 10). In the library one device, `ESP32_S3_WROOM_1`, serves 13 parts: seven WROOM-1 (N4, N8, N16, H4, N4R2, N8R2, N16R2) and six WROOM-1U (the same without H4). WROOM-1 parts use `FP_ESP32_S3_WROOM_1` and WROOM-1U parts `FP_ESP32_S3_WROOM_1U`. Nn = n MB Quad SPI flash, R2 = 2 MB Quad SPI PSRAM in the chip package, and H4 = 4 MB flash with a -40 to 105 °C rating (p. 3). Choose it when you want a certified radio with flash on board and need only a 3.3 V supply, EN and decoupling. Do not use this device for the R8 / R16VA modules: their Octal PSRAM takes IO35–IO37, which this device offers as free GPIOs (p. 12).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| CPU clock | | | 240 | MHz | Xtensa dual-core 32-bit LX7 | p. 2 |
| ROM / SRAM / RTC SRAM | | 384 / 512 / 16 | | KB | | p. 2 |
| Flash (Quad SPI) | | 4 / 8 / 16 | | MB | N4, H4 / N8 / N16 suffix | p. 3 |
| PSRAM (Quad SPI, in chip package) | | 2 | | MB | R2 suffix only; none on N and H4 parts | p. 3, p. 4 |
| Flash clock | | | 80 | MHz | default; 120 MHz only on request | p. 4, p. 30 |
| GPIOs on pads | | 36 | | | of which 4 are strapping pins | p. 2 |
| Wi-Fi channel centre frequency | 2412 | | 2484 | MHz | | p. 32 |
| Wi-Fi RX sensitivity, 802.11b 1 Mbps | | -98.2 | | dBm | PER 8 % | p. 33 |
| Power-off current | | 1 | | µA | EN low | p. 30 |
| VIH / VIL | 0.75 × VDD | | 0.25 × VDD | V | VIH min / VIL max; 3.3 V, 25 °C | p. 27 |
| VOH / VOL | 0.8 × VDD | | 0.1 × VDD | V | VOH min / VOL max, high-impedance load | p. 27 |
| IOH (source) / IOL (sink) | | 40 / 28 | | mA | VDD = 3.3 V, PAD_DRIVER = 3 | p. 27 |
| Internal weak pull-up / pull-down | | 45 | | kΩ | | p. 27 |
| EN reset release voltage VIH_nRST | 0.75 × VDD | | VDD + 0.3 | V | | p. 28 |
| EN reset voltage VIL_nRST | -0.3 | | 0.25 × VDD | V | | p. 28 |
| Rail stabilisation before EN high, tSTBL | 50 | | | µs | | p. 16 |
| EN low time to reset, tRST | 50 | | | µs | | p. 16 |
| ESD, HBM / CDM | | ±2000 / ±500 | | V | | p. 47 |
| Moisture sensitivity level | | 3 | | | solder within 168 h of opening at 25 ± 5 °C, 60 %RH | p. 47 |
| Module size, WROOM-1 | | 18.0 × 25.5 × 3.1 | | mm | ±0.2 (L, W), ±0.15 (H) | p. 42 |
| Module size, WROOM-1U | | 18.0 × 19.2 × 3.2 | | mm | ±0.2 (L, W), ±0.15 (H) | p. 42 |

**Typical application.**

- Supply: 3.0–3.6 V on pad 2 from a source that can deliver at least 0.5 A (p. 27). The reference circuit puts 22 µF and 0.1 µF on 3V3 (C1, C3 in Figure 9-1) (p. 41).

- EN: never leave it floating (p. 11). Add an RC delay, usually R = 10 kΩ to 3V3 and C = 1 µF to GND, adjusted to the supply's power-up timing. EN must stay low until the rails have been stable for tSTBL ≥ 50 µs (p. 16, p. 41). The reference circuit adds a reset button through 0 Ω with 0.1 µF (SW1, R7, C8) (p. 41).

- Boot mode: IO0 has a weak pull-up (1 = SPI boot) and IO46 a weak pull-down. IO0 = 0 with IO46 = 0 enters joint download boot (UART0 or USB) (p. 13, p. 14). A button or jumper from IO0 to GND is the reference "Boot Option" (p. 41).

- IO45 selects the VDD_SPI voltage when the eFuse is not burnt: 0 (default, weak pull-down) gives 3.3 V and 1 gives 1.8 V (p. 13, p. 15). On N and H4 parts (no PSRAM), make sure the external circuit does not pull IO45 high at power-up. On R2 parts the VDD_SPI voltage is fixed by eFuse (p. 39).

- IO3 has no internal pull. It selects the JTAG source only when EFUSE_STRAP_JTAG_SEL is burnt, and then the external circuit must drive it (p. 15, p. 16).

- Strapping levels must be held for tH ≥ 3 ms after EN goes high (p. 14).

- USB: IO19 = USB_D- and IO20 = USB_D+ (p. 11). The reference circuit connects them through 0 Ω resistors, with footprints for capacitors to GND whose values are TBD (R4, R6, C5, C6) (p. 41).

- Optional 32.768 kHz crystal on IO15 (XTAL_32K_P) and IO16 (XTAL_32K_N), shown not fitted with 12 pF load capacitors and ESR ≤ 70 kΩ (p. 11, p. 41).

- Debug: UART0 on TXD0/RXD0 (pads 37/36) and pad JTAG on IO39–IO42 (MTCK, MTDO, MTDI, MTMS) (p. 12, p. 41).

- WROOM-1U needs an external 2.4 GHz, 50 Ω antenna with a first-generation (U.FL / MHF I / AMC compatible) plug, gain ≤ 2.33 dBi to stay inside the certification. The module ships without one (p. 43, p. 44).

**Pitfalls.**

- IO35, IO36 and IO37 (pads 28–30) are free only because no library part has Octal PSRAM. On R8 / R16VA modules they belong to the PSRAM (p. 12), and those modules are rated -40 to 65 °C (p. 3). Do not add an R8 or R16VA MPN to this device.

- On ESP32-S3-WROOM-1(U)-N16R16VA, IO47/IO48 run at 1.8 V (p. 4, p. 12). No library part is that variant, but do not assume otherwise if one is added.

- IO0, IO3, IO45 and IO46 are strapping pins: nothing on the board may override their levels during reset (p. 13).

- TXD0/RXD0 print ROM messages by default (p. 15). A device on UART0 sees boot traffic.

- R2 parts may draw more current than the modem-sleep and low-power tables show, which were measured without PSRAM; add about 40 µA in light-sleep (p. 29, p. 30).

- The H4 part is rated to 105 °C ambient, but Espressif asks customers to contact them about it (p. 3, p. 4). Check it can be bought before you design it in.

- The library pin name is `VDD`; the datasheet calls pad 2 `3V3` (p. 11).
