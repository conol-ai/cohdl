# SK6812MINI-E-012 — addressable RGB LED with integrated driver IC, 3.2 x 2.8 x 1.78 mm

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "led::SK6812",
  "parts": [
    "led::RGB_SK6812"
  ],
  "identities": [
    {
      "mfr": "Dongguan OPSCO Optoelectronics",
      "mpn": "SK6812MINI-E-012",
      "lcsc": "C22466970"
    }
  ],
  "source": {
    "title": "OPSCO product specification SK6812MINI-E-012",
    "revision": "File SK6812MINI-E-012, header Rev. B/1, cover Version B/2, 2025-11-22",
    "url": "https://www.opscoled.com/en/download/index.html",
    "retrieved_from": null,
    "sha256": "d78c60d7a163c7fdb69db78a2fccf0faa8104532fdee0b0472736aaeac427cc7",
    "pages": 13,
    "evidence": "docs/opsco-sk6812mini-e.pdf"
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

Page numbers are physical PDF pages; they equal the printed "N / 13".

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Recommended lands (p. 5): four pads 1.8 x 0.82 mm, 0.68 mm gap between the two pads of a
  side; the drawing shows pads abutting a body outline but does not dimension the overall span.

- The library pad is 1.35 x 0.82 mm, pulled back from the aperture side, on a 6.80 mm outer span
  with a 3.4 x 3.0 mm routed window (`lib/led/src/sk6812.cohdl`); none of these three values is
  dimensioned in the source.

- No PCB aperture, keep-out or orientation of mounting is given in the source.

## 3. Supply current, run/active mode

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Static current IDD | — | 0.6 | — | mA | VDD = 4.5 V, outputs off | p. 6 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -40 | °C | Operating temperature Topt | Min | 19 | p. 5 |
| -40 to +80 | °C | Storage temperature Tstg | Limit | 7 | p. 5 |
| 0.2 | µs | 1-code low time T1L | Min | 22 | p. 7 |
| 0.25 | µs | 0-code high time T0H | Min | 22 | p. 7 |
| 0.3 x VDD | V | Input low threshold VIL | Max | 22 | p. 6 |
| 0.30 | µs | 0-code high time T0H | Typ | 22 | p. 7 |
| 0.30 | µs | 1-code low time T1L | Typ | 22 | p. 7 |
| 0.40 | µs | 0-code high time T0H | Max | 22 | p. 7 |
| 0.6 | mA | Static current IDD | Typ | 3 | p. 6 |
| 0.65 x VDD | V | Input high threshold VIH | Min | 22 | p. 6 |
| 0.70 | µs | 1-code high time T1H | Min | 22 | p. 7 |
| 0.80 | µs | 0-code low time T0L | Min | 22 | p. 7 |
| 0.90 | µs | 0-code low time T0L | Typ | 22 | p. 7 |
| 0.90 | µs | 1-code high time T1H | Typ | 22 | p. 7 |
| 1.0 | kHz | PWM frequency FPWM | Typ | 22 | p. 6 |
| 1.00 | µs | 1-code high time T1H | Max | 22 | p. 7 |
| 1.20 | µs | Symbol period T | Min | 22 | p. 7 |
| 3.2 x 2.8 x 1.78 | mm | Package L x W x H | Typ | 22 | p. 4 |
| +3.7 to +5.5 | V | Logic supply VDD ("Working voltage" in the limit table) | Limit | 7 | p. 5 |
| 3.7 | V | Supply voltage VDD | Min | 18 | p. 6 |
| 3.7 | V | Supply voltage VDD | Min | 19 | p. 6 |
| 5.0 | V | Supply voltage VDD | Typ | 18 | p. 6 |
| 5a | — | Moisture sensitivity level | Typ | 22 | p. 3 |
| 5.5 | V | Supply voltage VDD | Max | 18 | p. 6 |
| 5.5 | V | Supply voltage VDD | Max | 19 | p. 6 |
| 5.88 / 1.34 / 0.68 | mm | Lead span / lead length / lead width | Typ | 22 | p. 4 |
| 10 | mA | R/G/B output drive current IDOUT | Min | 22 | p. 6 |
| 12 | mA | R/G/B output drive current IDOUT | Typ | 22 | p. 6 |
| 14.5 | mA | R/G/B output drive current IDOUT | Max | 22 | p. 6 |
| +80 | °C | Operating temperature Topt | Max | 19 | p. 5 |
| 120 | ° | Viewing angle (50 %) | Typ | 22 | p. 3 |
| > 200 | µs | Reset (latch) low time | Min | 22 | p. 7 |
| 460 / 120 | nm / mcd | Blue dominant wavelength / intensity | Min | 22 | p. 6 |
| 470 / 240 | nm / mcd | Blue dominant wavelength / intensity | Max | 22 | p. 6 |
| 515 / 815 | nm / mcd | Green dominant wavelength / intensity | Min | 22 | p. 6 |
| 525 / 1275 | nm / mcd | Green dominant wavelength / intensity | Max | 22 | p. 6 |
| 620 / 160 | nm / mcd | Red dominant wavelength / intensity | Min | 22 | p. 6 |
| 625 / 320 | nm / mcd | Red dominant wavelength / intensity | Max | 22 | p. 6 |
| 800 | kbps | Data rate FDIN | Typ | 22 | p. 6 |
| 2000 | V | ESD withstand VESD, human body model | Limit | 7 | p. 5 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The source has no table titled "absolute maximum". Its "IC limit parameter" table (Ta = 25 °C)
is the closest; its supply row is labelled "Working voltage" and repeats the operating range.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Logic supply VDD ("Working voltage" in the limit table) | +3.7 to +5.5 | V | p. 5 |
| Storage temperature Tstg | -40 to +80 | °C | p. 5 |
| ESD withstand VESD, human body model | 2000 | V | p. 5 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | GND | GND | Ground | Power ground; chamfered ("C") corner | p. 4, p. 5 |
| 2 | DIN | DIN | Input | Control data input | p. 5 |
| 3 | VDD | VDD | Power | Supply | p. 5 |
| 4 | DOUT | DOUT | Output | Control data output, to next DIN | p. 5, p. 8 |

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

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Supply voltage VDD | 3.7 | 5.0 | 5.5 | V | TA = 25 °C | p. 6 |

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VDD | 3.7 | 5.5 | V | p. 6 |
| Operating temperature Topt | -40 | +80 | °C | p. 5 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **Mounting direction and land-pattern orientation.** The source never says "reverse mount".
  Its p. 4 drawing has an unlabelled view showing the R/G/B dice (pads, clockwise from lower
  right: 1 GND, 4 DOUT at lower left, 3 VDD at upper left, 2 DIN at upper right) and a "BOTTOM
  VIEW" that is its mirror image. The p. 5 recommended land drawing uses the die-side
  arrangement. The library footprint (y-down: pads 1 and 2 east at y = –0.75/+0.75, pads 4 and 3
  west) is the p. 4 BOTTOM VIEW turned 180°, so it is the **mirror image of the p. 5 land
  drawing**. That is right only if the part is mounted die-down through a board cutout and p. 5
  is drawn for die-up mounting; the source states neither. The library cites hardware (built v23)
  for its choice; that evidence is not in the source.

- Land geometry: the library shortens the land to 1.35 mm (source: 1.8 mm, p. 5) and sets a
  6.80 mm outer span; the 6.80 mm figure is 3.2 mm body + 2 x 1.8 mm, read from the drawing, not
  a dimension. Against the 5.88 mm lead span (p. 4), the library land runs 0.46 mm past each
  lead tip and leaves the inner 0.45 mm of each 1.34 mm lead off copper (arithmetic from
  p. 4 and the library coordinates).

- The 3.4 x 3.0 mm board window has no source; the library says it is KiCad's convention.

- A true absolute maximum supply voltage (above 5.5 V), maximum junction temperature, thermal
  resistance, DIN/DOUT current limits and DOUT output levels.

- Decoupling capacitor value (p. 9 asks for one but gives none) and supply current with LEDs on.

- Floor life for MSL 5a and a reflow profile (only the reliability test condition, p. 12).

- Revision label: the page headers say "Rev. No.: B/1" while the cover says "Version B/2"
  and the revision record lists B/2, 2025-11-22 (p. 1, p. 13).

- Source URL: OPSCO's portal gives no direct file URL; the local copy came from LCSC record
  C5149201 (`lib/led/docs/README.md`), while `lcsc_map.json` maps this MPN to C22466970
  (rule "alias"). Which LCSC number ships this exact document is not established.

## 22. Usage notes

RGB LED with a built-in driver IC, cascaded on a single-wire return-to-zero data line at up to
800 kbps, 24-bit GRB per pixel, 256 grey levels per colour (p. 3, p. 8). Supply is 3.7 V to
5.5 V, 5.0 V typ (p. 6); each colour channel sinks 12 mA typ (p. 6). The 12 mA version
may run one colour at 100 % grey but only 70 % grey with all three lit (p. 3). DIN switches at
0.65 x VDD (p. 6), so a 3.3 V MCU driving a 5 V string has no guaranteed margin. MSL 5a
(p. 3).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input high threshold VIH | 0.65 x VDD | — | — | V | VDD = 5.0 V | p. 6 |
| Input low threshold VIL | — | — | 0.3 x VDD | V | VDD = 5.0 V | p. 6 |
| R/G/B output drive current IDOUT | 10 | 12 | 14.5 | mA | VDD = 5.0 V, VDS = 5.0 V | p. 6 |
| PWM frequency FPWM | — | 1.0 | — | kHz | IOUT = 12 mA, OUT via 200 Ω to VDD | p. 6 |
| Data rate FDIN | — | 800 | — | kbps | — | p. 6 |
| Symbol period T | 1.20 | — | — | µs | — | p. 7 |
| 0-code high time T0H | 0.25 | 0.30 | 0.40 | µs | — | p. 7 |
| 0-code low time T0L | 0.80 | 0.90 | — | µs | low time < 20 µs (note 3) | p. 7 |
| 1-code high time T1H | 0.70 | 0.90 | 1.00 | µs | — | p. 7 |
| 1-code low time T1L | 0.2 | 0.30 | — | µs | low time < 20 µs (note 3) | p. 7 |
| Reset (latch) low time | > 200 | — | — | µs | — | p. 7 |
| Red dominant wavelength / intensity | 620 / 160 | — | 625 / 320 | nm / mcd | 12 mA version; ±1.0 nm, ±10 % | p. 6 |
| Green dominant wavelength / intensity | 515 / 815 | — | 525 / 1275 | nm / mcd | 12 mA version | p. 6 |
| Blue dominant wavelength / intensity | 460 / 120 | — | 470 / 240 | nm / mcd | 12 mA version | p. 6 |
| Viewing angle (50 %) | — | 120 | — | ° | — | p. 3 |
| Package L x W x H | — | 3.2 x 2.8 x 1.78 | — | mm | ±0.1 mm | p. 4 |
| Lead span / lead length / lead width | — | 5.88 / 1.34 / 0.68 | — | mm | ±0.1 mm | p. 4 |
| Moisture sensitivity level | — | 5a | — | — | — | p. 3 |

**Typical application.**

- Chain DOUT of each LED to DIN of the next; the MCU drives only the first DIN, and each stage
  reshapes and forwards the data (p. 7, p. 8).

- Send 24 bits per LED, MSB first, in G-R-B order; then hold the line low > 200 µs to latch
  (p. 7, p. 8).

- Put a series protection resistor at the signal input and at the output end, about 500 Ω each
  (R1, R2) for short strip-to-strip runs, tuned by test (p. 9).

- A decoupling capacitor C1 at every LED is "essential" (p. 9); no value is given.

- At 30 frames/s keep the chain under 1024 LEDs (p. 3).

**Pitfalls.**

- Grey-level limit: for the 12 mA version, use at most 70 % grey when all three colours are lit;
  100 % is allowed only for a single colour (p. 3). The source gives no reason (thermal is a
  guess), so firmware must enforce it.

- Logic level: VIH = 0.65 x VDD = 3.25 V at VDD = 5.0 V (p. 6). A 3.3 V output has no
  guaranteed margin; either level-shift DIN or run VDD lower within 3.7–5.5 V (inference).

- Timing: the high time decides the bit; T0H must stay 0.25–0.40 µs and T1H 0.70–1.00 µs
  (p. 7). Any low time over 20 µs is outside the stated range for data, and > 200 µs is a
  reset (p. 7).

- MSL 5a (p. 3): bake or reflow promptly after opening; the source gives no floor-life time.

- Storage temperature max is only +80 °C (p. 5); reliability tests used 260 °C, 10 s, two
  passes for soldering heat (p. 12).

- No-light at power-up is intended: the built-in reset keeps LEDs off until data arrives (p. 3).
