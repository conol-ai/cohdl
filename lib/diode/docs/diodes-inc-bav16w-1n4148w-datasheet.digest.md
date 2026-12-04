# 1N4148W-7-F — small-signal fast switching diode, SOD-123

```json
{
  "schema": "pdf-digest/1",
  "class": "diode/tvs",
  "device": "diode::Diode_1N4148",
  "parts": [
    "diode::D_1N4148W"
  ],
  "identities": [
    {
      "mfr": "Diodes Inc",
      "mpn": "1N4148W-7-F",
      "lcsc": "C83528"
    }
  ],
  "source": {
    "title": "BAV16W/1N4148W Surface-Mount Fast Switching Diode",
    "revision": "DS30086 Rev. 31-2, 2024-09-02",
    "url": "https://www.diodes.com/assets/Datasheets/BAV16W_1N4148W.pdf",
    "retrieved_from": null,
    "sha256": "39c16a6888bdab22418e93e17182174aad763a66957a4632e70c944194e3fc08",
    "pages": 5,
    "evidence": "docs/diodes-inc-bav16w-1n4148w-datasheet.pdf"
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

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Suggested SOD123 lands: X = 0.900 mm, Y = 0.950 mm, X1 = 4.050 mm (p. 4). `FP_D_SOD_123` matches these values (pads 0.9 x 0.95 mm at ±1.575 mm).

- Package body: E = 2.55-2.85 mm, He = 3.55-3.85 mm, D = 1.40-1.70 mm, A = 1.00-1.35 mm (p. 4).

- The 400 mW / 315 °C/W figures assume 2" x 2" pads with 3 oz copper (Note 5, p. 2). The source gives no rating for the suggested small lands.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 | °C | Operating and storage temperature TJ, TSTG | Min | 19 | p. 2 |
| 0.715 | V | Forward voltage VFM | Max | 22 | p. 2 |
| 0.855 | V | Forward voltage VFM | Max | 22 | p. 2 |
| 1.0 | A | Non-repetitive peak forward surge current IFSM, t = 1.0 s | Limit | 7 | p. 2 |
| 1.0 | µA | Peak reverse current IRM | Max | 9 | p. 2 |
| 1.0 | V | Forward voltage VFM | Max | 22 | p. 2 |
| 1.25 | V | Forward voltage VFM | Max | 22 | p. 2 |
| 2.0 | A | Non-repetitive peak forward surge current IFSM, t = 1.0 µs | Limit | 7 | p. 2 |
| 2.0 | pF | Total capacitance CT | Max | 9 | p. 2 |
| 4.0 | ns | Reverse recovery time tRR | Max | 9 | p. 2 |
| 25 | nA | Peak reverse current IRM | Max | 9 | p. 2 |
| 30 | µA | Peak reverse current IRM | Max | 9 | p. 2 |
| 50 | µA | Peak reverse current IRM | Max | 9 | p. 2 |
| 71 | V | RMS reverse voltage VR(RMS) | Limit | 7 | p. 2 |
| 100 | V | Repetitive peak / working peak / DC reverse voltage VRRM, VRWM, VR | Limit | 7 | p. 2 |
| 100 | V | Reverse breakdown voltage V(BR)R | Min | 9 | p. 2 |
| +150 | °C | Operating and storage temperature TJ, TSTG | Max | 19 | p. 2 |
| 300 | mA | Forward continuous current IFM | Limit | 7 | p. 2 |
| 315 | °C/W | Thermal resistance RθJA | Typ | 20 | p. 2 |
| 400 | mW | Power dissipation PD (Note 5 mounting, TA = 25 °C) | Limit | 7 | p. 2 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Repetitive peak / working peak / DC reverse voltage VRRM, VRWM, VR | 100 | V | p. 2 |
| RMS reverse voltage VR(RMS) | 71 | V | p. 2 |
| Forward continuous current IFM | 300 | mA | p. 2 |
| Non-repetitive peak forward surge current IFSM, t = 1.0 µs | 2.0 | A | p. 2 |
| Non-repetitive peak forward surge current IFSM, t = 1.0 s | 1.0 | A | p. 2 |
| Power dissipation PD (Note 5 mounting, TA = 25 °C) | 400 | mW | p. 2 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | Cathode | Cathode (band end) | passive | Cathode, marked by the package band | p. 1 |
| 2 | Anode | Anode (unmarked end) | passive | Anode | p. 1 |

## 9. Diode/TVS reverse ratings

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Reverse breakdown voltage V(BR)R | 100 | | | V | IR = 1.0 µA, pulse test, TA = 25 °C | p. 2 |
| Peak reverse current IRM | | | 25 | nA | VR = 20 V, TA = 25 °C | p. 2 |
| Peak reverse current IRM | | | 1.0 | µA | VR = 75 V, TA = 25 °C | p. 2 |
| Peak reverse current IRM | | | 30 | µA | VR = 25 V, TJ = 150 °C | p. 2 |
| Peak reverse current IRM | | | 50 | µA | VR = 75 V, TJ = 150 °C | p. 2 |
| Total capacitance CT | | | 2.0 | pF | VR = 0, f = 1.0 MHz | p. 2 |
| Reverse recovery time tRR | | | 4.0 | ns | IF = IR = 10 mA, IRR = 0.1 x IR, RL = 100 Ω | p. 2 |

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

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating and storage temperature TJ, TSTG | -55 | +150 | °C | p. 2 |

## 20. Thermal

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Thermal resistance RθJA | | 315 | | °C/W | Single "Value", no min/max; Note 5 mounting (2" x 2" pads, 3 oz copper, FR-4) | p. 2 |

## 21. Gaps

- No recommended operating conditions table exists. The only temperature row is the combined operating and storage range from Thermal Characteristics (p. 2).

- The ratings and characteristics tables are shared by BAV16W and 1N4148W, with no per-part columns (p. 2). The values above apply to 1N4148W only to the extent the datasheet does not distinguish them.

- No typical values are given for VF, IR, CT or tRR. Only maxima are given, plus typical curves (pp. 2-3).

- Marking code "T4" is listed without saying which of the two part numbers carries it (p. 1).

- Not given: RθJA or PD for the suggested minimum-pad layout, junction-to-case/lead resistance, ESD rating, forward recovery time.

## 22. Usage notes

The 1N4148W-7-F is a 100 V, 300 mA silicon switching diode in SOD123, sold on 3,000-piece tape and reel (p. 1). Choose it for fast signal switching, clamping and steering. Its reverse recovery is 4.0 ns max and its capacitance 2.0 pF max (p. 2). It is not a rectifier or power diode: the 400 mW dissipation rating assumes very large copper pads (p. 2).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Forward voltage VFM | | | 0.715 | V | IF = 1.0 mA | p. 2 |
| Forward voltage VFM | | | 0.855 | V | IF = 10 mA | p. 2 |
| Forward voltage VFM | | | 1.0 | V | IF = 50 mA | p. 2 |
| Forward voltage VFM | | | 1.25 | V | IF = 150 mA | p. 2 |

**Typical application.**

- The source asks for no external parts and gives no application circuit (pp. 1-5).

- Signal switching, steering and clamping up to 100 V reverse (p. 2). Budget 0.715 V at 1 mA up to 1.25 V at 150 mA forward drop (p. 2).

- Use the typical forward curves (Figure 2) and reverse-leakage curves vs. temperature (Figure 3) for estimates. Do not design to them: they are typical only (p. 3).

**Pitfalls.**

- Polarity: the cathode is the band end (p. 1). Library pad 1 is Cathode. The datasheet does not number the pads, so check orientation against the band, not against pin numbers from another SOD-123 vendor.

- Derating: Figure 1 holds PD = 400 mW up to TA = 25 °C, then falls linearly to 0 at 150 °C (p. 3). 400 mW is not available at elevated ambient.

- IFM 300 mA is a continuous rating; the 2.0 A surge applies only to a non-repetitive 1.0 µs pulse (p. 2).

- tRR = 4.0 ns max holds only for the stated test (10 mA forward/reverse, 100 Ω, p. 2). Other drive conditions are not characterised.

- Leakage rises from 1.0 µA at 75 V/25 °C to 50 µA at 75 V/150 °C (p. 2). Account for this in high-impedance or sample-and-hold nodes.

- This datasheet also covers BAV16W, and the 1N4148WQ is the AEC-Q101 automotive grade. The 1N4148W-7-F is not the Q part (p. 1).
