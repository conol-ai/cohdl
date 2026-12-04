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
    "title": "Air780E/EG/EX, Air700E GPIO function table",
    "revision": "no revision printed",
    "url": "https://docs.openluat.com/air780e/",
    "retrieved_from": null,
    "sha256": "4ec4d57a2e8193fc74a02353f2b733c80622c2bbe3ba7921e58bc63e1078e328",
    "pages": 2,
    "evidence": "docs/Air780E_GPIO_table.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-04, not re-read"
  },
  "status": "draft"
}
```

This document is not the main source of any part note. It holds what the notes on `cellular::AIR780E` took from it.

## 0. Page map

Not yet extracted.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

Not yet extracted.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| 1.8 | V | WAKEUP pin level | Typ | 22 | p. 1 |
| 5 / 5 | mA | AON GPIO drive, per pin / total | Max | 22 | p. 1 |
| 10 / 200 | mA | Normal GPIO drive, per pin / total | Max | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

Not yet extracted.

## 8. Pinout and pin description

Not yet extracted.

| Pad | Library pin (table in the main digest) | Datasheet name (AT / LuatOS) | Direction | Function | Page |
|---|---|---|---|---|---|
| 26 | PWM0 | PWM0 (AT: float) | output | PWM0; GPIO table: I2S_MCLK, alt I2S0_MCLK / GPIO19 / PWM0 | `air780e-hw.pdf` page 17, p. 1 |
| 30 | GPIO29 | GPIO29 (AT: float) | bidirectional | GPIO29 / PWM1; GPIO table: I2S_BCK | `air780e-hw.pdf` page 17, p. 1 |
| 31 | GPIO30 | GPIO30 (AT: float) | bidirectional | GPIO30 / PWM2; GPIO table: I2S_LRCK | `air780e-hw.pdf` page 17, p. 1 |
| 32 | GPIO31 | GPIO31 (AT: float) | bidirectional | GPIO31; GPIO table: I2S_DIN | `air780e-hw.pdf` page 17, p. 1 |
| 33 | PWM4 | PWM4 (AT: float) | output | PWM4; GPIO table: I2S_DOUT, alt GPIO18 | `air780e-hw.pdf` page 17, p. 1 |
| 49 | GPIO1 | GPIO1 (AT: float) | bidirectional | GPIO1; GPIO table: LCD_RST | `air780e-hw.pdf` page 18, p. 1 |
| 54 | GPIO3 | GPIO3 (AT: float) | bidirectional | GPIO3; GPIO table: CAM_MCLK | `air780e-hw.pdf` page 18, p. 1 |
| 55 | GPIO6 | GPIO6 (AT: float) | bidirectional | GPIO6; internally joined to SIM2 with a pull-up (GPIO table note 16) | `air780e-hw.pdf` page 18, p. 2 |
| 56 | GPIO7 | GPIO7 (AT: float) | bidirectional | GPIO7; GPIO table: CAM_SPI_D1 | `air780e-hw.pdf` page 18, p. 1 |
| 57 | GPIO13 | GPIO13 (AT: float) | bidirectional | GPIO13; GPIO table: CAM_I2C_SCL | `air780e-hw.pdf` page 18, p. 1 |
| 58 | GPIO12 | GPIO12 (AT: float) | bidirectional | GPIO12; GPIO table: CAM_I2C_SDA | `air780e-hw.pdf` page 18, p. 1 |
| 61 | VBUS | VBUS | input | USB VBUS; GPIO table: WAKEUP1 interrupt | `air780e-hw.pdf` page 14, p. 1 |
| 78 | GPIO28 | GPIO28 (AT: float) | bidirectional | GPIO28, AON; GPIO table: LCD_TE | `air780e-hw.pdf` page 18, p. 1 |
| 80 | GPIO4 | GPIO4 (AT: float) | bidirectional | GPIO4; internally joined to SIM2 with a pull-up (note 16) | `air780e-hw.pdf` page 18, p. 2 |
| 81 | GPIO5 | GPIO5 (AT: float) | bidirectional | GPIO5; internally joined to SIM2 with a pull-up (note 16) | `air780e-hw.pdf` page 18, p. 2 |
| 101 | WAKEUP0 | WAKEUP0 (AT: float) | input | Wake-up interrupt input only; fixed 1.8 V level | `air780e-hw.pdf` page 18, p. 1 |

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

- **cellular ≤0.1.x: library comment on GPIO7 (pad 56)** reads "internally tied to SIM2, has pull-up". The GPIO table's note 16 names only pads 80, 81 and 55 (p. 2). cellular 0.2.0 (PR #88) drops the claim.

- **GPIO numbers in the source collide:** the GPIO table gives GPIO19 for both MAIN_TXD (pad 18) and an alternate of I2S_MCLK (pad 26), and GPIO18 for both MAIN_RXD (pad 17) and an alternate of I2S_DOUT (pad 33) (p. 1). The library repeats these in comments on `PWM0` and `PWM4` without comment.

## 22. Usage notes

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Normal GPIO drive, per pin / total | — | — | 10 / 200 | mA | | p. 1 |
| AON GPIO drive, per pin / total | — | — | 5 / 5 | mA | the first three AON GPIO that double as WAKEUP3–5: ≤ 30 µA | p. 1 |
| WAKEUP pin level | — | 1.8 | — | V | fixed; internal pull measures about 1.1 V; pull < 30 µA | p. 1 |

**Pitfalls.**

- GPIO4/5/6 (pads 80, 81, 55) are tied inside to the SIM2 pins with pull-ups; prefer other GPIOs (p. 2, note 16).

- Normal GPIOs lose power in sleep and pulse high when the module wakes briefly for the network (p. 1, note 9). Only AON GPIOs hold their level in low-power and PSM+ modes (`air780e-hw.pdf` page 8; p. 1, note 1).

- WAKEUP pins are interrupt inputs only, at a fixed 1.8 V (p. 1, notes 5–6).

- Do not reuse DBG_TXD/DBG_RXD for anything else; they are the only log port in low-power mode and when USB is unplugged (p. 2, note 12).
