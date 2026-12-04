# RT6150B-33GQW — fixed 3.3 V, 1 MHz buck-boost converter, WDFN-10L 2.5×2.5

```json
{
  "schema": "pdf-digest/1",
  "class": "dcdc",
  "device": "@richtek/dcdc::RT6150B",
  "parts": [
    "@richtek/dcdc::BUCKBOOST_RT6150B"
  ],
  "identities": [
    {
      "mfr": "Richtek",
      "mpn": "RT6150B-33GQW",
      "lcsc": "C3187669"
    }
  ],
  "source": {
    "title": "RT6150A/B Current Mode Buck-Boost Converter",
    "revision": "DS6150A/B-06, July 2018",
    "url": "https://www.richtek.com/assets/product_file/RT6150A%3DRT6150B/DS6150AB-06.pdf",
    "retrieved_from": null,
    "sha256": "35fcd01e0c71fc4249341b3704bb3ce4a032d13d2f78db494e34238d75bc8b93",
    "pages": 13,
    "evidence": "docs/rt6150a-rt6150b-datasheet.pdf"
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

Page numbers are physical PDF pages. In `ds` they equal the printed page numbers (1–13). `fp` is a single page.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Library `qfn::QFN10N50P250X250_1EP120X200` uses 0.85 × 0.30 mm pads at x = ±1.225 mm, y = 0, ±0.5, ±1.0 mm, and a 1.2 × 2.0 mm exposed pad. That is the `wdfn2.5x2.5-10-footprint.pdf` page 1 land rotated 90°, so the pin rows run vertically as on p. 2; the exposed pad's 2.00 mm side runs along the rows as in `wdfn2.5x2.5-10-footprint.pdf` page 1.

- Package: D = E = 2.40–2.60 mm, exposed pad D2 = 1.95–2.05 mm by E2 = 1.15–1.25 mm, lead width b = 0.20–0.30 mm, lead length L = 0.35–0.45 mm, height A = 0.70–0.80 mm (p. 13).

- Place CIN and COUT as close as possible to the input and output pins (p. 11).

- Keep the main power traces wide and short, and the LX-to-inductor node area small (p. 11).

- Place the feedback components close to FB, away from noise. Connect the output capacitors directly to the feedback network (p. 11).

- Connect GND and the exposed pad to a strong ground plane (p. 11).

## 3. Supply current, run/active mode

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Quiescent current, power-save mode | — | 60 | — | µA | IOUT = 0 mA, PS = 0 V, not switching | p. 4, p. 5 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -65 to 150 | °C | Storage temperature | Limit | 7 | p. 4 |
| -40 | °C | Ambient temperature | Min | 19 | p. 4 |
| -40 | °C | Junction temperature | Min | 19 | p. 4 |
| -2 to 7.5 | V | LX1, LX2, < 10 ns | Limit | 7 | p. 4 |
| -0.3 to 6 | V | LX1, LX2 | Limit | 7 | p. 4 |
| -0.3 to 6 | V | VOUT, VIN, EN, PS, VINA, FB | Limit | 7 | p. 4 |
| 0.01 | µA | EN and PS input current | Typ | 22 | p. 5 |
| 0.1 | µA | Shutdown current | Typ | 13 | p. 4 |
| 0.1 | µA | N-MOSFET / P-MOSFET switch leakage | Typ | 22 | p. 4 |
| 0.15 | Ω | N-MOSFET / P-MOSFET RDS(ON) | Typ | 22 | p. 4 |
| 0.4 | V | EN and PS logic-low voltage | Max | 22 | p. 5 |
| 0.495 | V | Feedback voltage VFB | Min | 14 | p. 4 |
| 0.5 | V | Feedback voltage VFB | Typ | 14 | p. 4 |
| 0.505 | V | Feedback voltage VFB | Max | 14 | p. 4 |
| 0.65 | ms | Soft-start time | Typ | 22 | p. 4 |
| 0.8 | MHz | Oscillator frequency | Min | 22 | p. 4 |
| 1 | µA | Shutdown current | Max | 13 | p. 4 |
| 1 | nA | Feedback input current | Typ | 14 | p. 4 |
| 1 | µA | EN and PS input current | Max | 22 | p. 5 |
| 1 | MHz | Oscillator frequency | Typ | 22 | p. 4 |
| 1 | ms | Soft-start time | Max | 22 | p. 4 |
| 1.2 | V | EN and PS logic-high voltage | Min | 22 | p. 5 |
| 1.2 | MHz | Oscillator frequency | Max | 22 | p. 4 |
| 1.4 | V | Input UVLO, low level (falling) | Min | 18 | p. 4, p. 9 |
| 1.55 | V | Input UVLO, low level (falling) | Typ | 18 | p. 4, p. 9 |
| 1.6 | A | Switch current limit ILIM | Min | 11 | p. 4 |
| 1.65 | V | Input UVLO, high level (rising) | Typ | 18 | p. 4, p. 9 |
| 1.8 | V | Input UVLO, high level (rising) | Max | 18 | p. 4, p. 9 |
| 1.8 | V | Supply input voltage VIN | Min | 19 | p. 4 |
| 2 | kV | ESD, HBM | Limit | 7 | p. 4 |
| 2.44 | W | Power dissipation, WDFN-10 2.5×2.5, TA = 25 °C | Limit | 7 | p. 4 |
| 2.44 | W | Maximum power dissipation, WDFN-10L 2.5×2.5 | Max | 20 | p. 4, p. 11 |
| 5 / 10 | µA | N-MOSFET / P-MOSFET switch leakage | Max | 22 | p. 4 |
| 5.5 | V | Supply input voltage VIN | Max | 19 | p. 4 |
| 40.9 / 18.6 | °C/W | θJA / θJC, WDFN-10L 2.5×2.5 | Typ | 20 | p. 4, p. 5 |
| 50 | nA | Feedback input current | Max | 14 | p. 4 |
| 60 | µA | Quiescent current, power-save mode | Typ | 3 | p. 4, p. 5 |
| 85 | °C | Ambient temperature | Max | 19 | p. 4 |
| 125 | °C | Junction temperature | Max | 19 | p. 4 |
| 140 | °C | Thermal shutdown | Typ | 20 | p. 5 |
| 150 | °C | Junction temperature | Limit | 7 | p. 4 |
| 200 | V | ESD, MM | Limit | 7 | p. 4 |
| 260 | °C | Lead temperature (soldering, 10 s) | Limit | 7 | p. 4 |
| 800 | mA | Continuous output current | Max | 11 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| VOUT, VIN, EN, PS, VINA, FB | -0.3 to 6 | V | p. 4 |
| LX1, LX2 | -0.3 to 6 | V | p. 4 |
| LX1, LX2, < 10 ns | -2 to 7.5 | V | p. 4 |
| Power dissipation, WDFN-10 2.5×2.5, TA = 25 °C | 2.44 | W | p. 4 |
| Junction temperature | 150 | °C | p. 4 |
| Storage temperature | -65 to 150 | °C | p. 4 |
| Lead temperature (soldering, 10 s) | 260 | °C | p. 4 |
| ESD, HBM | 2 | kV | p. 4 |
| ESD, MM | 200 | V | p. 4 |

## 8. Pinout and pin description

Top view: pins 1–5 (VOUT, LX2, GND, LX1, VIN) down the left, pins 6–10 (EN, PS, VINA, GND, FB) up the right, exposed pad 11 in the centre (p. 2). The same pinout covers WDFN-10L 3x3 (RT6150A) and 2.5x2.5 (RT6150B) (p. 2).

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | VOUT | VOUT | power output | Converter output; capacitor to GND | p. 2 |
| 2 | LX2 | LX2 | passive | Second switch node; to the inductor | p. 2 |
| 3 | GND | GND | ground | Power ground | p. 2 |
| 4 | LX1 | LX1 | passive | First switch node; to the inductor | p. 2 |
| 5 | VIN | VIN | power input | Power input; ≥ 10 µF to GND | p. 2 |
| 6 | EN | EN | input | Enable; high = on, low = shutdown | p. 2, p. 9 |
| 7 | PS | PS | input | Low = power-save mode, high = fixed-frequency PWM | p. 2, p. 9 |
| 8 | VIN | VINA | power input | Control-circuit supply; UVLO is sensed here. Shares the library pin `VIN` with pad 5 | p. 2, p. 6, p. 9 |
| 9 | GND | GND | ground | Power ground | p. 2 |
| 10 | FB | FB | input | Feedback; on the fixed version connect directly to VOUT | p. 2, p. 9 |
| 11 | GND | GND (exposed pad) | ground | Solder to a large GND area for heat | p. 2 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Continuous output current | — | — | 800 | mA | "Up to" (Features) | p. 1 |
| Switch current limit ILIM | 1.6 | — | — | A | VIN = 3.6 V | p. 4 |

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Shutdown current | — | 0.1 | 1 | µA | EN = 0 V, excluding switch leakage | p. 4 |

## 14. Regulator output-voltage setting

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Feedback voltage VFB | 0.495 | 0.5 | 0.505 | V | VPS = VIN (adjustable versions) | p. 4 |
| Feedback input current | — | 1 | 50 | nA | VFB = 0.5 V | p. 4 |

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input UVLO, high level (rising) | — | 1.65 | 1.8 | V | Sensed on VINA | p. 4, p. 9 |
| Input UVLO, low level (falling) | 1.4 | 1.55 | — | V | Sensed on VINA | p. 4, p. 9 |

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply input voltage VIN | 1.8 | 5.5 | V | p. 4 |
| Junction temperature | -40 | 125 | °C | p. 4 |
| Ambient temperature | -40 | 85 | °C | p. 4 |

## 20. Thermal

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Thermal shutdown | — | 140 | — | °C | — | p. 5 |
| θJA / θJC, WDFN-10L 2.5×2.5 | — | 40.9 / 18.6 | — | °C/W | JEDEC 51-7 four-layer board; θJC at the exposed pad | p. 4, p. 5 |
| Maximum power dissipation, WDFN-10L 2.5×2.5 | — | — | 2.44 | W | TA = 25 °C, TJ(MAX) = 125 °C | p. 4, p. 11 |

## 21. Gaps

- **VINA merged into VIN.** The library declares pads 5 and 8 as one pin `VIN`, with the comment that VINA "must be tied to pin 5 VIN". The source describes VINA as the control-circuit supply input (p. 2) and ties it to VIN in the typical circuit (p. 6), but it does not say "must". The library cannot express a separate filter on VINA.

- **EN comment.** The library comment on EN reads "3V3 enable". The source gives EN thresholds of 1.2 V high and 0.4 V low (p. 5), not a 3.3 V level.

- **Fixed-output accuracy.** The source specifies VFB (0.495–0.505 V) for the adjustable versions (p. 4) but no output-voltage tolerance for the fixed 3.3 V version.

- **Footprint comment.** `lib/qfn/src/footprints.cohdl` cites `DS6150AB-04.pdf` for this land. The shipped datasheet is DS6150A/B-06, and the land values come from `fp` page 1, which match the library.

- **Pin 1 on the footprint drawing.** `wdfn2.5x2.5-10-footprint.pdf` page 1 shows no pin numbers or pin-1 mark. Pin 1 is located from the pin configuration (p. 2) and the package's pin-1 options (p. 12, p. 13).

- **COUT minimum.** The typical circuit uses 20 µF (p. 6); the text asks for at least 10 µF X7R 1206 (p. 10). `examples/sf32-miniboard/src/display_connector.cohdl` states that the part "requires … 20uF at its output", which is more than p. 10 asks.

- **Example use of the adjustable version.** `examples/sf32-miniboard` instantiates this device as `RT6150BGQW` (adjustable, p. 2) with its own divider. That MPN is not an entry of the library part and is outside this note.

- **Not given:** limits over temperature (25 °C only, p. 4), output voltage accuracy and load regulation in power-save mode, inductor saturation current, thermal shutdown hysteresis, current-limit behaviour in boost mode, and moisture sensitivity level.

## 22. Usage notes

The RT6150B is a synchronous buck-boost converter with four integrated switches, 1.8–5.5 V input, 1 MHz fixed frequency and up to 800 mA continuous output (p. 1). It regulates when the input is above, below or equal to the output (p. 3). RT6150B-33GQW is the fixed 3.3 V option in WDFN-10L 2.5×2.5; its FB pin must be tied to VOUT (p. 1, p. 2). Choose it for a 3.3 V rail from a single Li-ion cell or 2–3 alkaline cells, where the input crosses 3.3 V (p. 9). The output is disconnected from the input in shutdown (p. 1). The 800 mA is a headline figure: the available output current falls at low input voltage (typical curve only, p. 7).

**Other electrical characteristics.**

VIN = VOUT = 3.6 V, TA = 25 °C unless stated (p. 4).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| N-MOSFET / P-MOSFET switch leakage | — | 0.1 | 5 / 10 | µA | — | p. 4 |
| N-MOSFET / P-MOSFET RDS(ON) | — | 0.15 | — | Ω | — | p. 4 |
| Oscillator frequency | 0.8 | 1 | 1.2 | MHz | — | p. 4 |
| Soft-start time | — | 0.65 | 1 | ms | EN asserted to output in regulation, IOUT = 0 mA | p. 4 |
| EN and PS logic-high voltage | 1.2 | — | — | V | — | p. 5 |
| EN and PS logic-low voltage | — | — | 0.4 | V | — | p. 5 |
| EN and PS input current | — | 0.01 | 1 | µA | VEN = VPS = VIN | p. 5 |

**Typical application.**

- FB: connect directly to VOUT for RT6150B-33 (p. 2, p. 9). The 487 kΩ / 86.6 kΩ divider in the typical circuit (p. 6) is for the adjustable versions, where R1 = R2 × (VOUT / VFB − 1) and R2 = 80–500 kΩ (p. 9).

- CIN ≥ 10 µF ceramic, as close as possible to VIN and GND (p. 2, p. 6, p. 10).

- COUT: the typical circuit uses 20 µF (p. 6). The text recommends at least 10 µF X7R in 1206, as close as possible to VOUT and GND (p. 10).

- L between LX1 and LX2: 2.2 µH for 3.3 V from a 1.8–4.2 V Li-ion range; the recommended range is 1.5–4.7 µH (p. 6, p. 10). Minimum L is the larger of L1 = VOUT × (VIN(MAX) − VOUT) / (f × ΔIL × VIN(MAX)) for buck mode and L2 = VIN(MIN) × (VOUT − VIN(MIN)) / (f × ΔIL × VOUT) for boost mode, with f the minimum switching frequency (p. 10).

- VINA (pad 8): tied to VIN (pad 5) in the typical circuit (p. 6).

- EN: drive above 1.2 V to enable, below 0.4 V to shut down (p. 5). Soft-start completes within 1 ms (p. 4, p. 9).

- PS: tie low for power-save mode at light load (60 µA IQ) or high for fixed-frequency PWM (p. 2, p. 4, p. 9).

- Thermal: PD(MAX) = (125 °C − TA) / 40.9 °C/W for WDFN-10L 2.5×2.5 (p. 10, p. 11).

**Pitfalls.**

- **Do not add a divider on the fixed part.** RT6150B-33 needs FB tied straight to VOUT (p. 2, p. 9). The divider on p. 6 belongs to the adjustable versions.

- **Absolute maximum is 6 V on every pin** (p. 4). Do not use it on 5 V USB rails with overshoot without margin; the recommended maximum input is 5.5 V (p. 4).

- **Start-up at 1.8 V is not guaranteed.** The UVLO rising threshold can be as high as 1.8 V (p. 4), which equals the minimum recommended VIN.

- **Output current depends on VIN.** 800 mA is "up to" (p. 1); the maximum output current against input voltage is given only as a typical curve (p. 7).

- **Output disconnect.** In shutdown the load is disconnected from the input and VOUT may fall below VIN (p. 9). Do not count on VIN back-powering the load through the switches.

- The source states no internal pull on EN or PS (input current 1 µA max, p. 5). Drive both or tie them to a defined level.
