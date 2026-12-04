# Air780E — LTE Cat.1 module (China bands), LGA-109, 15.8 × 17.7 × 2.3 mm

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "cellular::AIR780E",
  "parts": [
    "cellular::CELL_AIR780E"
  ],
  "identities": [
    {
      "mfr": "Luat (Hezhou)",
      "mpn": "Air780E",
      "lcsc": "C5246451"
    }
  ],
  "source": {
    "title": "合宙 Air780E 硬件手册 (Air780E hardware manual)",
    "revision": "V1.0 (no date printed)",
    "url": "https://docs.openluat.com/air780e/hardware/design/",
    "retrieved_from": null,
    "sha256": "d792cb1b1e380a7cac2fd3e4d1d361b1b5b2fcd356d7ca33cb19188acb6f15e9",
    "pages": 22,
    "evidence": "docs/air780e-hw.pdf"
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

Page numbers are physical PDF pages. In `hw` they equal the printed "第 N 页，共 22 页" (page N of 22). `gpio` has two pages and no printed numbers. `decal` is a ZIP of PADS files, cited as "`Air780E_AT_PADS_Decal_V20241030.zip` page 1" for the whole archive; its coordinates are PADS basic units (1.5 × 10⁶ per mm) in PADS's +y-up frame. The manuals are in Chinese; the English here is a translation. The URLs are the ones in `lib/cellular/docs/README.md`; they are documentation pages, not direct PDF links. The manual's own pointer for the footprint library is `https://docs.openluat.com/air780e/product/` (p. 20).

**The pinned manual is short on electrical data.** It gives the supply range, a few pin limits and the land drawing. It sends the reader to web pages for the reference design, power-on circuit, supply design, UART, SIM and antenna guidance (p. 15, p. 19); none of those pages is in the repository.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

Recommended PCB footprint (p. 20, top view, mm), confirmed by the PADS decal:

- Outline 15.80 × 17.70 mm, chamfered at the top-left (pin-1) corner.

- Perimeter: 13 pads per long side (pads 1–13, 23–35), 1.30 × 0.60 mm on a 1.10 mm pitch, first pad centre 2.25 mm from the short edge; 11 pads per short side (95, 14–22, 96 at the bottom; 98, 44–36, 97 at the top), 0.60 × 1.30 mm on a 1.10 mm pitch, outermost centres 2.40 mm from the long edges (p. 20; `Air780E_AT_PADS_Decal_V20241030.zip` page 1).

- Second ring: columns of 1.00 × 0.70 mm pads at x = ±5.0 mm on a 1.20 mm pitch (99, 45–53, 100 on the left; 104, 67–59, 103 on the right, top to bottom). Rows of 0.70 × 1.00 mm pads at y = ±5.95 mm: the top row (106, 72–68, 105) at x = −3.6 to +3.6 mm, the bottom row (101, 54–58, 102) at x = −3.5 to +3.5 mm (p. 20; `Air780E_AT_PADS_Decal_V20241030.zip` page 1).

- Third ring: columns of 1.00 × 0.70 mm pads at x = ±3.2 mm (73–80 on the left, 88–81 on the right, top to bottom); a row of three 0.70 × 1.00 mm pads (107, 108, 109) at y = 4.15 mm below centre (p. 20; `Air780E_AT_PADS_Decal_V20241030.zip` page 1).

- Centre: six 1.30 mm **square** ground pads (89–94) on a 1.80 mm grid (p. 20; decal shape `S`, page 1).

- Keep other components at least 3 mm from the module (p. 20).

- Stencil thickness on the module pads: 0.2 mm (p. 21).

- Moisture: if the bag has been open longer than 72 h, or the humidity card shows > 10 %, bake at 125 ± 5 °C for 48 h with the packaging removed (p. 21).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -100 | dBm | RX sensitivity, TDD B34/B38/B39/B40/B41 | Typ | 22 | p. 6 |
| -99 | dBm | RX sensitivity, FDD B1/B3/B5/B8 | Typ | 22 | p. 6 |
| -40 | °C | Temperature ("industrial grade"; not labelled operating or storage) | Min | 19 | p. 5 |
| 0.47 | mA | Average current, low-power mode | Typ | 13 | p. 5, p. 8 |
| 1.1 | V | ADC input range | Max | 22 | p. 17, p. 18 |
| must not exceed 1.1 | V | ADC0, ADC1 input | Limit | 7 | p. 17, p. 18 |
| 1.5 | s | PWRKEY low time to power on | Typ | 22 | p. 14 |
| 1.8 | V | I/O level, PIN100 open | Max | 19 | p. 14 |
| 1.8 | V | I/O level, PIN100 open | Min | 19 | p. 14 |
| 2.3 | mm | Module height | Typ | 22 | p. 7 |
| 3 | mA | RefVolt (PIN99) output current | Max | 11 | p. 14 |
| 3 | µA | Average current, PSM+ (flight) | Typ | 22 | p. 5, p. 8 |
| must not exceed 3 | mA | RefVolt load | Limit | 7 | p. 14 |
| 3.3 | V | I/O level, PIN100 to GND | Max | 19 | p. 14 |
| 3.3 | V | I/O level, PIN100 to GND | Min | 19 | p. 14 |
| 3.3 | V | VBAT | Min | 19 | p. 5, p. 14 |
| 3.3 | V | VBAT supply | Min | 22 | p. 5, p. 14 |
| 3.8 | V | VBAT supply | Typ | 22 | p. 5, p. 14 |
| 4.3 | V | VBAT | Max | 19 | p. 5, p. 14 |
| 4.3 | V | VBAT supply | Max | 22 | p. 5, p. 14 |
| 4.7 | mA | Average current, normal mode | Typ | 22 | p. 5, p. 8 |
| 5 MB / 2 MB SRAM | — | Flash / RAM (LuatOS) | Typ | 22 | p. 10 |
| 10 / 5 | Mbps | Peak data rate down / up | Typ | 22 | p. 5 |
| 15.80 × 17.70 | mm | Module outline | Typ | 22 | p. 20 |
| 23 | dBm | Max TX power, FDD | Typ | 15 | p. 6 |
| 23 | dBm | Max TX power, TDD | Typ | 15 | p. 6 |
| 30 | mA | VDD_EXT output current | Max | 11 | p. 14 |
| must not exceed 30 | mA | VDD_EXT load | Limit | 7 | p. 14 |
| < 40 °C, < 90 %RH, 12 months | — | Sealed-bag storage: temperature / humidity / time | Max | 19 | p. 21 |
| 72 | h | Floor life after opening: < 30 °C and < 60 %RH, place within | Max | 19 | p. 21 |
| +85 | °C | Temperature ("industrial grade"; not labelled operating or storage) | Max | 19 | p. 5 |
| 400 | ms | STATUS goes high after power-on | Typ | 22 | p. 14 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The pinned sources give no absolute maximum ratings. The only hard limits stated are below.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| ADC0, ADC1 input | must not exceed 1.1 | V | p. 17, p. 18 |
| VDD_EXT load | must not exceed 30 | mA | p. 14 |
| RefVolt load | must not exceed 3 | mA | p. 14 |

## 8. Pinout and pin description

The library mostly uses the AT names; LuatOS names are given after the slash. Pads marked "AT: float" are left unconnected in AT use (p. 14).

| Pad | Library pin | Datasheet name (AT / LuatOS) | Direction | Function | Page |
|---|---|---|---|---|---|
| 1, 10, 27, 34, 36, 37, 40, 41, 45, 46, 47, 48, 70, 71, 72, 73, 88, 89, 90, 91, 92, 93, 94, 95 | GND | GND | ground | System ground (24 pads; 89–94 are the centre thermal pads) | p. 13, p. 14 |
| 2, 3, 4, 5, 6, 8, 44, 68, 69, 74, 75, 76, 77, 83, 84, 85, 86, 87, 97, 98, 103, 104, 105, 108, 109 | NC | 悬空 (float) | — | Leave floating, do not connect (both AT and LuatOS) | p. 14, p. 18 |
| 7 | PWRKEY | PWRKEY | input | Power-on key: pull low 1.5 s to power on; bring out a test point | p. 14, p. 17 |
| 9 | ADC0 | ADC0 (AT: float) | input | 12-bit ADC, input must not exceed 1.1 V | p. 14, p. 17 |
| 11 | USIM_DAT | USIM_DAT | bidirectional | SIM1 data; SIM1 adapts to 1.8 V / 3.3 V cards | p. 14 |
| 12 | USIM_RST | USIM_RST | output | SIM1 reset | p. 14 |
| 13 | USIM_CLK | USIM_CLK | output | SIM1 clock | p. 14 |
| 14 | USIM_VDD | USIM_VDD | power out | SIM1 supply | p. 14 |
| 15 | RESET_N | RESET_N | input | Forced shutdown, active low; cannot reboot, power on again with PWRKEY | p. 14, p. 17 |
| 16 | NET_STATUS | NET_STATUS / GPIO27 | output | Network status LED control; LuatOS GPIO27 (AON) | p. 14, p. 17 |
| 17 | MAIN_RXD | MAIN_RXD / GPIO18 | input | UART1 (AT port) RX | p. 14, p. 17 |
| 18 | MAIN_TXD | MAIN_TXD / GPIO19 | output | UART1 (AT port) TX | p. 14, p. 17 |
| 19 | MAIN_DTR | MAIN_DTR / GPIO22 | bidirectional | UART1 DTR; LuatOS AON GPIO or interrupt input; float if unused | p. 14, p. 17 |
| 20 | MAIN_RI | MAIN_RI / GPIO24 | bidirectional | UART1 RI; LuatOS AON GPIO; float if unused | p. 14, p. 17 |
| 21 | MAIN_DCD | MAIN_DCD / GPIO2 | bidirectional | UART1 DCD; float if unused | p. 14, p. 17 |
| 22 | MAIN_CTS | MAIN_CTS / GPIO16 | bidirectional | UART1 CTS; float if unused | p. 14, p. 17 |
| 23 | MAIN_RTS | MAIN_RTS / GPIO17 | bidirectional | UART1 RTS; float if unused | p. 14, p. 17 |
| 24 | VDD_EXT | VDD_EXT | power out | 1.8 V (PIN100 open) or 3.3 V (PIN100 to GND); ≤ 30 mA; only valid in normal mode | p. 14, p. 17 |
| 25 | STATUS | STATUS / GPIO26 | output | High 400 ms after power-on; run status; LuatOS AON GPIO | p. 14, p. 17 |
| 26 | PWM0 | PWM0 (AT: float) | output | PWM0; GPIO table: I2S_MCLK, alt I2S0_MCLK / GPIO19 / PWM0 | p. 17, `Air780E_GPIO_table.pdf` page 1 |
| 28 | AUX_RXD | AUX_RXD (AT: float) | input | UART2 RX; same signal as pad 51, use only one | p. 17 |
| 29 | AUX_TXD | AUX_TXD (AT: float) | output | UART2 TX; same signal as pad 53, use only one | p. 17 |
| 30 | GPIO29 | GPIO29 (AT: float) | bidirectional | GPIO29 / PWM1; GPIO table: I2S_BCK | p. 17, `Air780E_GPIO_table.pdf` page 1 |
| 31 | GPIO30 | GPIO30 (AT: float) | bidirectional | GPIO30 / PWM2; GPIO table: I2S_LRCK | p. 17, `Air780E_GPIO_table.pdf` page 1 |
| 32 | GPIO31 | GPIO31 (AT: float) | bidirectional | GPIO31; GPIO table: I2S_DIN | p. 17, `Air780E_GPIO_table.pdf` page 1 |
| 33 | PWM4 | PWM4 (AT: float) | output | PWM4; GPIO table: I2S_DOUT, alt GPIO18 | p. 17, `Air780E_GPIO_table.pdf` page 1 |
| 35 | LTE_ANT | LTE_ANT | RF | 4G antenna | p. 14, p. 17 |
| 38 | DBG_RXD | DBG_RXD | input | Debug UART (trace) RX; bring out a test point | p. 14, p. 17 |
| 39 | DBG_TXD | DBG_TXD | output | Debug UART (trace) TX; bring out a test point | p. 14, p. 17 |
| 42, 43 | VBAT | VBAT | power in | Module supply, 3.3–4.3 V | p. 14, p. 17 |
| 49 | GPIO1 | GPIO1 (AT: float) | bidirectional | GPIO1; GPIO table: LCD_RST | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 50 | SPI_MOSI | SPI_MOSI / GPIO9 (AT: float) | bidirectional | SPI MOSI | p. 18 |
| 51 | SPI_MISO | SPI_MISO / GPIO10 (AT: float) | bidirectional | SPI MISO; same signal as pad 28 | p. 18 |
| 52 | SPI_CS | SPI_CS / GPIO8 (AT: float) | bidirectional | SPI chip select | p. 18 |
| 53 | SPI_CLK | SPI_CLK / GPIO11 (AT: float) | bidirectional | SPI clock; same signal as pad 29 | p. 18 |
| 54 | GPIO3 | GPIO3 (AT: float) | bidirectional | GPIO3; GPIO table: CAM_MCLK | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 55 | GPIO6 | GPIO6 (AT: float) | bidirectional | GPIO6; internally joined to SIM2 with a pull-up (GPIO table note 16) | p. 18, `Air780E_GPIO_table.pdf` page 2 |
| 56 | GPIO7 | GPIO7 (AT: float) | bidirectional | GPIO7; GPIO table: CAM_SPI_D1 | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 57 | GPIO13 | GPIO13 (AT: float) | bidirectional | GPIO13; GPIO table: CAM_I2C_SCL | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 58 | GPIO12 | GPIO12 (AT: float) | bidirectional | GPIO12; GPIO table: CAM_I2C_SDA | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 59 | USB_DP | USB_DP | bidirectional | USB D+; bring out a test point | p. 14, p. 18 |
| 60 | USB_DM | USB_DM | bidirectional | USB D− | p. 14, p. 18 |
| 61 | VBUS | VBUS | input | USB VBUS; GPIO table: WAKEUP1 interrupt | p. 14, `Air780E_GPIO_table.pdf` page 1 |
| 62 | USIM2_CLK | USIM2_CLK | output | SIM2 clock | p. 14, p. 18 |
| 63 | USIM2_RST | USIM2_RST | output | SIM2 reset | p. 14, p. 18 |
| 64 | USIM2_DAT | USIM2_DAT | bidirectional | SIM2 data; SIM2 level follows PIN100, not adaptive | p. 14, p. 18 |
| 65 | USIM2_VDD | USIM2_VDD | power out | SIM2 supply | p. 14, p. 18 |
| 66 | I2C_SDA | I2C_SDA / GPIO15 (AT: float) | bidirectional | I2C data | p. 18 |
| 67 | I2C_SCL | I2C_SCL / GPIO14 (AT: float) | bidirectional | I2C clock | p. 18 |
| 78 | GPIO28 | GPIO28 (AT: float) | bidirectional | GPIO28, AON; GPIO table: LCD_TE | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 79 | USIM_DET | USIM_DET / WAKEUP2 | input | SIM card detect, interrupt on either edge, normally high; interrupt input only | p. 14, p. 18 |
| 80 | GPIO4 | GPIO4 (AT: float) | bidirectional | GPIO4; internally joined to SIM2 with a pull-up (note 16) | p. 18, `Air780E_GPIO_table.pdf` page 2 |
| 81 | GPIO5 | GPIO5 (AT: float) | bidirectional | GPIO5; internally joined to SIM2 with a pull-up (note 16) | p. 18, `Air780E_GPIO_table.pdf` page 2 |
| 82 | USB_BOOT | USB_BOOT | input | Short to VDD_EXT for USB firmware download; bring out a test point | p. 14, p. 18 |
| 96 | ADC1 | ADC1 (AT: float) | input | 12-bit ADC, input must not exceed 1.1 V | p. 18 |
| 99 | RefVolt | RefVolt / GPIO23 | power out | Always-high reference in every mode; ≤ 3 mA; reference only, not a supply | p. 14, p. 18 |
| 100 | IO_Volt_Set | IO_Volt_Set | input | Open = 1.8 V, GND = 3.3 V for VDD_EXT and all I/O including UART | p. 14, p. 18 |
| 101 | WAKEUP0 | WAKEUP0 (AT: float) | input | Wake-up interrupt input only; fixed 1.8 V level | p. 18, `Air780E_GPIO_table.pdf` page 1 |
| 102 | GPIO20 | GPIO20 (AT: float) | bidirectional | GPIO20, AON or interrupt input | p. 18 |
| 106 | GPIO25 | GPIO25 (AT: float) | bidirectional | GPIO25, AON | p. 18 |
| 107 | GPIO21 | GPIO21 (AT: float) | bidirectional | GPIO21, AON or interrupt input | p. 18 |

Pin view (p. 13 AT, p. 16 LuatOS; "管脚透视图", seen from the top through the module): pin 1 at the top-left next to the chamfered corner; pins 1–13 down the left side, 14–22 along the bottom left to right (95 at the bottom-left corner, 96 at the bottom-right), 23–35 up the right side (35 = LTE_ANT at the top-right), 36–44 along the top right to left (97 top-right, 98 top-left). **In cellular ≤0.1.x the library footprint is the mirror image of this; fixed in cellular 0.2.0 (PR #88). See "Not established".** The pad-to-pin assignments in the device agree with pp. 13–18.

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VDD_EXT output current | — | — | 30 | mA | normal mode only | p. 14 |
| RefVolt (PIN99) output current | — | — | 3 | mA | reference only | p. 14 |

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Average current, low-power mode | — | 0.47 | — | mA | same test | p. 5, p. 8 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Max TX power, TDD | — | 23 | — | dBm | Class 3, +1/−3 dB | p. 6 |
| Max TX power, FDD | — | 23 | — | dBm | Class 3, ±2 dB | p. 6 |

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| VBAT | 3.3 | 4.3 | V | p. 5, p. 14 |
| Temperature ("industrial grade"; not labelled operating or storage) | -40 | +85 | °C | p. 5 |
| I/O level, PIN100 open | 1.8 | 1.8 | V | p. 14 |
| I/O level, PIN100 to GND | 3.3 | 3.3 | V | p. 14 |
| Sealed-bag storage: temperature / humidity / time | — | < 40 °C, < 90 %RH, 12 months | — | p. 21 |
| Floor life after opening: < 30 °C and < 60 %RH, place within | — | 72 | h | p. 21 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **cellular ≤0.1.x: the library land is mirrored (most serious); fixed in cellular 0.2.0 (PR #88).** In ≤0.1.x, `FP_Luat_AIR780E_LGA109_177x158mm` copies all 109 PADS decal coordinates unchanged (checked pad by pad: decal x, y ÷ 1.5 × 10⁶ equals the library x, y for every pad). The decal is in PADS's +y-up frame: pin 1 at (−7.25, +6.6) mm next to the outline chamfer at the +y, −x corner. CoHDL's footprint frame is +y down (`docs/kicad_pcb.md`, "Coordinate frame and placement"). So the library puts pin 1 at the lower-left, numbers the pins clockwise seen from the top, puts 107–109 and the ±3.5 mm inner row in the top half, and puts 99 at the bottom of the left inner column. The manual's pin view (p. 13, p. 16) and its recommended footprint (p. 20, "正视图", top view) both show pin 1 at the top-left by the chamfer, counter-clockwise numbering, 107–109 and the ±3.5 mm row in the bottom half, and 99 at the top of the left inner column. Negating every library y coordinate would match p. 20. `CELL_AIR780EG` uses the same footprint and so has the same fault. No example in the repository uses either part. cellular 0.2.0 regenerates every pad from the decal with y negated.

- **cellular ≤0.1.x: pad shapes differ from the decal and from p. 20; fixed in cellular 0.2.0 (PR #88), which uses the decal's top-copper stacks:**
  - Pads 89–94: ≤0.1.x uses 1.3 mm circles and its comment reads the decal's `S` as round; in PADS `S` is square, and p. 20 draws 1.30 mm squares.
  - Pads 54–58, 68–72, 101, 102 and 105–109: the decal stack is 0.7 × 1.0 mm rotated 90° (long axis along y), and p. 20 draws them upright; ≤0.1.x uses 1.0 (x) × 0.7 (y) mm, turned 90°.
  - Pads 95–98: the decal stack is 0.6 × 1.3 mm at 90°, like the rest of the short-side rows, and p. 20 draws them the same; ≤0.1.x uses the 1.0 × 0.7 mm inner pad.

- **cellular ≤0.1.x: the README's padstack warning is wrong in detail; rewritten in cellular 0.2.0 (PR #88).** The ≤0.1.x README says the decal uses "per-pin padstack lengths of ~1.1-2.1 mm"; the decal's copper (layer −2) is 1.3, 1.0 and 1.3 mm, and the 1.5–2.1 mm figures are on its mask and paste layers 121 and 123 (`Air780E_AT_PADS_Decal_V20241030.zip` page 1).

- **Supply design is not in the pinned sources.** No peak or burst current, no VBAT capacitance, no ripple or drop limit for VBAT, no PWRKEY circuit or timing beyond "low for 1.5 s" (p. 14), and no power-off sequence. All are delegated to web pages (p. 15, p. 19). The README's VBAT 100 µF polymer-tantalum requirement ("design note §13.2") and the `t520.cohdl` comments cite a design note that is not in the repository. The 1.5 A peak quoted in `air780eg-hw.evidence.md` is for Air780EG, not Air780E.

- **Whether PWRKEY may be held low permanently for auto power-on**, and whether it has an internal pull-up, is not stated (p. 14, p. 17).

- **Antenna matching and RF layout** for LTE_ANT are not in the pinned sources (p. 15, p. 19).

- **Temperature range:** "-40°C ~ +85°C" is given without saying whether it is operating or storage (p. 5).

- **Absolute maximum ratings, ESD ratings and RF conducted power limits** are not given.

- **Module size:** the core-information list says 16 × 18 × 2.3 mm (p. 7); the footprint drawing says 15.80 × 17.70 mm (p. 20). The library comment uses 17.7 × 15.8 × 2.3 mm.

## 22. Usage notes

Air780E is an LTE Cat.1 module for the three Chinese operators (LTE-FDD B1/B3/B5/B8, LTE-TDD B34/B38/B39/B40/B41), 10 Mbps down and 5 Mbps up (p. 5). It runs from a single 3.3–4.3 V VBAT (3.8 V typical) and is used either with AT commands over UART1 or with Luat's LuatOS scripting (p. 5–6). All I/O runs at 1.8 V or 3.3 V, chosen by strapping PIN100 (p. 14). It has two SIM interfaces (dual SIM, single standby), USB, one main antenna pad and, under LuatOS, UART2, SPI, I²C, two ADCs and PWM (p. 6, p. 14, p. 17–18). It has no VoLTE or TTS (p. 7), and its bands do not cover most markets outside China; Luat's Air780EEN/EEU/EEJ are the regional variants (p. 12).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VBAT supply | 3.3 | 3.8 | 4.3 | V | | p. 5, p. 14 |
| Average current, normal mode | — | 4.7 | — | mA | VBAT 3.8 V, connected, live network, B3, DRX 2.56 s, 5 min heartbeat | p. 5, p. 8 |
| Average current, PSM+ (flight) | — | 3 | — | µA | same test | p. 5, p. 8 |
| RX sensitivity, FDD B1/B3/B5/B8 | — | -99 | — | dBm | 10 MHz | p. 6 |
| RX sensitivity, TDD B34/B38/B39/B40/B41 | — | -100 | — | dBm | 10 MHz | p. 6 |
| Peak data rate down / up | — | 10 / 5 | — | Mbps | theoretical | p. 5 |
| PWRKEY low time to power on | — | 1.5 | — | s | | p. 14 |
| STATUS goes high after power-on | — | 400 | — | ms | | p. 14 |
| ADC input range | — | — | 1.1 | V | 12-bit, ADC0 and ADC1 | p. 17, p. 18 |
| Module outline | — | 15.80 × 17.70 | — | mm | recommended PCB footprint drawing | p. 20 |
| Module height | — | 2.3 | — | mm | stated as "16*18*2.3mm" | p. 7 |
| Flash / RAM (LuatOS) | — | 5 MB / 2 MB SRAM | — | — | > 1.6 MB flash for user scripts | p. 10 |

**Typical application.**

- Supply: VBAT 3.3–4.3 V on pads 42 and 43; 3.8 V is suggested for an adapter supply, and a Li-ion cell can feed it directly (p. 5). The manual gives no peak current, bulk capacitance or decoupling; it links to the online "供电设计及选型推荐" (supply design) page instead (p. 15, p. 19).

- Power-on: pull PWRKEY low for 1.5 s (p. 14). RESET_N only forces a shutdown; the module must then be started again with PWRKEY (p. 14). Bring PWRKEY out to a test point for fixture programming (p. 14). The power-on circuit itself is on a web page (p. 15).

- I/O voltage: leave PIN100 open for 1.8 V or tie it to GND for 3.3 V; all I/O including the UARTs follow VDD_EXT (p. 14). Under LuatOS it can also be set in software (p. 18).

- AT UART: only MAIN_RXD and MAIN_TXD are needed; leave the other MAIN_* pins floating if unused (p. 14). To wake the module from low-power or PSM+ mode by AT command, send at 9600 bps first (p. 14).

- SIM: use SIM1 (pads 11–14) for a single-SIM product (p. 14). SIM1 adapts to 1.8 V and 3.3 V cards; SIM2 only supports cards at the PIN100 level (p. 14, p. 18). With a removable card on SIM1 and a soldered SIM on SIM2, wire USIM_DET so the module notices the SIM1 card (p. 14).

- USB download: short USB_BOOT (pad 82) to VDD_EXT during USB firmware update; bring it, USB_DP/DM and DBG_RXD/TXD out to test points (p. 14).

- Reference levels: VDD_EXT is only valid in normal mode; in low-power and PSM+ modes it neither stays on nor stays off. For a reference that holds in every mode use RefVolt (PIN99, ≤ 3 mA) or an AON GPIO driven high (p. 14, p. 17).

- Antenna: LTE_ANT on pad 35 (p. 14). The antenna circuit guidance is a web page (p. 15, p. 19).

**Pitfalls.**

- **Do not use `FP_Luat_AIR780E_LGA109_177x158mm` from cellular ≤0.1.x.** That version is mirrored top to bottom (see "Not established"); the module cannot be placed on it in any rotation. Use cellular 0.2.0 or later (PR #88), which keeps the footprint name and pin numbers, so a design moving from 0.1.x still checks and builds but must re-route the module.

- Pads 28/51 and 29/53 are the same two signals on two pads each (UART2 RX/TX and SPI MISO/CLK); use only one pad of each pair (p. 17, p. 18).

- Normal GPIOs lose power in sleep and pulse high when the module wakes briefly for the network (`Air780E_GPIO_table.pdf` page 1, note 9). Only AON GPIOs hold their level in low-power and PSM+ modes (p. 8; `Air780E_GPIO_table.pdf` page 1, note 1).

- RESET_N is not a reboot (p. 14).

- ADC inputs above 1.1 V are out of range (p. 17, p. 18).
