# TMUX1072 2-Channel 2:1 Analog Multiplexer with Overvoltage Detection and Protection (SCDS382C, April 2018, revised August 2019; packaging addendum and pack materials dated 5-Nov-2024; DGS0010A drawing 4221984/A 05/2015)

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "devices": [
    {
      "device": "@contrib/analog-switch::TMUX1072_DGS",
      "parts": [
        "@contrib/analog-switch::SW_TMUX1072DGSR"
      ],
      "identities": [
        {
          "mfr": "Texas Instruments",
          "mpn": "TMUX1072DGSR",
          "lcsc": "C2673257"
        }
      ]
    },
    {
      "device": "@contrib/analog-switch::TMUX1072_RUT",
      "parts": [
        "@contrib/analog-switch::SW_TMUX1072RUTR"
      ],
      "identities": [
        {
          "mfr": "Texas Instruments",
          "mpn": "TMUX1072RUTR",
          "lcsc": "C2673115"
        }
      ]
    }
  ],
  "source": {
    "title": "TMUX1072 2-Channel 2:1 Analog Multiplexer with Overvoltage Detection and Protection",
    "revision": "SCDS382C, April 2018, revised August 2019; packaging addendum and pack materials dated 5-Nov-2024; DGS0010A drawing 4221984/A 05/2015",
    "url": "https://www.ti.com/lit/ds/symlink/tmux1072.pdf",
    "retrieved_from": null,
    "sha256": "a54e8a9336f4ac62fb9a3e1f045499077558bb6ebadaca3004574099c9318a4f",
    "pages": 30,
    "evidence": "docs/ti-tmux1072-scds382c.pdf"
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

### @contrib/analog-switch::TMUX1072_DGS

Page numbers are 1-based PDF page indices. They equal TI's printed page numbers on pp. 1–20. The packaging addendum (p. 21, "Addendum-Page 1"), pack materials (pp. 22–23) and mechanical drawings (pp. 24–29) carry no datasheet page numbers. The URL is the one recorded in `lib/@contrib/analog-switch/docs/README.md` and `tmux1072-application.md`.

The datasheet covers two packages. This note is the 10-pin VSSOP (DGS), which has no OE and no FLT pin (p. 3). The 12-pin UQFN is `SW_TMUX1072RUTR.md`, a separate library device.

### @contrib/analog-switch::TMUX1072_RUT

Page numbers are 1-based PDF page indices. They equal TI's printed page numbers on pp. 1–20. The packaging addendum (p. 21, "Addendum-Page 1"), pack materials (pp. 22–23) and mechanical drawings (pp. 24–29) carry no datasheet page numbers. The URL is the one recorded in `lib/@contrib/analog-switch/docs/README.md` and `tmux1072-application.md`.

The datasheet covers two packages. This note is the 12-pin UQFN (RUT). The 10-pin VSSOP, which has no OE and no FLT, is `SW_TMUX1072DGSR.md`, a separate library device.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

### @contrib/analog-switch::TMUX1072_DGS

- DGS0010A land (p. 25): ten 1.45 × 0.3 mm pads, 0.5 mm pitch, 4.4 mm between row centres, R0.05 corners. Non-solder-mask-defined: 0.05 mm max mask opening around metal. `FP_TI_DGS0010A` matches pad size, pitch and row spacing; it uses square corners and does not encode the mask or the R0.05 radius.

- DGS0010A body (p. 24): 2.9–3.1 mm × 2.9–3.1 mm, 4.75–5.05 mm across the leads, 1.1 mm max height; leads 0.17–0.27 mm wide.

- Stencil: same openings, 0.125 mm stencil (p. 26).

- High-speed routing: equal-length traces no longer than 4 inches, few vias, no stubs, continuous reference plane, keep bypass caps away from signal traces (p. 18).

### @contrib/analog-switch::TMUX1072_RUT

- RUT0012A land (p. 28): twelve 0.7 × 0.2 mm pads with R0.05 corners. Side pads 1–5 and 7–11 at 0.4 mm pitch, rows 1.4 mm apart (centres at ±0.7 mm). End pads 6 and 12 are 0.2 mm wide and 0.7 mm long, oriented perpendicular to their edge, 1.7 mm apart (centres at ±0.85 mm). Non-solder-mask-defined is preferred, with 0.05 mm max mask opening. `FP_TI_RUT0012A` matches these: side pads 0.7 × 0.2 mm at x = ±0.7 mm, y = 0, ±0.4, ±0.8 mm; pads 6 and 12 0.2 × 0.7 mm at (0, +0.85) and (0, -0.85) mm, pad 12 on the pin-1 edge. It uses square corners and does not encode the mask.

- RUT0012A body (p. 27): 1.6–1.8 mm across the side rows, 1.9–2.1 mm along them, 0.55 mm max height; terminals 0.15–0.25 mm wide, 0.4–0.6 mm long. No exposed pad.

- Stencil: same openings, 0.1 mm stencil (p. 29).

- Layout example (p. 19): bypass capacitor next to VCC (pin 9).

- High-speed routing: equal-length traces no longer than 4 inches, few vias, no stubs, continuous reference plane, keep bypass caps away from signal traces (p. 18).

## 3. Supply current, run/active mode

### @contrib/analog-switch::TMUX1072_DGS

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Active supply current ICC | — | 75 | 110 | µA | OE = 0 V; SEL1, SEL2 = 0 V, 1.8 V or VCC; 0 V < VI/O < 3.6 V | p. 5 |
| Supply current during OVP | — | 65 | 98 | µA | OE = 0 V; VI/O > VPOS_THLD | p. 5 |

### @contrib/analog-switch::TMUX1072_RUT

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Active supply current ICC | — | 75 | 110 | µA | OE = 0 V; SEL1, SEL2 = 0 V, 1.8 V or VCC; 0 V < VI/O < 3.6 V | p. 5 |
| Supply current during OVP | — | 65 | 98 | µA | OE = 0 V; VI/O > VPOS_THLD | p. 5 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -100 | mA | Continuous current through GND | Limit | 7 | p. 4 |
| -100 | mA | Continuous current through GND | Limit | 7 | p. 4 |
| -90 | dB | Crosstalk | Typ | 22 | p. 8 |
| -80 | dB | Off isolation | Typ | 22 | p. 8 |
| -65 to 150 | °C | Junction temperature ("operating", as printed) | Limit | 7 | p. 4 |
| -65 to 150 | °C | Junction temperature ("operating", as printed) | Limit | 7 | p. 4 |
| -65 to 150 | °C | Storage temperature | Limit | 7 | p. 4 |
| -65 to 150 | °C | Storage temperature | Limit | 7 | p. 4 |
| -50 | mA | I/O port diode current IK (VIN < 0) | Limit | 7 | p. 4 |
| -50 | mA | I/O port diode current IK (VIN < 0) | Limit | 7 | p. 4 |
| -50 | mA | Logic input clamp current IIK (VI < 0) | Limit | 7 | p. 4 |
| -50 | mA | Logic input clamp current IIK (VI < 0) | Limit | 7 | p. 4 |
| -50 | mA | Analog I/O continuous current (all signal pins) | Min | 19 | p. 4 |
| -50 | mA | Analog I/O continuous current (all signal pins) | Min | 19 | p. 4 |
| -40 | °C | Junction temperature TJ | Min | 19 | p. 4 |
| -40 | °C | Junction temperature TJ | Min | 19 | p. 4 |
| -40 | °C | Operating free-air temperature TA | Min | 19 | p. 4 |
| -40 | °C | Operating free-air temperature TA | Min | 19 | p. 4 |
| -1 | µA | Input high leakage IIH | Min | 22 | p. 6 |
| -1 | µA | Input high leakage IIH | Min | 22 | p. 6 |
| -0.5 to 20 | V | I/O DC voltage, COM1, COM2 | Limit | 7 | p. 4 |
| -0.5 to 20 | V | I/O DC voltage, COM1, COM2 | Limit | 7 | p. 4 |
| -0.5 to 6 | V | Digital input voltage (SEL1, SEL2) | Limit | 7 | p. 4 |
| -0.5 to 6 | V | Digital input voltage (SEL1, SEL2, OE) | Limit | 7 | p. 4 |
| -0.5 to 6 | V | Digital output voltage (FLT) | Limit | 7 | p. 4 |
| -0.5 to 6 | V | I/O DC voltage, NC1, NO1, NC2, NO2 | Limit | 7 | p. 4 |
| -0.5 to 6 | V | I/O DC voltage, NC1, NO1, NC2, NO2 | Limit | 7 | p. 4 |
| -0.5 to 6 | V | Supply voltage VCC | Limit | 7 | p. 4 |
| -0.5 to 6 | V | Supply voltage VCC | Limit | 7 | p. 4 |
| 0 | V | Analog I/O voltage, COM1, COM2 | Min | 19 | p. 4 |
| 0 | V | Analog I/O voltage, COM1, COM2 | Min | 19 | p. 4 |
| 0 | V | Analog I/O voltage, NC1, NO1, NC2, NO2 | Min | 19 | p. 4 |
| 0 | V | Analog I/O voltage, NC1, NO1, NC2, NO2 | Min | 19 | p. 4 |
| 0 | V | Digital input voltage (SEL1, SEL2) | Min | 19 | p. 4 |
| 0 | V | Digital input voltage (SEL1, SEL2, OE) | Min | 19 | p. 4 |
| 0 | V | Digital output voltage (FLT) | Min | 19 | p. 4 |
| 0 | V | Voltage on NC/NO during OVP VCLAMP_V | Min | 22 | p. 7 |
| 0 | V | Voltage on NC/NO during OVP VCLAMP_V | Min | 22 | p. 7 |
| 0.07 | Ω | RON match between channels ΔRON | Typ | 22 | p. 5 |
| 0.07 | Ω | RON match between channels ΔRON | Typ | 22 | p. 5 |
| 0.3 | V | FLT output low VOL | Max | 22 | p. 6 |
| 0.5 | V | Logic input low VIL (SEL1, SEL2) | Max | 22 | p. 6 |
| 0.5 | V | Logic input low VIL (SEL1, SEL2, OE) | Max | 22 | p. 6 |
| 0.5 | Ω | RON match between channels ΔRON | Max | 22 | p. 5 |
| 0.5 | Ω | RON match between channels ΔRON | Max | 22 | p. 5 |
| 0.6 | µs | OVP enable time tEN_OVP | Typ | 22 | p. 7 |
| 0.6 / 1.5 | µs | OVP enable / recovery time | Typ | 22 | p. 7 |
| 0.9 | µs | Switching time tswitch (SEL to output) | Typ | 22 | p. 8 |
| 0.9 | µs | Switching time tswitch (SEL to output) | Typ | 22 | p. 8 |
| 1 | µs | Switching time tswitch (SEL to output) | Max | 22 | p. 8 |
| 1 | µs | Switching time tswitch (SEL to output) | Max | 22 | p. 8 |
| 1 | µs | Turn-off time toff (OE to output) | Typ | 22 | p. 8 |
| 1.2 | GHz | Bandwidth | Typ | 22 | p. 8 |
| 1.2 | GHz | Bandwidth | Typ | 22 | p. 8 |
| 1.2 / 1.4 | pF | COFF, CON | Min | 22 | p. 8 |
| 1.2 / 1.4 | pF | COFF, CON | Min | 22 | p. 8 |
| 1.45 | V | Logic input high VIH (SEL1, SEL2) | Min | 22 | p. 6 |
| 1.45 | V | Logic input high VIH (SEL1, SEL2, OE) | Min | 22 | p. 6 |
| 1.5 | µs | OVP recovery time tREC_OVP | Typ | 22 | p. 7 |
| 1.65 | V | UVLO | Min | 18 | p. 5 |
| 1.65 | V | UVLO | Min | 18 | p. 5 |
| 2 | µA | Input high leakage IIH | Typ | 22 | p. 6 |
| 2 | µA | Input high leakage IIH | Typ | 22 | p. 6 |
| 2 | µA | OFF leakage IOFF, unpowered | Max | 22 | p. 6 |
| 2 | µA | OFF leakage IOFF, unpowered | Max | 22 | p. 6 |
| 2.3 | V | Supply voltage VCC | Min | 19 | p. 4 |
| 2.3 | V | Supply voltage VCC | Min | 19 | p. 4 |
| 2.5 | Ω | RON flatness | Typ | 22 | p. 5 |
| 2.5 | Ω | RON flatness | Typ | 22 | p. 5 |
| 3 | µA | Standby supply current ICC_PD | Typ | 13 | p. 5 |
| 3 | mA | Digital output current IOL (FLT) | Max | 19 | p. 4 |
| 3 | °C | Thermal shutdown hysteresis | Min | 20 | p. 7 |
| 3 | MΩ | Internal pull-down RPD, OE | Typ | 22 | p. 6 |
| 3 | µs | OVP enable time tEN_OVP | Max | 22 | p. 7 |
| 3 / 5 | µs | OVP enable / recovery time | Max | 22 | p. 7 |
| 3.6 | µA | OFF leakage IOFF, powered | Typ | 22 | p. 6 |
| 3.6 | µA | OFF leakage IOFF, powered | Typ | 22 | p. 6 |
| 4.0 | pF | COFF, CON | Typ | 22 | p. 8 |
| 4.0 | pF | COFF, CON | Typ | 22 | p. 8 |
| 5 | µA | Input high leakage IIH | Max | 22 | p. 6 |
| 5 | µA | Input high leakage IIH | Max | 22 | p. 6 |
| 5 | µs | OVP recovery time tREC_OVP | Max | 22 | p. 7 |
| 5.5 | V | Analog I/O voltage, NC1, NO1, NC2, NO2 | Max | 19 | p. 4 |
| 5.5 | V | Analog I/O voltage, NC1, NO1, NC2, NO2 | Max | 19 | p. 4 |
| 5.5 | V | Digital input voltage (SEL1, SEL2) | Max | 19 | p. 4 |
| 5.5 | V | Digital input voltage (SEL1, SEL2, OE) | Max | 19 | p. 4 |
| 5.5 | V | Digital output voltage (FLT) | Max | 19 | p. 4 |
| 5.5 | V | Supply voltage VCC | Max | 19 | p. 4 |
| 5.5 | V | Supply voltage VCC | Max | 19 | p. 4 |
| 5.55 | V | OVP threshold VOVP_TH | Min | 22 | p. 6 |
| 5.55 | V | OVP threshold VOVP_TH | Min | 22 | p. 6 |
| 5.8 | V | OVP threshold VOVP_TH | Typ | 22 | p. 6 |
| 5.8 | V | OVP threshold VOVP_TH | Typ | 22 | p. 6 |
| 6 | MΩ | Internal pull-down RPD, OE | Max | 22 | p. 6 |
| 6 | MΩ | Internal pull-down RPD, SEL1/SEL2 | Typ | 22 | p. 6 |
| 6 | MΩ | Internal pull-down RPD, SEL1/SEL2 | Typ | 22 | p. 6 |
| 6 | Ω | ON resistance RON | Typ | 22 | p. 5 |
| 6 | Ω | ON resistance RON | Typ | 22 | p. 5 |
| 6.0 | V | OVP threshold VOVP_TH | Max | 22 | p. 6 |
| 6.0 | V | OVP threshold VOVP_TH | Max | 22 | p. 6 |
| 6.2 | pF | COFF, CON | Max | 22 | p. 8 |
| 6.2 | pF | COFF, CON | Max | 22 | p. 8 |
| 7 | Ω | RON flatness | Max | 22 | p. 5 |
| 7 | Ω | RON flatness | Max | 22 | p. 5 |
| 8 | pF | Digital input capacitance CI | Typ | 17 | p. 6 |
| 8 | °C | Thermal shutdown hysteresis | Max | 20 | p. 7 |
| 9.6 | V | Voltage on NC/NO during OVP VCLAMP_V | Max | 22 | p. 7 |
| 9.6 | V | Voltage on NC/NO during OVP VCLAMP_V | Max | 22 | p. 7 |
| 10 | µA | Standby supply current ICC_PD | Max | 13 | p. 5 |
| 10 | µA | OFF leakage IOFF, powered | Max | 22 | p. 6 |
| 10 | µA | OFF leakage IOFF, powered | Max | 22 | p. 6 |
| 10 | µA | OFF leakage IOFF, unpowered | Max | 22 | p. 6 |
| 10 | µs | Turn-off time toff (OE to output) | Max | 22 | p. 8 |
| 11.5 | µA | ON leakage ION | Max | 22 | p. 6 |
| 11.5 | µA | ON leakage ION | Max | 22 | p. 6 |
| 12 | MΩ | Internal pull-down RPD, SEL1/SEL2 | Max | 22 | p. 6 |
| 12 | MΩ | Internal pull-down RPD, SEL1/SEL2 | Max | 22 | p. 6 |
| 15 | µA | OFF leakage IOFF, unpowered | Max | 22 | p. 6 |
| 15 | µA | OFF leakage IOFF, unpowered | Max | 22 | p. 6 |
| 18 | V | Analog I/O voltage, COM1, COM2 | Max | 19 | p. 4 |
| 18 | V | Analog I/O voltage, COM1, COM2 | Max | 19 | p. 4 |
| 18 | Ω | ON resistance RON | Max | 22 | p. 5 |
| 18 | Ω | ON resistance RON | Max | 22 | p. 5 |
| 40 | mV | OVP hysteresis | Min | 22 | p. 6 |
| 40 | mV | OVP hysteresis | Min | 22 | p. 6 |
| 50 | mA | Analog I/O continuous current (all signal pins) | Max | 19 | p. 4 |
| 50 | mA | Analog I/O continuous current (all signal pins) | Max | 19 | p. 4 |
| 65 | µA | Supply current during OVP | Typ | 3 | p. 5 |
| 65 | µA | Supply current during OVP | Typ | 3 | p. 5 |
| 75 | µA | Active supply current ICC | Typ | 3 | p. 5 |
| 75 | µA | Active supply current ICC | Typ | 3 | p. 5 |
| 98 | µA | Supply current during OVP | Max | 3 | p. 5 |
| 98 | µA | Supply current during OVP | Max | 3 | p. 5 |
| 100 | mA | Continuous current through VCC | Limit | 7 | p. 4 |
| 100 | mA | Continuous current through VCC | Limit | 7 | p. 4 |
| 100 | mV | OVP hysteresis | Typ | 22 | p. 6 |
| 100 | mV | OVP hysteresis | Typ | 22 | p. 6 |
| 110 | µA | Active supply current ICC | Max | 3 | p. 5 |
| 110 | µA | Active supply current ICC | Max | 3 | p. 5 |
| 125 | °C | Junction temperature TJ | Max | 19 | p. 4 |
| 125 | °C | Junction temperature TJ | Max | 19 | p. 4 |
| 125 | °C | Operating free-air temperature TA | Max | 19 | p. 4 |
| 125 | °C | Operating free-air temperature TA | Max | 19 | p. 4 |
| 127 | °C/W | RθJA, RUT | Typ | 20 | p. 5 |
| 130 | ps | Propagation delay tpd | Typ | 22 | p. 8 |
| 135 | °C | Overtemperature detection threshold TOTD_TH | Min | 22 | p. 7 |
| 135 | °C | Overtemperature detection threshold TOTD_TH | Min | 22 | p. 7 |
| 165 | µA | COM leakage during 18 V fault | Typ | 22 | p. 6 |
| 165 | µA | COM leakage during 18 V fault | Typ | 22 | p. 6 |
| 165 | °C | Overtemperature detection threshold TOTD_TH | Max | 22 | p. 7 |
| 165 | °C | Overtemperature detection threshold TOTD_TH | Max | 22 | p. 7 |
| 175 | °C/W | RθJA, DGS | Typ | 20 | p. 5 |
| 185 | µA | COM leakage during 18 V fault | Max | 22 | p. 6 |
| 185 | µA | COM leakage during 18 V fault | Max | 22 | p. 6 |
| 200 | ps | Propagation delay tpd | Max | 22 | p. 8 |
| 200 | µs | Turn-on time ton (OE to output) | Typ | 22 | p. 8 |
| 250 | µs | Turn-off on supply loss toff_Vcc | Max | 22 | p. 8 |
| 250 | µs | Turn-off on supply loss toff_Vcc | Max | 22 | p. 8 |
| 250 | µs | Turn-on time ton (OE to output) | Max | 22 | p. 8 |
| 300 | mV | OVP hysteresis | Max | 22 | p. 6 |
| 300 | mV | OVP hysteresis | Max | 22 | p. 6 |
| ±1000 | V | ESD, CDM (JESD22-C101) | Limit | 7 | p. 4 |
| ±1000 | V | ESD, CDM (JESD22-C101) | Limit | 7 | p. 4 |
| ±2000 | V | ESD, HBM (JS-001) | Limit | 7 | p. 4 |
| ±2000 | V | ESD, HBM (JS-001) | Limit | 7 | p. 4 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

### @contrib/analog-switch::TMUX1072_DGS

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Supply voltage VCC | -0.5 to 6 | V | p. 4 |
| I/O DC voltage, COM1, COM2 | -0.5 to 20 | V | p. 4 |
| I/O DC voltage, NC1, NO1, NC2, NO2 | -0.5 to 6 | V | p. 4 |
| Digital input voltage (SEL1, SEL2) | -0.5 to 6 | V | p. 4 |
| I/O port diode current IK (VIN < 0) | -50 | mA | p. 4 |
| Logic input clamp current IIK (VI < 0) | -50 | mA | p. 4 |
| Continuous current through VCC | 100 | mA | p. 4 |
| Continuous current through GND | -100 | mA | p. 4 |
| Storage temperature | -65 to 150 | °C | p. 4 |
| Junction temperature ("operating", as printed) | -65 to 150 | °C | p. 4 |
| ESD, HBM (JS-001) | ±2000 | V | p. 4 |
| ESD, CDM (JESD22-C101) | ±1000 | V | p. 4 |

### @contrib/analog-switch::TMUX1072_RUT

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Supply voltage VCC | -0.5 to 6 | V | p. 4 |
| I/O DC voltage, COM1, COM2 | -0.5 to 20 | V | p. 4 |
| I/O DC voltage, NC1, NO1, NC2, NO2 | -0.5 to 6 | V | p. 4 |
| Digital input voltage (SEL1, SEL2, OE) | -0.5 to 6 | V | p. 4 |
| Digital output voltage (FLT) | -0.5 to 6 | V | p. 4 |
| I/O port diode current IK (VIN < 0) | -50 | mA | p. 4 |
| Logic input clamp current IIK (VI < 0) | -50 | mA | p. 4 |
| Continuous current through VCC | 100 | mA | p. 4 |
| Continuous current through GND | -100 | mA | p. 4 |
| Storage temperature | -65 to 150 | °C | p. 4 |
| Junction temperature ("operating", as printed) | -65 to 150 | °C | p. 4 |
| ESD, HBM (JS-001) | ±2000 | V | p. 4 |
| ESD, CDM (JESD22-C101) | ±1000 | V | p. 4 |

## 8. Pinout and pin description

### @contrib/analog-switch::TMUX1072_DGS

DGS (VSSOP-10), top view: pin 1 upper left, pins 1–5 down the left side, pins 6–10 up the right side, pin 10 opposite pin 1 (p. 3).

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | SEL1 | SEL1 | Input | Switch select 1: low COM1–NC1, high COM1–NO1; internal pull-down | p. 3, p. 16 |
| 2 | NO1 | NO1 | I/O | Signal path NO1 (normally open) | p. 3 |
| 3 | GND | GND | Ground | Ground | p. 3 |
| 4 | NO2 | NO2 | I/O | Signal path NO2 | p. 3 |
| 5 | SEL2 | SEL2 | Input | Switch select 2: low COM2–NC2, high COM2–NO2; internal pull-down | p. 3, p. 16 |
| 6 | COM2 | COM2 | I/O | Common signal path 2; 18 V OVP | p. 3 |
| 7 | NC2 | NC2 | I/O | Signal path NC2 (normally closed, not "no connect") | p. 3 |
| 8 | VCC | VCC | Power | Supply | p. 3 |
| 9 | NC1 | NC1 | I/O | Signal path NC1 (normally closed) | p. 3 |
| 10 | COM1 | COM1 | I/O | Common signal path 1; 18 V OVP | p. 3 |

Checked pad by pad against the DGS pinout and the Pin Functions table (p. 3); all ten agree. The package has no exposed pad (p. 24).

### @contrib/analog-switch::TMUX1072_RUT

RUT (UQFN-12), top view: pin 1 SEL1 upper left, pins 1–5 down the left side, pin 6 OE centred on the bottom edge, pins 7–11 up the right side, pin 12 FLT centred on the top edge (p. 3; same arrangement in the land pattern, p. 28).

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | SEL1 | SEL1 | Input | Switch select 1: low COM1–NC1, high COM1–NO1; internal pull-down | p. 3, p. 16 |
| 2 | NO1 | NO1 | I/O | Signal path NO1 (normally open) | p. 3 |
| 3 | GND | GND | Ground | Ground | p. 3 |
| 4 | NO2 | NO2 | I/O | Signal path NO2 | p. 3 |
| 5 | SEL2 | SEL2 | Input | Switch select 2: low COM2–NC2, high COM2–NO2; internal pull-down | p. 3, p. 16 |
| 6 | OE_N | OE (overbar, active low) | Input | Output enable: low enables, high puts COM1 and COM2 in high-Z; internal pull-down | p. 3, p. 6, p. 16 |
| 7 | COM2 | COM2 | I/O | Common signal path 2; 18 V OVP | p. 3 |
| 8 | NC2 | NC2 | I/O | Signal path NC2 (normally closed, not "no connect") | p. 3 |
| 9 | VCC | VCC | Power | Supply | p. 3 |
| 10 | NC1 | NC1 | I/O | Signal path NC1 (normally closed) | p. 3 |
| 11 | COM1 | COM1 | I/O | Common signal path 1; 18 V OVP | p. 3 |
| 12 | FLT_N | FLT (overbar, active low) | Output, open drain | Fault: low on overvoltage or overtemperature; may float or go to ground if unused | p. 3, p. 15 |

Checked pad by pad against the RUT pinout and the Pin Functions table (p. 3); all twelve agree. The package has no exposed pad (p. 27).

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

### @contrib/analog-switch::TMUX1072_RUT

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Standby supply current ICC_PD | — | 3 | 10 | µA | OE = 1.8 V or VCC; SEL = 0 V, 1.8 V or VCC | p. 5 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

### @contrib/analog-switch::TMUX1072_DGS

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Digital input capacitance CI | — | 8 | — | pF | f = 1 MHz; by design | p. 6 |

## 18. Supply voltage

### @contrib/analog-switch::TMUX1072_DGS

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| UVLO | 1.65 | — | — | V | VCC rising and falling (only a minimum is printed) | p. 5 |

### @contrib/analog-switch::TMUX1072_RUT

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| UVLO | 1.65 | — | — | V | VCC rising and falling (only a minimum is printed) | p. 5 |

## 19. Recommended operating conditions

### @contrib/analog-switch::TMUX1072_DGS

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VCC | 2.3 | 5.5 | V | p. 4 |
| Analog I/O voltage, COM1, COM2 | 0 | 18 | V | p. 4 |
| Analog I/O voltage, NC1, NO1, NC2, NO2 | 0 | 5.5 | V | p. 4 |
| Analog I/O continuous current (all signal pins) | -50 | 50 | mA | p. 4 |
| Digital input voltage (SEL1, SEL2) | 0 | 5.5 | V | p. 4 |
| Operating free-air temperature TA | -40 | 125 | °C | p. 4 |
| Junction temperature TJ | -40 | 125 | °C | p. 4 |

The 18 V COM range is the protected range: above VOVP_TH (5.55–6.0 V) the switch is open (p. 6, p. 15). Signals pass only up to 5.5 V (p. 1).

### @contrib/analog-switch::TMUX1072_RUT

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VCC | 2.3 | 5.5 | V | p. 4 |
| Analog I/O voltage, COM1, COM2 | 0 | 18 | V | p. 4 |
| Analog I/O voltage, NC1, NO1, NC2, NO2 | 0 | 5.5 | V | p. 4 |
| Analog I/O continuous current (all signal pins) | -50 | 50 | mA | p. 4 |
| Digital input voltage (SEL1, SEL2, OE) | 0 | 5.5 | V | p. 4 |
| Digital output voltage (FLT) | 0 | 5.5 | V | p. 4 |
| Digital output current IOL (FLT) | — | 3 | mA | p. 4 |
| Operating free-air temperature TA | -40 | 125 | °C | p. 4 |
| Junction temperature TJ | -40 | 125 | °C | p. 4 |

The 18 V COM range is the protected range: above VOVP_TH (5.55–6.0 V) the switch is open (p. 6, p. 15). Signals pass only up to 5.5 V (p. 1).

## 20. Thermal

### @contrib/analog-switch::TMUX1072_DGS

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| RθJA, DGS | — | 175 | — | °C/W | Thermal metric | p. 5 |

### @contrib/analog-switch::TMUX1072_RUT

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Thermal shutdown hysteresis | 3 | — | 8 | °C | By design | p. 7 |
| RθJA, RUT | — | 127 | — | °C/W | Thermal metric | p. 5 |

## 21. Gaps

### @contrib/analog-switch::TMUX1072_DGS

The library's pin numbers, names and pin 1 location agree with p. 3, and `FP_TI_DGS0010A` matches the land on p. 25. Points that differ from or go beyond the source:

- **Behaviour of the missing OE.** The datasheet does not say how OE is tied inside the DGS package. The function table needs OE low to connect anything (p. 16). The DGS pinout has no OE (p. 3), and the supply and leakage tests that use OE were not run on DGS (p. 5 note 1, p. 6 note 2). That DGS is always enabled is implied, not stated.

- **OVP and overtemperature detection on DGS.** The source does not say whether DGS keeps over-temperature detection or any behaviour beyond OVP, since FLT is not bonded out (p. 3, p. 15).

- **Library pin requirements.** SEL1 and SEL2 are `required`, although the source says no external components are needed on the logic pins because of internal pull-downs (p. 17). All signal pins are `required`; the source only recommends 50 Ω to ground for unused ones (p. 17).

- **Datasheet inconsistencies.**
  - The revision history says the feature changed from "0-V to 18-V OVP" to "0-V to 6-V OVP on common pins" (p. 2). Page 1 still lists "18-V Overvoltage protection (OVP) on common pins" and "6-V overvoltage ... detection" (p. 1), and the ROC allows COM up to 18 V (p. 4).
  - Insertion loss is given at "f = TBD MHz" (p. 8).
  - UVLO has only a minimum of 1.65 V, no maximum (p. 5).
  - Absolute maximum junction temperature is labelled "Operating Junction Temperature", -65 °C to 150 °C, while the ROC gives -40 °C to 125 °C (p. 4).
  - The ICC-during-OVP condition names "VPOS_THLD", which is not otherwise defined; the threshold elsewhere is VOVP_TH (p. 5, p. 6).

- **Footprint details not encoded.** Corner radius R0.05 and the NSMD mask clearance (p. 25) are not in the library land. The 7.85 × 3.6 mm courtyard is a library margin; the source gives none.

- **Lead finish.** The addendum lists TMUX1072DGSR lead finish as "NIPDAUAG | SN" and TMUX1072DGSR.A as "SN" (p. 21). Which finish a reel carries is not established. Marking is 1A9 (p. 21).

- **`tmux1072-application.md`** agrees with the pages it cites. It gives the signal current limit as "+/-50 mA" (p. 4) and calls 9.6 V the OVP exposure (p. 7); both match.

- **Not stated:** a DGS-specific standby current, maximum COM capacitance at frequencies other than 240 MHz, behaviour between 0 V and the UVLO level, and RON over the 0–5.5 V range above VCC.

### @contrib/analog-switch::TMUX1072_RUT

The library's pin numbers, names and pin 1 location agree with p. 3, and `FP_TI_RUT0012A` matches the land on p. 28 pad by pad, including the end-terminal positions. Points that differ from or go beyond the source:

- **FLT typed `output`.** The library declares `FLT_N` as `[output]`. The source calls it an open-drain output (p. 3, p. 15, p. 17). An ERC that treats `output` as push-pull will flag a wired-OR fault line and will not ask for the pull-up.

- **Library pin requirements.** `OE_N`, `SEL1` and `SEL2` are `required`, although each has an internal pull-down and the source says no external components are needed on the logic pins (p. 17). All signal pins are `required`; the source only recommends 50 Ω to ground for unused ones (p. 17).

- **Datasheet inconsistencies.**
  - The revision history says the feature changed from "0-V to 18-V OVP" to "0-V to 6-V OVP on common pins" (p. 2). Page 1 still lists "18-V Overvoltage protection (OVP) on common pins" and "6-V overvoltage ... detection" (p. 1), and the ROC allows COM up to 18 V (p. 4).
  - Insertion loss is given at "f = TBD MHz" (p. 8).
  - UVLO has only a minimum of 1.65 V, no maximum (p. 5).
  - Absolute maximum junction temperature is labelled "Operating Junction Temperature", -65 °C to 150 °C, while the ROC gives -40 °C to 125 °C (p. 4).
  - The ICC-during-OVP condition names "VPOS_THLD", which is not otherwise defined; the threshold elsewhere is VOVP_TH (p. 5, p. 6).
  - The thermal shutdown hysteresis is specified (p. 7), but the source does not say whether the switch shuts down on over-temperature or only flags it on FLT (p. 15).

- **Footprint details not encoded.** Corner radius R0.05 and the NSMD mask clearance (p. 28) are not in the library land. The 2.6 × 3.8 mm courtyard is a library margin; the source gives none.

- **Pin 1 in tape.** Pin 1 is in quadrant Q1 (p. 22).

- **`tmux1072-application.md`** agrees with the pages it cites (pp. 3–8, 14–18, 21, 25, 28). One wording point: it says OE high "disconnects both channels"; the source says COM1 and COM2 go high-Z (p. 16).

- **Not stated:** the external pull-up value for a disabled start-up, FLT state while VCC is below UVLO, behaviour between 0 V and the UVLO level, and RON over the 0–5.5 V range above VCC.

## 22. Usage notes

### @contrib/analog-switch::TMUX1072_DGS

The TMUX1072 is a bidirectional 2-channel, 2:1 (or 1:2) analog switch for signals from 0 V to 5.5 V, including above VCC, on a 2.3–5.5 V supply (p. 1, p. 4). Its COM pins tolerate up to 18 V: above about 5.8 V the switch opens to protect what is behind it, also with VCC = 0 V (p. 6, p. 15). RON is 6 Ω typ, 18 Ω max; bandwidth is 1.2 GHz typ (p. 5, p. 8). Each channel has its own select (SEL1, SEL2); low selects NC, high selects NO (p. 16). In this DGS package the fault indicator and the output enable are not bonded out, so an overvoltage event is not reported and the switch cannot be disabled (p. 3). Use the RUT package if you need either. Continuous signal current is ±50 mA (p. 4): it is a signal switch, not a power-path switch.

**Other electrical characteristics.**

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| ON resistance RON | — | 6 | 18 | Ω | VI/O = 0 V to VCC, ISINK = 8 mA | p. 5 |
| RON match between channels ΔRON | — | 0.07 | 0.5 | Ω | VI/O = 0 V to VCC, ISINK = 8 mA | p. 5 |
| RON flatness | — | 2.5 | 7 | Ω | VI/O = 0 V to VCC, ISINK = 8 mA | p. 5 |
| OFF leakage IOFF, powered | — | 3.6 | 10 | µA | VCOM = 0–5.5 V, VCC = 2.3–5.5 V, VNC/VNO = 5.5 V or 0 V (not tested on COM pins for DGS, note 2) | p. 6 |
| OFF leakage IOFF, unpowered | — | — | 15 | µA | VCOM = 5.5 V, VCC = 0 V, VNC/VNO = 5.5 V | p. 6 |
| OFF leakage IOFF, unpowered | — | — | 10 | µA | VCOM = 3.6 V, VCC = 0 V, VNC/VNO = 3.6 V | p. 6 |
| OFF leakage IOFF, unpowered | — | — | 2 | µA | VCOM = 1 V, VCC = 0 V, VNC/VNO = 1 V | p. 6 |
| COM leakage during 18 V fault | — | 165 | 185 | µA | VCOM = 18 V, VCC = 0 V or 5.5 V, VNC/VNO = 0 V | p. 6 |
| ON leakage ION | — | — | 11.5 | µA | VCOM = 0–5.5 V, VCC = 2.3–5.5 V, NC/NO high-Z | p. 6 |
| Logic input high VIH (SEL1, SEL2) | 1.45 | — | — | V | — | p. 6 |
| Logic input low VIL (SEL1, SEL2) | — | — | 0.5 | V | — | p. 6 |
| Input high leakage IIH | -1 | 2 | 5 | µA | SEL = 1.8 V or VCC | p. 6 |
| Internal pull-down RPD, SEL1/SEL2 | — | 6 | 12 | MΩ | — | p. 6 |
| OVP threshold VOVP_TH | 5.55 | 5.8 | 6.0 | V | COM pins | p. 6 |
| OVP hysteresis | 40 | 100 | 300 | mV | By design | p. 6 |
| Overtemperature detection threshold TOTD_TH | 135 | — | 165 | °C | By design | p. 7 |
| Voltage on NC/NO during OVP VCLAMP_V | 0 | — | 9.6 | V | VCOM = 0 to 18 V, 100 ns edges, RL open (9.0 V with RL = 50 Ω); by design | p. 7 |
| OVP enable / recovery time | — | 0.6 / 1.5 | 3 / 5 | µs | RPU = 10 kΩ on FLT, CL = 35 pF (FLT exists on RUT only); by design | p. 7 |
| COFF, CON | 1.2 / 1.4 | 4.0 | 6.2 | pF | f = 240 MHz; by design | p. 8 |
| Bandwidth | — | 1.2 | — | GHz | RL = 50 Ω; by design | p. 8 |
| Off isolation | — | -80 | — | dB | RL = 50 Ω, CL = 5 pF, f = 100 kHz (-22 dB at 240 MHz) | p. 8 |
| Crosstalk | — | -90 | — | dB | RL = 50 Ω, CL = 5 pF, f = 100 kHz | p. 8 |
| Switching time tswitch (SEL to output) | — | 0.9 | 1 | µs | VNC = 0.8 V | p. 8 |
| Turn-off on supply loss toff_Vcc | — | — | 250 | µs | VCC ramp 2.3 V to 0 V in 250 µs | p. 8 |
| Propagation delay tpd | — | 130 | 200 | ps | RL = 50 Ω, CL = 5 pF; by design | p. 8 |

**Typical application.**

- 100 nF bypass capacitor as close to VCC as possible (p. 17, p. 18).

- SEL1 and SEL2 have internal pull-downs (6 MΩ typ), so no external resistors are needed; left low they select NC1 and NC2 (p. 6, p. 17).

- TI recommends tying unused signal pins to ground through 50 Ω to prevent reflections (p. 17).

- Function: SELx low connects COMx to NCx; SELx high connects COMx to NOx (p. 16). The two channels are independent, so the part can cross-switch (p. 17).

- Put the side that may see a fault (connector, bus) on COM1/COM2; only COM has OVP (p. 14).

**Pitfalls.**

- `NC1`/`NC2` are the normally-closed throws, not no-connect pins (p. 3). Do not leave them unrouted by mistake.

- This package cannot be disabled and does not report faults: OE and FLT exist only on RUT (p. 3). The supply and leakage specs that need OE or FLT were not tested on DGS (p. 5 note 1, p. 6 note 2).

- NC/NO pins are rated only to 6 V absolute, 5.5 V operating (p. 4). Never put a fault-exposed node on them.

- During an 18 V COM transient NC/NO may still see up to 9.6 V (p. 7). OVP is not a low-voltage clamp for what sits behind the switch.

- ±50 mA continuous on each signal pin (p. 4). Do not route a power rail through it.

- Logic thresholds are 1.45 V / 0.5 V (p. 6). 1.8 V logic works; a slow or mid-rail SEL is undefined.

### @contrib/analog-switch::TMUX1072_RUT

The TMUX1072 is a bidirectional 2-channel, 2:1 (or 1:2) analog switch for signals from 0 V to 5.5 V, including above VCC, on a 2.3–5.5 V supply (p. 1, p. 4). Its COM pins tolerate up to 18 V: above about 5.8 V the switch opens to protect what is behind it, also with VCC = 0 V (p. 6, p. 15). Over-voltage and over-temperature events pull the open-drain FLT pin low (p. 15). OE is active low with an internal pull-down, so the switch is enabled by default; OE high puts both channels in high-Z (p. 3, p. 16, p. 17). RON is 6 Ω typ, 18 Ω max; bandwidth is 1.2 GHz typ (p. 5, p. 8). Continuous signal current is ±50 mA (p. 4): it is a signal switch, not a power-path switch.

**Other electrical characteristics.**

TA = -40 °C to 125 °C, VCC = 2.3 V to 5.5 V; typical values at VCC = 3.3 V, TA = 25 °C, unless stated (p. 5).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| ON resistance RON | — | 6 | 18 | Ω | VI/O = 0 V to VCC, ISINK = 8 mA | p. 5 |
| RON match between channels ΔRON | — | 0.07 | 0.5 | Ω | VI/O = 0 V to VCC, ISINK = 8 mA | p. 5 |
| RON flatness | — | 2.5 | 7 | Ω | VI/O = 0 V to VCC, ISINK = 8 mA | p. 5 |
| OFF leakage IOFF, powered | — | 3.6 | 10 | µA | VCOM = 0–5.5 V, VCC = 2.3–5.5 V, VNC/VNO = 5.5 V or 0 V | p. 6 |
| OFF leakage IOFF, unpowered | — | — | 15 | µA | VCOM = 5.5 V, VCC = 0 V, VNC/VNO = 5.5 V | p. 6 |
| OFF leakage IOFF, unpowered | — | — | 2 | µA | VCOM = 1 V, VCC = 0 V, VNC/VNO = 1 V | p. 6 |
| COM leakage during 18 V fault | — | 165 | 185 | µA | VCOM = 18 V, VCC = 0 V or 5.5 V, VNC/VNO = 0 V | p. 6 |
| ON leakage ION | — | — | 11.5 | µA | VCOM = 0–5.5 V, VCC = 2.3–5.5 V, NC/NO high-Z | p. 6 |
| Logic input high VIH (SEL1, SEL2, OE) | 1.45 | — | — | V | — | p. 6 |
| Logic input low VIL (SEL1, SEL2, OE) | — | — | 0.5 | V | — | p. 6 |
| FLT output low VOL | — | — | 0.3 | V | IOL = 3 mA | p. 6 |
| Input high leakage IIH | -1 | 2 | 5 | µA | SEL1, SEL2, OE = 1.8 V or VCC | p. 6 |
| Internal pull-down RPD, SEL1/SEL2 | — | 6 | 12 | MΩ | — | p. 6 |
| Internal pull-down RPD, OE | — | 3 | 6 | MΩ | — | p. 6 |
| OVP threshold VOVP_TH | 5.55 | 5.8 | 6.0 | V | COM pins | p. 6 |
| OVP hysteresis | 40 | 100 | 300 | mV | By design | p. 6 |
| Overtemperature detection threshold TOTD_TH | 135 | — | 165 | °C | By design | p. 7 |
| Voltage on NC/NO during OVP VCLAMP_V | 0 | — | 9.6 | V | VCOM = 0 to 18 V, 100 ns edges, RL open, OE = 0 V (9.0 V with RL = 50 Ω); by design | p. 7 |
| OVP enable time tEN_OVP | — | 0.6 | 3 | µs | RPU = 10 kΩ to VCC on FLT, CL = 35 pF; by design | p. 7 |
| OVP recovery time tREC_OVP | — | 1.5 | 5 | µs | RPU = 10 kΩ to VCC on FLT, CL = 35 pF; by design | p. 7 |
| COFF, CON | 1.2 / 1.4 | 4.0 | 6.2 | pF | f = 240 MHz; by design | p. 8 |
| Bandwidth | — | 1.2 | — | GHz | RL = 50 Ω; by design | p. 8 |
| Switching time tswitch (SEL to output) | — | 0.9 | 1 | µs | VNC = 0.8 V | p. 8 |
| Turn-on time ton (OE to output) | — | 200 | 250 | µs | VNC = 0.8 V, RL = 50 Ω, CL = 5 pF | p. 8 |
| Turn-off time toff (OE to output) | — | 1 | 10 | µs | VNC = 0.8 V, RL = 50 Ω, CL = 5 pF | p. 8 |
| Turn-off on supply loss toff_Vcc | — | — | 250 | µs | VCC ramp 2.3 V to 0 V in 250 µs | p. 8 |

**Typical application.**

- 100 nF bypass capacitor as close to VCC as possible (p. 17, p. 18).

- SEL1, SEL2 and OE have internal pull-downs, so no external resistors are needed: by default NC1 and NC2 are selected and the switch is enabled once VCC is applied (p. 17).

- To start disabled, pull OE high externally. The source does not size this resistor; the internal pull-down is 3 MΩ typ, 6 MΩ max (p. 6).

- FLT is open drain and needs an external pull-up to report faults; the timing specs use 10 kΩ to VCC (p. 7, p. 17). If unused, leave FLT floating or tie it to ground (p. 3, p. 17). Sink at most 3 mA (p. 4).

- TI recommends tying unused signal pins to ground through 50 Ω to prevent reflections (p. 17).

- Function table: OE high gives COM1, COM2 high-Z; OE low with SELx low connects COMx to NCx, SELx high connects COMx to NOx (p. 16).

- Put the side that may see a fault (connector, bus) on COM1/COM2; only COM has OVP (p. 14).

**Pitfalls.**

- OE is active low with a pull-down (p. 3, p. 17). An unconnected OE enables the switch at power-up; it does not isolate.

- `NC1`/`NC2` are the normally-closed throws, not no-connect pins (p. 3).

- OE to output turn-on is 200 µs typ, 250 µs max (p. 8). Do not expect a fast enable.

- NC/NO pins are rated only to 6 V absolute, 5.5 V operating (p. 4). Never put a fault-exposed node on them.

- During an 18 V COM transient NC/NO may still see up to 9.6 V (p. 7). OVP is not a low-voltage clamp.

- ±50 mA continuous on each signal pin (p. 4). Do not route a power rail through it.

- The two packages have different pin numbers from pin 6 on (COM2 is 7 on RUT, 6 on DGS; p. 3). Do not swap footprints between the parts.
