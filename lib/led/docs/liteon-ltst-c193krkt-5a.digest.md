# LTST-C193KRKT-5A — red AlInGaP chip LED, 1.6 x 0.8 mm, 0.35 mm high

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "led::ChipLED",
  "parts": [
    "led::LED_RED_0603"
  ],
  "identities": [
    {
      "mfr": "Lite-On",
      "mpn": "LTST-C193KRKT-5A",
      "lcsc": "C157741"
    }
  ],
  "source": {
    "title": "SMD LED Product Data Sheet LTST-C193KRKT-5A",
    "revision": "Spec No. DS22-2005-077 Rev. D, effective 2021-10-22",
    "url": "https://optoelectronics.liteon.com/upload/download/DS22-2005-077/LTST-C193KRKT-5A.PDF",
    "retrieved_from": null,
    "sha256": "a735509f0638262d6d43851e13f42ca05bf37c70e9afedbf3173f71591e392ac",
    "pages": 14,
    "evidence": "docs/liteon-ltst-c193krkt-5a.pdf"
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

Page numbers are physical PDF pages (1-based). PDF p. 1 is a cover, so the printed "Page N of 12"
is PDF page N + 1. PDF p. 14 is a Mouser distributor page, not Lite-On content.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Suggested lands: two 0.8 x 0.8 mm pads, 2.3 mm overall span (0.7 mm gap); stencil at most
  0.10 mm thick (p. 8). `FP_LED_0603_1608Metric` places 0.8 mm pads at ±0.75 mm, which gives
  the same 2.3 mm span.

- The suggested land drawing does not say which pad is the cathode (p. 8); polarity comes only
  from the package drawing (p. 2) and the tape drawing (p. 8).

- Reflow: preheat 150–200 °C up to 120 s, peak 260 °C max, 10 s max, at most two passes; hand
  soldering 300 °C max for 3 s, once (p. 10).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -40 to +85 | °C | Storage temperature | Limit | 7 | p. 3 |
| -30 | °C | Operating temperature (listed in the absolute maximum table) | Min | 19 | p. 3 |
| 1.60 x 0.80 x 0.35 | mm | Package length x width x height | Typ | 22 | p. 2 |
| 1.70 | V | Forward voltage VF | Min | 22 | p. 5 |
| 1.70 / 1.90 / 2.10 | V | VF bins E2 / E3 / E4 | Min | 22 | p. 6 |
| 1.90 / 2.10 / 2.30 | V | VF bins E2 / E3 / E4 | Max | 22 | p. 6 |
| 2.30 | V | Forward voltage VF | Max | 22 | p. 5 |
| 5 | V | Reverse voltage | Limit | 7 | p. 3 |
| 7.1 | mcd | Luminous intensity IV | Min | 22 | p. 5 |
| 7.1 / 11.2 / 18.0 / 28.0 | mcd | IV bins K / L / M / N | Min | 22 | p. 6 |
| 10 | µA | Reverse current IR | Max | 22 | p. 5 |
| 11.2 / 18.0 / 28.0 / 45.0 | mcd | IV bins K / L / M / N | Max | 22 | p. 6 |
| 20 | mA | DC forward current | Limit | 7 | p. 3 |
| 20 | nm | Spectral line half-width Δλ | Typ | 22 | p. 5 |
| 40 | mA | Peak forward current (1/10 duty, 0.1 ms pulse) | Limit | 7 | p. 3 |
| 45.0 | mcd | Luminous intensity IV | Max | 22 | p. 5 |
| 50 | mW | Power dissipation (TA = 25 °C) | Limit | 7 | p. 3 |
| +85 | °C | Operating temperature (listed in the absolute maximum table) | Max | 19 | p. 3 |
| 130 | deg | Viewing angle 2θ1/2 | Typ | 20 | p. 5 |
| 260 °C for 10 s | — | Infrared soldering | Limit | 7 | p. 3 |
| 631 | nm | Dominant wavelength λd | Typ | 22 | p. 5 |
| 639 | nm | Peak emission wavelength λP | Typ | 22 | p. 5 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Power dissipation (TA = 25 °C) | 50 | mW | p. 3 |
| Peak forward current (1/10 duty, 0.1 ms pulse) | 40 | mA | p. 3 |
| DC forward current | 20 | mA | p. 3 |
| Reverse voltage | 5 | V | p. 3 |
| Storage temperature | -40 to +85 | °C | p. 3 |
| Infrared soldering | 260 °C for 10 s | — | p. 3 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | Cathode | CATHODE (marked terminal) | passive | Cathode; the drawing marks one soldering terminal "CATHODE" | p. 2 |
| 2 | Anode | (unmarked terminal) | passive | Anode | p. 2 |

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

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature (listed in the absolute maximum table) | -30 | +85 | °C | p. 3 |

## 20. Thermal

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Viewing angle 2θ1/2 | — | 130 | — | deg | TA = 25 °C | p. 5 |

## 21. Gaps

- Pad numbering. The datasheet never numbers the terminals (p. 2, p. 8). "Pad 1 = Cathode"
  is the library's chip-LED convention (`lib/led/src/chip.cohdl`), not a Lite-On statement. The
  library's polarity agrees with the drawing only if pad 1 is placed on the marked terminal.

- Which face the p. 2 package drawing shows: the left view shows the soldering terminals and the
  cathode mark, so it reads as a bottom view, but it is not labelled (p. 2).

- "0603": the source says "EIA STD package" and gives 1.60 x 0.80 mm (p. 2); it does not use the
  name 0603, which is the library's part name.

- A recommended operating current, a derating rule in text, thermal resistance and maximum
  junction temperature. Only the absolute maximum table and typical curves exist (pp. 3, 7).

- Typical VF and typical IV: the table gives only min and max (p. 5).

- Source URL: the repository records the official Lite-On URL, but the local file was retrieved from
  Mouser (`lib/led/docs/README.md`) and includes a Mouser page (p. 14). The SHA-256 above is of
  the Mouser copy, not proven equal to the file at the Lite-On URL.

## 22. Usage notes

Water-clear, red (AlInGaP) chip LED in a 1.60 x 0.80 mm EIA package only 0.35 mm high (p. 2).
It is characterised at 5 mA: 7.1 to 45.0 mcd and VF 1.70 to 2.30 V (p. 5), with a 20 mA DC
maximum (p. 3). Use it as a low-current status indicator. It is not a high-brightness part, and
its 5 V reverse rating (p. 3) means it must not see reverse bias in a matrix or AC drive.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Luminous intensity IV | 7.1 | — | 45.0 | mcd | IF = 5 mA, TA = 25 °C | p. 5 |
| Peak emission wavelength λP | — | 639 | — | nm | TA = 25 °C | p. 5 |
| Dominant wavelength λd | — | 631 | — | nm | IF = 5 mA | p. 5 |
| Spectral line half-width Δλ | — | 20 | — | nm | TA = 25 °C | p. 5 |
| Forward voltage VF | 1.70 | — | 2.30 | V | IF = 5 mA | p. 5 |
| Reverse current IR | — | — | 10 | µA | VR = 5 V | p. 5 |
| VF bins E2 / E3 / E4 | 1.70 / 1.90 / 2.10 | — | 1.90 / 2.10 / 2.30 | V | IF = 5 mA, ±0.1 V per bin | p. 6 |
| IV bins K / L / M / N | 7.1 / 11.2 / 18.0 / 28.0 | — | 11.2 / 18.0 / 28.0 / 45.0 | mcd | IF = 5 mA, ±15 % per bin | p. 6 |
| Package length x width x height | — | 1.60 x 0.80 x 0.35 | — | mm | ±0.10 mm unless noted | p. 2 |

**Typical application.**

- Drive from a voltage source through a series resistor, one resistor per LED; Lite-On calls this
  the recommended circuit and warns that parallel LEDs sharing a resistor differ in brightness
  (p. 11).

- Size the resistor for the 5 mA characterisation point and VF up to 2.30 V (p. 5); stay
  at or below 20 mA DC (p. 3).

**Pitfalls.**

- 20 mA is the DC maximum at 25 °C (p. 3); the source gives no derating figure in text, so do
  not run at 20 mA in a hot enclosure without checking the curves on p. 7.

- Moisture: once the bag is opened, reflow within 672 h at ≤ 30 °C / 60 % RH, or bake at about
  60 °C for at least 20 h (p. 10).

- ESD-sensitive: handle with grounding (p. 5, p. 11). A damaged AlInGaP LED shows VF below
  1.4 V at 0.1 mA (p. 11).

- Reels hold 5,000 pieces (p. 9).
