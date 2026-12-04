# TLV902x and TLV903x Precision Comparator Family (SNOSDA3H, June 2020, revised November 2025; package option addendum dated 16-May-2026; D0008A drawing 4214825/C 02/2019)

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "devices": [
    {
      "device": "@contrib/comparator::TLV9022_D8",
      "parts": [
        "@contrib/comparator::COMP_TLV9022DR"
      ],
      "identities": [
        {
          "mfr": "Texas Instruments",
          "mpn": "TLV9022DR",
          "lcsc": "C2871718"
        }
      ]
    },
    {
      "device": "@contrib/comparator::TLV9032_D8",
      "parts": [
        "@contrib/comparator::COMP_TLV9032DR"
      ],
      "identities": [
        {
          "mfr": "Texas Instruments",
          "mpn": "TLV9032DR",
          "lcsc": "C2862758"
        }
      ]
    }
  ],
  "source": {
    "title": "TLV902x and TLV903x Precision Comparator Family",
    "revision": "SNOSDA3H, June 2020, revised November 2025; package option addendum dated 16-May-2026; D0008A drawing 4214825/C 02/2019",
    "url": "https://www.ti.com/lit/ds/symlink/tlv9022.pdf",
    "retrieved_from": null,
    "sha256": "874c1d4f5ec1c1b4bf6c714d3fe8623d57ad6bff18b83930e3894061a0701c8a",
    "pages": 85,
    "evidence": "docs/ti-tlv90x2-snosda3h.pdf"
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

### @contrib/comparator::TLV9022_D8

Page numbers are 1-based PDF page indices. They equal TI's printed page numbers on pp. 1–37. The package option addendum (pp. 38–41, "Addendum-Page 1–4"), the packaging materials pages (pp. 42–45) and the mechanical drawings (D0008A on pp. 68–70) carry no data-sheet page numbers. The URL is the one recorded in `lib/@contrib/comparator/docs/tlv90x2-application.md`.

The datasheet covers the whole TLV902x/TLV903x family. Only the TLV90x2 (dual) tables, and the open-drain (TLV902x) rows of them, apply to this part. The push-pull sibling TLV9032DR has its own note, `COMP_TLV9032DR.md`.

### @contrib/comparator::TLV9032_D8

Page numbers are 1-based PDF page indices. They equal TI's printed page numbers on pp. 1–37. The package option addendum (pp. 38–41, "Addendum-Page 1–4"), the packaging materials pages (pp. 42–45) and the mechanical drawings (D0008A on pp. 68–70) carry no data-sheet page numbers. The URL is the one recorded in `lib/@contrib/comparator/docs/tlv90x2-application.md`. It is the TLV9022 product link; the same family datasheet covers the TLV9032 (p. 1).

The datasheet covers the whole TLV902x/TLV903x family. Only the TLV90x2 (dual) tables, and the push-pull (TLV903x) rows of them, apply to this part. The open-drain sibling TLV9022DR has its own note, `COMP_TLV9022DR.md`.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

### @contrib/comparator::TLV9022_D8

- D0008A land (p. 69, drawing 4214825/C): eight 0.061 × 0.024 in [1.55 × 0.6 mm] pads, R0.002 in [0.05 mm] corners, 0.050 in [1.27 mm] pitch, 0.213 in [5.4 mm] between row centres. Non-solder-mask-defined openings 0.0028 in [0.07 mm] max all around (p. 69). Inches are controlling (p. 68, note 1).

- Library `soic::TI_D0008A_4214825C` (soic 0.3.0): 1.5494 × 0.6096 mm pads, R0.0508 mm, 1.27 mm pitch, rows at ±2.7051 mm (5.4102 mm). This is the inch values converted exactly, turned 90° counter-clockwise so pad 1 is at the left end of the lower row; numbering stays counter-clockwise in top view. It matches the source land.

- Stencil (p. 70): apertures equal to the pads, for a 0.125 mm stencil.

- Body (p. 68): 4.81–5.00 mm long, 3.81–3.98 mm wide, 5.80–6.19 mm across the leads, 1.75 mm max height.

- Place the bypass capacitor as close to the supply pin as possible, preferably directly between V+ and GND, over a solid ground plane (p. 34). Keep input and output traces apart; place input series resistors close to the device; a < 100 Ω series output resistor can damp ringing on long traces (p. 34). Figure 7-20 shows the dual layout (p. 35).

### @contrib/comparator::TLV9032_D8

- D0008A land (p. 69, drawing 4214825/C): eight 0.061 × 0.024 in [1.55 × 0.6 mm] pads, R0.002 in [0.05 mm] corners, 0.050 in [1.27 mm] pitch, 0.213 in [5.4 mm] between row centres. Non-solder-mask-defined openings 0.0028 in [0.07 mm] max all around (p. 69). Inches are controlling (p. 68, note 1).

- Library `soic::TI_D0008A_4214825C` (soic 0.3.0): 1.5494 × 0.6096 mm pads, R0.0508 mm, 1.27 mm pitch, rows at ±2.7051 mm (5.4102 mm). This is the inch values converted exactly, turned 90° counter-clockwise so pad 1 is at the left end of the lower row; numbering stays counter-clockwise in top view. It matches the source land.

- Stencil (p. 70): apertures equal to the pads, for a 0.125 mm stencil.

- Body (p. 68): 4.81–5.00 mm long, 3.81–3.98 mm wide, 5.80–6.19 mm across the leads, 1.75 mm max height.

- Output edges are tens of nanoseconds; treat the outputs as high-speed logic. Place the bypass capacitor as close to the supply pin as possible, preferably directly between V+ and GND, over a solid ground plane (p. 34). Keep input and output traces apart; place input series resistors close to the device; a < 100 Ω series output resistor can damp ringing on long traces (p. 34). Figure 7-20 shows the dual layout (p. 35).

## 3. Supply current, run/active mode

### @contrib/comparator::TLV9022_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Quiescent current per comparator IQ | — | 16 | 30 | µA | VS = 1.8 V and 5 V, no load, output low, 25 °C | p. 11 |
| Quiescent current per comparator IQ | — | — | 35 | µA | As above, -40 °C to 125 °C | p. 11 |

### @contrib/comparator::TLV9032_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Quiescent current per comparator IQ | — | 16 | 30 | µA | VS = 1.8 V and 5 V, no load, output low, 25 °C | p. 11 |
| Quiescent current per comparator IQ | — | — | 35 | µA | As above, -40 °C to 125 °C | p. 11 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -65 to 150 | °C | Storage temperature Tstg | Limit | 7 | p. 7 |
| -65 to 150 | °C | Storage temperature Tstg | Limit | 7 | p. 7 |
| -40 | °C | Ambient temperature TA | Min | 19 | p. 7 |
| -40 | °C | Ambient temperature TA | Min | 19 | p. 7 |
| -10 to 10 | mA | Current into input pins | Limit | 7 | p. 7 |
| -10 to 10 | mA | Current into input pins | Limit | 7 | p. 7 |
| -2 | mV | Input offset voltage VOS | Min | 22 | p. 11 |
| -2 | mV | Input offset voltage VOS | Min | 22 | p. 11 |
| -1.5 | mV | Input offset voltage VOS | Min | 22 | p. 11 |
| -1.5 | mV | Input offset voltage VOS | Min | 22 | p. 11 |
| -0.3 to (V+) + 0.3 | V | Output OUT from V−, push-pull | Limit | 7 | p. 7 |
| -0.3 to 6 | V | Input pins IN+, IN− from V− | Limit | 7 | p. 7 |
| -0.3 to 6 | V | Input pins IN+, IN− from V− | Limit | 7 | p. 7 |
| -0.3 to 6 | V | Output OUT from V−, open drain | Limit | 7 | p. 7 |
| -0.3 to 6 | V | Supply voltage VS = (V+) − (V−) | Limit | 7 | p. 7 |
| -0.3 to 6 | V | Supply voltage VS = (V+) − (V−) | Limit | 7 | p. 7 |
| -0.2 | V | Input voltage IN+, IN− from V− | Min | 19 | p. 7 |
| -0.2 | V | Input voltage IN+, IN− from V− | Min | 19 | p. 7 |
| 0 | V | Output pull-up voltage (open drain) | Min | 19 | p. 21 |
| 0.1 | mA | Recommended pull-up current | Min | 19 | p. 21 |
| (V+) + 0.2 | V | Common-mode voltage range | Max | 22 | p. 11 |
| (V+) + 0.2 | V | Common-mode voltage range | Max | 22 | p. 11 |
| (V−) − 0.2 | V | Common-mode voltage range | Min | 22 | p. 11 |
| (V−) − 0.2 | V | Common-mode voltage range | Min | 22 | p. 11 |
| ±0.3 | mV | Input offset voltage VOS | Typ | 22 | p. 11 |
| ±0.3 | mV | Input offset voltage VOS | Typ | 22 | p. 11 |
| ±0.5 | µV/°C | Offset drift dVIO/dT | Typ | 22 | p. 11 |
| ±0.5 | µV/°C | Offset drift dVIO/dT | Typ | 22 | p. 11 |
| 1 | mA | Recommended pull-up current | Max | 19 | p. 21 |
| 1 | pA | Input offset current IOS | Typ | 22 | p. 11 |
| 1 | pA | Input offset current IOS | Typ | 22 | p. 11 |
| 1.5 | mV | Input offset voltage VOS | Max | 22 | p. 11 |
| 1.5 | mV | Input offset voltage VOS | Max | 22 | p. 11 |
| 1.65 | V | Supply voltage VS = (V+) − (V−) | Min | 19 | p. 7 |
| 1.65 | V | Supply voltage VS = (V+) − (V−) | Min | 19 | p. 7 |
| 2 | pF | Input capacitance, differential CID | Typ | 17 | p. 11 |
| 2 | pF | Input capacitance, differential CID | Typ | 17 | p. 11 |
| 2 | mV | Input offset voltage VOS | Max | 22 | p. 11 |
| 2 | mV | Input offset voltage VOS | Max | 22 | p. 11 |
| 3 | pF | Input capacitance, common mode CIC | Typ | 17 | p. 11 |
| 3 | pF | Input capacitance, common mode CIC | Typ | 17 | p. 11 |
| 3 | ns | Output fall time, 80% to 20% | Typ | 22 | p. 12 |
| 3 | ns | Output fall time, 80% to 20% | Typ | 22 | p. 12 |
| 3 | ns | Output rise time, 20% to 80% | Typ | 22 | p. 12 |
| 3 | MHz | Toggle frequency FTOGGLE | Typ | 22 | p. 12 |
| 3 | MHz | Toggle frequency FTOGGLE | Typ | 22 | p. 12 |
| 5 | pA | Input bias current IB | Typ | 22 | p. 11 |
| 5 | pA | Input bias current IB | Typ | 22 | p. 11 |
| 5.5 | V | Output pull-up voltage (open drain) | Max | 19 | p. 21 |
| 5.5 | V | Supply voltage VS = (V+) − (V−) | Max | 19 | p. 7 |
| 5.5 | V | Supply voltage VS = (V+) − (V−) | Max | 19 | p. 7 |
| 5.7 | V | Input voltage IN+, IN− from V− | Max | 19 | p. 7 |
| 5.7 | V | Input voltage IN+, IN− from V− | Max | 19 | p. 7 |
| 10 | s | Output short-circuit duration (to V− or V+) | Limit | 7 | p. 7 |
| 10 | s | Output short-circuit duration (to V− or V+) | Limit | 7 | p. 7 |
| 16 | µA | Quiescent current per comparator IQ | Typ | 3 | p. 11 |
| 16 | µA | Quiescent current per comparator IQ | Typ | 3 | p. 11 |
| 20 | µs | Power-on time PON | Typ | 22 | p. 12 |
| 20 | µs | Power-on time PON | Typ | 22 | p. 12 |
| 30 | µA | Quiescent current per comparator IQ | Max | 3 | p. 11 |
| 30 | µA | Quiescent current per comparator IQ | Max | 3 | p. 11 |
| 35 | µA | Quiescent current per comparator IQ | Max | 3 | p. 11 |
| 35 | µA | Quiescent current per comparator IQ | Max | 3 | p. 11 |
| 50 | dB | CMRR | Min | 22 | p. 11 |
| 50 | dB | CMRR | Min | 22 | p. 11 |
| 50 | V/mV | Large-signal voltage gain AVD | Min | 22 | p. 11 |
| 60 | dB | CMRR | Min | 22 | p. 11 |
| 60 | dB | CMRR | Min | 22 | p. 11 |
| 60 | dB | CMRR | Typ | 22 | p. 11 |
| 60 | dB | CMRR | Typ | 22 | p. 11 |
| 70 | dB | CMRR | Typ | 22 | p. 11 |
| 70 | dB | CMRR | Typ | 22 | p. 11 |
| 75 | dB | PSRR (push-pull version) | Min | 22 | p. 11 |
| 75 | mV | VOH, swing from V+ | Typ | 22 | p. 11 |
| 75 | mV | VOL, swing from V− | Typ | 22 | p. 11 |
| 75 | mV | VOL, swing from V− | Typ | 22 | p. 11 |
| 80 | dB | PSRR (open-drain version) | Min | 22 | p. 11 |
| 90 | mA | Short-circuit current ISC, sinking | Min | 11 | p. 11 |
| 90 | mA | Short-circuit current ISC, sinking | Min | 11 | p. 11 |
| 90 | mA | Short-circuit current ISC, sourcing | Min | 11 | p. 11 |
| 95 | dB | PSRR (open-drain version) | Typ | 22 | p. 11 |
| 95 | dB | PSRR (push-pull version) | Typ | 22 | p. 11 |
| 100 | mA | Short-circuit current ISC, sinking | Typ | 11 | p. 11 |
| 100 | mA | Short-circuit current ISC, sinking | Typ | 11 | p. 11 |
| 100 | mA | Short-circuit current ISC, sourcing | Typ | 11 | p. 11 |
| 100 | pA | Open-drain output leakage ILKG | Typ | 22 | p. 11 |
| 100 | ns | Propagation delay tPD-HL | Typ | 22 | p. 12 |
| 100 | ns | Propagation delay tPD-HL | Typ | 22 | p. 12 |
| 100 | mA | Sink/source current per output (typical capability) | Typ | 22 | p. 22 |
| 107.0 / 111.2 | °C/W | RθJC(top) / RθJB, D (SOIC-8) | Typ | 20 | p. 8 |
| 107.0 / 111.2 | °C/W | RθJC(top) / RθJB, D (SOIC-8) | Typ | 20 | p. 8 |
| 115 | ns | Propagation delay tPD-LH | Typ | 22 | p. 12 |
| 125 | °C | Ambient temperature TA | Max | 19 | p. 7 |
| 125 | °C | Ambient temperature TA | Max | 19 | p. 7 |
| 125 | mA | Sink current per output (typical capability) | Typ | 22 | p. 21 |
| 125 | mV | VOH, swing from V+ | Max | 22 | p. 11 |
| 125 | mV | VOL, swing from V− | Max | 22 | p. 11 |
| 125 | mV | VOL, swing from V− | Max | 22 | p. 11 |
| 150 | °C | Junction temperature TJ | Limit | 7 | p. 7 |
| 150 | °C | Junction temperature TJ | Limit | 7 | p. 7 |
| 150 | ns | Propagation delay tPD-LH | Typ | 22 | p. 12 |
| 167.7 | °C/W | RθJA, D (SOIC-8) | Typ | 20 | p. 8 |
| 167.7 | °C/W | RθJA, D (SOIC-8) | Typ | 20 | p. 8 |
| 175 | mV | VOH, swing from V+ | Max | 22 | p. 11 |
| 175 | mV | VOL, swing from V− | Max | 22 | p. 11 |
| 175 | mV | VOL, swing from V− | Max | 22 | p. 11 |
| 200 | V/mV | Large-signal voltage gain AVD | Typ | 22 | p. 11 |
| ±1000 | V | ESD, CDM (JESD22-C101) | Limit | 7 | p. 7 |
| ±1000 | V | ESD, CDM (JESD22-C101) | Limit | 7 | p. 7 |
| ±2000 | V | ESD, HBM (JS-001) | Limit | 7 | p. 7 |
| ±2000 | V | ESD, HBM (JS-001) | Limit | 7 | p. 7 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

### @contrib/comparator::TLV9022_D8

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Supply voltage VS = (V+) − (V−) | -0.3 to 6 | V | p. 7 |
| Input pins IN+, IN− from V− | -0.3 to 6 | V | p. 7 |
| Current into input pins | -10 to 10 | mA | p. 7 |
| Output OUT from V−, open drain | -0.3 to 6 | V | p. 7 |
| Output short-circuit duration (to V− or V+) | 10 | s | p. 7 |
| Junction temperature TJ | 150 | °C | p. 7 |
| Storage temperature Tstg | -65 to 150 | °C | p. 7 |
| ESD, HBM (JS-001) | ±2000 | V | p. 7 |
| ESD, CDM (JESD22-C101) | ±1000 | V | p. 7 |

Notes on p. 7: inputs are diode-clamped to V−, and signals that can swing more than 0.3 V beyond the rails must be limited to 10 mA. Inputs and the open-drain output may be above V+ as long as they stay within -0.3 V to 6 V (p. 7, notes 2 and 3).

### @contrib/comparator::TLV9032_D8

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Supply voltage VS = (V+) − (V−) | -0.3 to 6 | V | p. 7 |
| Input pins IN+, IN− from V− | -0.3 to 6 | V | p. 7 |
| Current into input pins | -10 to 10 | mA | p. 7 |
| Output OUT from V−, push-pull | -0.3 to (V+) + 0.3 | V | p. 7 |
| Output short-circuit duration (to V− or V+) | 10 | s | p. 7 |
| Junction temperature TJ | 150 | °C | p. 7 |
| Storage temperature Tstg | -65 to 150 | °C | p. 7 |
| ESD, HBM (JS-001) | ±2000 | V | p. 7 |
| ESD, CDM (JESD22-C101) | ±1000 | V | p. 7 |

Notes on p. 7: inputs are diode-clamped to V−, and signals that can swing more than 0.3 V beyond the rails must be limited to 10 mA. Inputs may be above V+ and OUT as long as they stay within -0.3 V to 6 V (p. 7, note 2). The push-pull output has an ESD diode to V+ and must not exceed the supply rails (p. 23).

## 8. Pinout and pin description

### @contrib/comparator::TLV9022_D8

D (SOIC-8), Figure 4-3 and Table 4-2 (p. 4). Checked pad by pad against a rendering of p. 4.

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | OUT1 | OUT1 | Output (open drain) | Output of comparator 1 | p. 4, p. 21 |
| 2 | IN1_N | IN1− | Input | Inverting input of comparator 1 | p. 4 |
| 3 | IN1_P | IN1+ | Input | Noninverting input of comparator 1 | p. 4 |
| 4 | V_MINUS | V− | Supply | Negative (low) supply; GND in single-supply use | p. 4, p. 34 |
| 5 | IN2_P | IN2+ | Input | Noninverting input of comparator 2 | p. 4 |
| 6 | IN2_N | IN2− | Input | Inverting input of comparator 2 | p. 4 |
| 7 | OUT2 | OUT2 | Output (open drain) | Output of comparator 2 | p. 4, p. 21 |
| 8 | V_PLUS | V+ | Supply | Positive supply | p. 4 |

Top view: pads 1–4 down the left side from the pin-1 mark, pads 5–8 up the right side, with 8 (V+) across from 1 (p. 4). The SOIC has no exposed pad; the thermal pad in Table 4-2 belongs to the DSG (WSON) package only (p. 4).

### @contrib/comparator::TLV9032_D8

D (SOIC-8), Figure 4-3 and Table 4-2 (p. 4). Checked pad by pad against a rendering of p. 4.

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | OUT1 | OUT1 | Output (push-pull) | Output of comparator 1 | p. 4, p. 22 |
| 2 | IN1_N | IN1− | Input | Inverting input of comparator 1 | p. 4 |
| 3 | IN1_P | IN1+ | Input | Noninverting input of comparator 1 | p. 4 |
| 4 | V_MINUS | V− | Supply | Negative (low) supply; GND in single-supply use | p. 4, p. 34 |
| 5 | IN2_P | IN2+ | Input | Noninverting input of comparator 2 | p. 4 |
| 6 | IN2_N | IN2− | Input | Inverting input of comparator 2 | p. 4 |
| 7 | OUT2 | OUT2 | Output (push-pull) | Output of comparator 2 | p. 4, p. 22 |
| 8 | V_PLUS | V+ | Supply | Positive supply | p. 4 |

Top view: pads 1–4 down the left side from the pin-1 mark, pads 5–8 up the right side, with 8 (V+) across from 1 (p. 4). The SOIC has no exposed pad; the thermal pad in Table 4-2 belongs to the DSG (WSON) package only (p. 4).

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

### @contrib/comparator::TLV9022_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Short-circuit current ISC, sinking | 90 | 100 | — | mA | VS = 5 V | p. 11 |

### @contrib/comparator::TLV9032_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Short-circuit current ISC, sinking | 90 | 100 | — | mA | VS = 5 V | p. 11 |
| Short-circuit current ISC, sourcing | 90 | 100 | — | mA | VS = 5 V (push-pull only) | p. 11 |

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

### @contrib/comparator::TLV9022_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input capacitance, differential CID | — | 2 | — | pF | VCM = VS/2 | p. 11 |
| Input capacitance, common mode CIC | — | 3 | — | pF | VCM = VS/2 | p. 11 |

### @contrib/comparator::TLV9032_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input capacitance, differential CID | — | 2 | — | pF | VCM = VS/2 | p. 11 |
| Input capacitance, common mode CIC | — | 3 | — | pF | VCM = VS/2 | p. 11 |

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

### @contrib/comparator::TLV9022_D8

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VS = (V+) − (V−) | 1.65 | 5.5 | V | p. 7 |
| Input voltage IN+, IN− from V− | -0.2 | 5.7 | V | p. 7 |
| Ambient temperature TA | -40 | 125 | °C | p. 7 |
| Output pull-up voltage (open drain) | 0 | 5.5 | V | p. 21 |
| Recommended pull-up current | 0.1 | 1 | mA | p. 21 |

### @contrib/comparator::TLV9032_D8

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VS = (V+) − (V−) | 1.65 | 5.5 | V | p. 7 |
| Input voltage IN+, IN− from V− | -0.2 | 5.7 | V | p. 7 |
| Ambient temperature TA | -40 | 125 | °C | p. 7 |

## 20. Thermal

### @contrib/comparator::TLV9022_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| RθJA, D (SOIC-8) | — | 167.7 | — | °C/W | Thermal metric | p. 8 |
| RθJC(top) / RθJB, D (SOIC-8) | — | 107.0 / 111.2 | — | °C/W | Thermal metric | p. 8 |

### @contrib/comparator::TLV9032_D8

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| RθJA, D (SOIC-8) | — | 167.7 | — | °C/W | Thermal metric | p. 8 |
| RθJC(top) / RθJB, D (SOIC-8) | — | 107.0 / 111.2 | — | °C/W | Thermal metric | p. 8 |

## 21. Gaps

### @contrib/comparator::TLV9022_D8

The library's pin numbers and names, pin-1 location and land agree with the source (p. 4, p. 69). Where the library goes beyond or differs from the source:

- **Open-drain outputs are typed `output`.** The library types OUT1 and OUT2 as `output`, the same as the push-pull TLV9032. The source says they are open-drain, sink-only and meant to be wired together (p. 21, p. 28, p. 31). An ERC that treats `output` as always driving will flag the wired-OR circuits the source recommends, and nothing in the declaration tells an agent a pull-up is needed. Only the `#[intent]` text ("external pullups required") carries it.

- **"External pullups required" is broader than the source.** The source requires no pull-up on an unused output, which may float or go to V− (p. 21).

- **Solder mask.** The source asks for non-solder-mask-defined openings with 0.07 mm max clearance (p. 69). The soic pad sets no mask expansion, so the clearance depends on the tool default. Paste is not encoded separately; the source stencil equals the pad (p. 70).

- **Courtyard and pin-1 dot** are library additions (`lib/soic/docs/ti-d0008a.md`); the source gives a "pin 1 ID area" only on the body (p. 68).

- **Application note (`docs/tlv90x2-application.md`) check.** Its pin table, supply and temperature range (p. 7), typical timing (p. 12), typical bias and capacitance (p. 11), no-hysteresis (p. 23), unused-input rule (p. 23), 0.1 µF bypass (p. 34), pull-up current (p. 21), addendum date (pp. 38–39) and land pages (pp. 68–69) all agree with the source. It says "Unused outputs may float"; for the TLV9022 the source also allows tying to V− (p. 21).

- **Datasheet inconsistencies:**
  - Quiescent current is "16 µA per channel" in Features and "18 µA per channel" in the Description (p. 1); the table gives 16 µA typ (p. 11).
  - Inputs "can go up to 6V without damage" (p. 1); fault tolerance is "up to 5.5V independent of VS" (p. 22); the recommended input range is up to 5.7 V from V− (p. 7).
  - Typical sink capability is "up to 125 mA" (p. 21); the sink short-circuit current is 90 mA min, 100 mA typ (p. 11).
  - The layout example names the pins 1OUT, 1IN−, 1IN+, GND, 2IN+, 2IN−, 2OUT, VCC (p. 35), and the supply text says VCC (p. 34). These are the same pins as V−/V+ on p. 4.

- **Not stated by the source:** maximum propagation delay, maximum input bias current or input leakage while unpowered, maximum output leakage, VOL at currents other than 4 mA, behaviour during a supply ramp other than the 20 µs typical power-on time (p. 12), and the board behind the RθJA value (p. 8).

- **Ordering:** TLV9022DR is Active, marked TL9022, NiPdAu, MSL 1 at 260 °C, 2500 per reel, pin 1 in quadrant Q1 (p. 38, p. 42). The source has no TLV9022DRG4; the library lists no alternate.

### @contrib/comparator::TLV9032_D8

The library's pin numbers and names, pin-1 location, land and output typing agree with the source (p. 4, p. 22, p. 69). Where the library goes beyond or differs from the source:

- **Solder mask.** The source asks for non-solder-mask-defined openings with 0.07 mm max clearance (p. 69). The soic pad sets no mask expansion, so the clearance depends on the tool default. Paste is not encoded separately; the source stencil equals the pad (p. 70).

- **Courtyard and pin-1 dot** are library additions (`lib/soic/docs/ti-d0008a.md`); the source gives a "pin 1 ID area" only on the body (p. 68).

- **Application note (`docs/tlv90x2-application.md`) check.** Its pin table, supply and temperature range (p. 7), typical timing (p. 12), typical bias and capacitance (p. 11), no-hysteresis (p. 23), unused-input rule (p. 23), 0.1 µF bypass (p. 34), addendum date (pp. 38–39) and land pages (pp. 68–69) all agree with the source. "TLV9032 outputs must not be shorted to rails or other outputs (pages 21-23)" is stricter than the absolute maximum table, which allows a 10 s short to V− or V+ (p. 7); the "never tie" rule is for unused outputs and for output-to-output connections (p. 22).

- **Datasheet inconsistencies:**
  - Quiescent current is "16 µA per channel" in Features and "18 µA per channel" in the Description (p. 1); the table gives 16 µA typ (p. 11).
  - Inputs "can go up to 6V without damage" (p. 1); fault tolerance is "up to 5.5V independent of VS" (p. 22); the recommended input range is up to 5.7 V from V− (p. 7).
  - The layout example names the pins 1OUT, 1IN−, 1IN+, GND, 2IN+, 2IN−, 2OUT, VCC (p. 35), and the supply text says VCC (p. 34). These are the same pins as V−/V+ on p. 4.

- **Not stated by the source:** maximum propagation delay, maximum input bias current or input leakage while unpowered, VOH and VOL at currents other than 4 mA, behaviour during a supply ramp other than the 20 µs typical power-on time (p. 12), and the board behind the RθJA value (p. 8).

- **Ordering:** TLV9032DR is Active, marked TL9032, NiPdAu, MSL 1 at 260 °C, 2500 per reel, pin 1 in quadrant Q1 (p. 39, p. 43). TLV9032DRG4 is also Active with the same package and marking (p. 39); the library lists no alternate.

## 22. Usage notes

### @contrib/comparator::TLV9022_D8

The TLV9022 is a dual comparator with open-drain, sink-only outputs. It runs from 1.65 V to 5.5 V, draws 16 µA typical per comparator, and has a typical 100 ns propagation delay (p. 1, p. 7, p. 11, p. 12). Its inputs are rail-to-rail, go 200 mV beyond both rails, and are fault tolerant: they keep their high impedance between 0 V and 5.5 V even while the supply is off or ramping (p. 22). The output can be pulled up to any voltage from 0 V to 5.5 V, independent of the supply, so it suits level translation and wired-OR (window comparator) use (p. 21, p. 28, p. 31). Choose the push-pull TLV9032 instead when no pull-up is wanted or edge symmetry matters (p. 22, p. 28). It has no internal hysteresis (p. 23), and its timing figures are typical only (p. 12).

**Other electrical characteristics.**

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input offset voltage VOS | -1.5 | ±0.3 | 1.5 | mV | VS = 1.8 V and 5 V, 25 °C | p. 11 |
| Input offset voltage VOS | -2 | — | 2 | mV | VS = 1.8 V and 5 V, -40 °C to 125 °C | p. 11 |
| Offset drift dVIO/dT | — | ±0.5 | — | µV/°C | VS = 1.8 V and 5 V, -40 °C to 125 °C | p. 11 |
| PSRR (open-drain version) | 80 | 95 | — | dB | VS = 1.8 V to 5 V, -40 °C to 125 °C | p. 11 |
| Input bias current IB | — | 5 | — | pA | VCM = VS/2 (typical only) | p. 11 |
| Input offset current IOS | — | 1 | — | pA | VCM = VS/2 | p. 11 |
| Common-mode voltage range | (V−) − 0.2 | — | (V+) + 0.2 | V | VS = 1.8 V and 5 V, -40 °C to 125 °C | p. 11 |
| CMRR | 60 | 70 | — | dB | VS = 5 V, full VCM range, -40 °C to 125 °C | p. 11 |
| CMRR | 50 | 60 | — | dB | VS = 1.8 V, full VCM range, -40 °C to 125 °C | p. 11 |
| Large-signal voltage gain AVD | 50 | 200 | — | V/mV | Open-drain version only | p. 11 |
| VOL, swing from V− | — | 75 | 125 | mV | ISINK = 4 mA, 25 °C | p. 11 |
| VOL, swing from V− | — | — | 175 | mV | ISINK = 4 mA, -40 °C to 125 °C | p. 11 |
| Open-drain output leakage ILKG | — | 100 | — | pA | VPULLUP = V+, 25 °C (typical only) | p. 11 |
| Propagation delay tPD-HL | — | 100 | — | ns | VID = -100 mV, RP = 2.5 kΩ, mid-point to mid-point | p. 12 |
| Propagation delay tPD-LH | — | 150 | — | ns | VID = 100 mV, RP = 2.5 kΩ (open drain) | p. 12 |
| Output fall time, 80% to 20% | — | 3 | — | ns | VID = -100 mV, 5 V | p. 12 |
| Toggle frequency FTOGGLE | — | 3 | — | MHz | VID = 100 mV, RP = 2.5 kΩ, 5 V | p. 12 |
| Power-on time PON | — | 20 | — | µs | VS = 1.8 V and 5 V, VCM = V−, VID = -0.1 V, VPULL-UP = VS/2, RP = 2.5 kΩ | p. 12 |
| Sink current per output (typical capability) | — | 125 | — | mA | All channels together must be < 200 mA | p. 21 |

**Typical application.**

- Bypass V+ with a low-ESR 0.1 µF ceramic capacitor directly between the supply and ground pins (p. 34).

- Single supply: V− to GND. On split supplies the output swings low to V−, not GND (p. 34).

- Each used output needs a pull-up to the logic rail (0 V to 5.5 V, independent of VS). Size it for 100 µA to 1 mA (p. 21); for example, 3.3 V and 10 kΩ gives 0.33 mA. Lower values give faster rising edges but raise VOL and dissipation (p. 21). The datasheet's own timing uses RP = 2.5 kΩ (p. 12).

- Open-drain outputs can be wired together (wired-OR, window comparator) with one shared pull-up (p. 28, p. 31, p. 32).

- Unused channel: leave the output floating or tie it to V− (p. 21). Do not tie its inputs together. Tie them to two valid levels at least 50 mV apart, for example one to GND and the other to V+ directly at the V+ pin (p. 23).

- Low-impedance input sources: add a series resistor that limits clamp current to 10 mA or less (p. 22, p. 23).

- For slow signals add external hysteresis (p. 23). With an open-drain output, the pull-up adds to the feedback resistor; TI recommends a pull-up at least 10 times smaller than the feedback resistor (p. 27).

**Pitfalls.**

- The output only sinks. Without a pull-up it never goes high (p. 21). An agent copying a TLV9032 circuit will get a dead output.

- The pull-up rail is limited to 5.5 V recommended and 6 V absolute from V− (p. 7, p. 21). It cannot pull up to a 12 V or VBUS rail.

- No internal hysteresis: slow or noisy inputs make the output chatter (p. 23, p. 24).

- Timing (100 ns / 150 ns), input bias (5 pA) and output leakage (100 pA) are typical values only, with no maxima (p. 11, p. 12). Do not use them as guaranteed limits. tPD-LH depends on the pull-up and load capacitance (p. 21).

- The "300 µV" headline offset is typical; the guaranteed limit is ±1.5 mV at 25 °C and ±2 mV over temperature (p. 1, p. 11).

- Output state is defined only while at least one input is in the valid input range and the supply is valid; with both inputs out of range the output is random (p. 22).

- Fault tolerance (inputs 0–5.5 V with VS off) is about input impedance. It does not mean the inputs may exceed the absolute 6 V from V− (p. 7, p. 22). Above-range inputs and inputs below V− forward-bias clamps, and bias current rises exponentially (p. 22).

- Total output current of both channels must stay below 200 mA (p. 21).

### @contrib/comparator::TLV9032_D8

The TLV9032 is a dual comparator with push-pull outputs that source and sink current. It runs from 1.65 V to 5.5 V, draws 16 µA typical per comparator, and has typical propagation delays of 100 ns falling and 115 ns rising (p. 1, p. 7, p. 11, p. 12). Its inputs are rail-to-rail, go 200 mV beyond both rails, and are fault tolerant: they keep their high impedance between 0 V and 5.5 V even while the supply is off or ramping (p. 22). Choose it to drive logic, LEDs or MOSFET gates without a pull-up, or where edge symmetry matters, e.g. oscillators (p. 1, p. 22, p. 28). Do not use it where outputs must be wired together or pulled to a different rail than V+: use the open-drain TLV9022 then (p. 22, p. 27). It has no internal hysteresis (p. 23), and its timing figures are typical only (p. 12).

**Other electrical characteristics.**

TLV90x2 electrical characteristics: VS = 5 V, VCM = V−, TA = 25 °C unless stated (p. 11). Switching: VS = 5 V, VCM = VS/2, CL = 15 pF, TA = 25 °C (p. 12).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input offset voltage VOS | -1.5 | ±0.3 | 1.5 | mV | VS = 1.8 V and 5 V, 25 °C | p. 11 |
| Input offset voltage VOS | -2 | — | 2 | mV | VS = 1.8 V and 5 V, -40 °C to 125 °C | p. 11 |
| Offset drift dVIO/dT | — | ±0.5 | — | µV/°C | VS = 1.8 V and 5 V, -40 °C to 125 °C | p. 11 |
| PSRR (push-pull version) | 75 | 95 | — | dB | VS = 1.8 V to 5 V, -40 °C to 125 °C | p. 11 |
| Input bias current IB | — | 5 | — | pA | VCM = VS/2 (typical only) | p. 11 |
| Input offset current IOS | — | 1 | — | pA | VCM = VS/2 | p. 11 |
| Common-mode voltage range | (V−) − 0.2 | — | (V+) + 0.2 | V | VS = 1.8 V and 5 V, -40 °C to 125 °C | p. 11 |
| CMRR | 60 | 70 | — | dB | VS = 5 V, full VCM range, -40 °C to 125 °C | p. 11 |
| CMRR | 50 | 60 | — | dB | VS = 1.8 V, full VCM range, -40 °C to 125 °C | p. 11 |
| VOL, swing from V− | — | 75 | 125 | mV | ISINK = 4 mA, 25 °C | p. 11 |
| VOL, swing from V− | — | — | 175 | mV | ISINK = 4 mA, -40 °C to 125 °C | p. 11 |
| VOH, swing from V+ | — | 75 | 125 | mV | ISOURCE = 4 mA, 25 °C (push-pull only) | p. 11 |
| VOH, swing from V+ | — | — | 175 | mV | ISOURCE = 4 mA, -40 °C to 125 °C (push-pull only) | p. 11 |
| Propagation delay tPD-HL | — | 100 | — | ns | VID = -100 mV, mid-point to mid-point | p. 12 |
| Propagation delay tPD-LH | — | 115 | — | ns | VID = 100 mV (push-pull only) | p. 12 |
| Output fall time, 80% to 20% | — | 3 | — | ns | VID = -100 mV, 5 V | p. 12 |
| Output rise time, 20% to 80% | — | 3 | — | ns | VID = 100 mV, 5 V (push-pull only) | p. 12 |
| Toggle frequency FTOGGLE | — | 3 | — | MHz | VID = 100 mV, 5 V | p. 12 |
| Power-on time PON | — | 20 | — | µs | VS = 1.8 V and 5 V, VCM = V−, VID = -0.1 V, delay from VS/2 to VOUT = 0.1 × VS/2 | p. 12 |
| Sink/source current per output (typical capability) | — | 100 | — | mA | All channels together must be < 200 mA | p. 22 |

**Typical application.**

- Bypass V+ with a low-ESR 0.1 µF ceramic capacitor directly between the supply and ground pins. The push-pull output draws narrow current peaks during transitions, so bypassing matters more than for the open-drain part (p. 34).

- Single supply: V− to GND. On split supplies the output swings low to V−, not GND (p. 34).

- No pull-up is needed; the output swings to V+ and V− (p. 22, p. 31). Its high level is V+, so V+ must equal the receiving logic's supply.

- Never connect an output to another output (p. 22).

- Unused channel: leave the output floating; never tie it to a supply, ground or another output (p. 22). Do not tie its inputs together. Tie them to two valid levels at least 50 mV apart, for example one to GND and the other to V+ directly at the V+ pin (p. 23).

- Low-impedance input sources: add a series resistor that limits clamp current to 10 mA or less (p. 22, p. 23).

- For slow signals add external hysteresis (p. 23); see the inverting and non-inverting networks and Equations 1–6 (pp. 25–27).

**Pitfalls.**

- Outputs cannot be wired-OR'd and cannot be pulled to a rail other than V+ (p. 7, p. 22, p. 23). Window comparators with joined outputs and level shifting to a different rail need the TLV9022 (p. 27, p. 31).

- Tying an unused output to GND or V+ is forbidden, unlike on the TLV9022 (p. 21, p. 22).

- No internal hysteresis: slow or noisy inputs make the output chatter (p. 23, p. 24).

- Timing (100 ns / 115 ns) and input bias (5 pA) are typical values only, with no maxima (p. 11, p. 12). Do not use them as guaranteed limits.

- The "300 µV" headline offset is typical; the guaranteed limit is ±1.5 mV at 25 °C and ±2 mV over temperature (p. 1, p. 11).

- Output state is defined only while at least one input is in the valid input range and the supply is valid; with both inputs out of range the output is random (p. 22).

- Fault tolerance (inputs 0–5.5 V with VS off) is about input impedance. It does not mean the inputs may exceed the absolute 6 V from V− (p. 7, p. 22). Above-range inputs and inputs below V− forward-bias clamps, and bias current rises exponentially (p. 22).

- Total output current of both channels must stay below 200 mA (p. 22). Output short circuits to either rail are rated for only 10 s (p. 7).
