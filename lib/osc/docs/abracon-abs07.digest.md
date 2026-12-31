# ABS07-32.768KHZ-9-T — 32.768 kHz tuning-fork crystal, 9 pF, 3.2 × 1.5 mm, 2 pads

```json
{
  "schema": "pdf-digest/1",
  "class": "crystal/osc",
  "device": "osc::Crystal_2pad",
  "parts": [
    "osc::XTAL_32K768"
  ],
  "identities": [
    {
      "mfr": "Abracon",
      "mpn": "ABS07-32.768KHZ-9-T",
      "lcsc": "C179635"
    }
  ],
  "source": {
    "title": "Abracon ABS07 32.768kHz SMD Crystal",
    "revision": "Revised 08-10-22",
    "url": "https://abracon.com/Resonators/ABS07.pdf",
    "retrieved_from": null,
    "sha256": "5b21d42d9ca704d86cfb8f1b93488f3f3671c55ca90f334aa66f931866277dd1",
    "pages": 6,
    "evidence": "docs/abracon-abs07.pdf"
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

Page numbers are 1-based PDF page indices. The six-page PDF prints no page numbers.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Recommended land (p. 4): two 1.1 × 1.9 mm lands with a 1.4 mm inner gap. `FP_Crystal_SMD_3215_2Pin_ABS07` matches: pads at x = ±1.25 mm. The 1.4 mm dimension is drawn between the inner land edges with outside arrows.

- Body 3.2 ± 0.1 × 1.50 ± 0.1 mm. Terminals are 0.6 mm wide and 1.3 ± 0.1 mm tall, with a 1.8 mm gap between them (p. 4).

- MSL not applicable (p. 1). Seam sealed (p. 4).

- The source gives no guidance on guard rings, trace length or keep-outs.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 to 125 | °C | Storage temperature | Limit | 7 | p. 1 |
| -40 | °C | Operating temperature (temperature option blank) | Min | 19 | p. 1, p. 3 |
| -20 | ppm | Frequency tolerance at +25 °C | Min | 16 | p. 1, p. 3 |
| -3 | ppm | Aging | Min | 16 | p. 1 |
| -0.040 | ppm/T² | Temperature coefficient | Min | 22 | p. 1 |
| -0.036 | ppm/T² | Temperature coefficient | Typ | 22 | p. 1 |
| 0.1 | µW | Drive level | Typ | 16 | p. 1 |
| 0.5 | µW | Drive level | Max | 16 | p. 1 |
| 0.5 | µW | Drive level | Max | 19 | p. 1 |
| 0.9 | mm | Height | Max | 22 | p. 3, p. 4 |
| 0.9 to 1.2 | pF | Shunt capacitance C0 | Typ | 16 | p. 1 |
| 2 max | — | Reflow cycles | Limit | 7 | p. 5 |
| 2.0 | pF | Shunt capacitance C0 | Max | 16 | p. 1 |
| 3 | ppm | Aging | Max | 16 | p. 1 |
| 9 | pF | Load capacitance CL | Typ | 16 | p. 1, p. 3 |
| 20 | ppm | Frequency tolerance at +25 °C | Max | 16 | p. 1, p. 3 |
| 20 | °C | Turn-over temperature | Min | 22 | p. 1 |
| 25 | °C | Turn-over temperature | Typ | 22 | p. 1 |
| 30 | s | Time within 5 °C of TC (Pb-free) | Limit | 7 | p. 5 |
| 30 | °C | Turn-over temperature | Max | 22 | p. 1 |
| 32.768 | kHz | Frequency | Typ | 22 | p. 1 |
| 70 | kΩ | ESR (R1) | Max | 16 | p. 1 |
| 85 | °C | Operating temperature (temperature option blank) | Max | 19 | p. 1, p. 3 |
| 260 | °C | Pb-free reflow classification temperature TC | Limit | 7 | p. 5 |
| 500 | MΩ | Insulation resistance | Min | 22 | p. 1 |
| 10000 | — | Q | Min | 22 | p. 1 |
| 30000 | — | Q | Typ | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The datasheet has no absolute maximum ratings table. The rows below are its storage range and Pb-free reflow limits (J-STD-020). The package is under 1.6 mm thick and under 350 mm³.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Storage temperature | -55 to 125 | °C | p. 1 |
| Pb-free reflow classification temperature TC | 260 | °C | p. 5 |
| Time within 5 °C of TC (Pb-free) | 30 | s | p. 5 |
| Reflow cycles | 2 max | — | p. 5 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | XIN | (unnumbered terminal) | passive | Crystal terminal | p. 4 |
| 2 | XOUT | (unnumbered terminal) | passive | Crystal terminal | p. 4 |

The "CONNECTIONS" drawing shows the crystal between the two end terminals (p. 4). The source numbers neither terminal. Pad 1 = XIN is the library's convention; the part is not polarised.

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

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Frequency tolerance at +25 °C | -20 | — | 20 | ppm | Tolerance option blank | p. 1, p. 3 |
| ESR (R1) | — | — | 70 | kΩ | -40 °C to +85 °C | p. 1 |
| Shunt capacitance C0 | — | 0.9 to 1.2 | 2.0 | pF | — | p. 1 |
| Load capacitance CL | — | 9 | — | pF | MPN load option "9" (standard is 12.5 pF) | p. 1, p. 3 |
| Drive level | — | 0.1 | 0.5 | µW | — | p. 1 |
| Aging | -3 | — | 3 | ppm | 25 °C ± 3 °C, first year | p. 1 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature (temperature option blank) | -40 | 85 | °C | p. 1, p. 3 |
| Drive level | — | 0.5 | µW | p. 1 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- The library comment says the part "satisfies SiFli's CL <= 12.5pF, tolerance <= +/-20ppm, and ESR <= 80kohm requirements". `docs/README.md` also says "Abracon's current catalog identifies ABS07-32.768KHZ-9-T as active". The pinned source establishes the part's side of that comparison (9 pF, ±20 ppm, 70 kΩ; p. 1, p. 3). It does not establish SiFli's limits or Abracon's catalog status; neither document is pinned.

- The source does not print the exact MPN `ABS07-32.768KHZ-9-T`. It is decoded from the p. 3 option fields: height blank, CL 9, temperature blank, tolerance blank, packaging T (p. 3).

- Load-capacitor values, board stray capacitance, motional capacitance and negative-resistance (start-up margin) guidance are not given.

- Terminal numbering (see Pins).

## 22. Usage notes

ABS07 is Abracon's seam-sealed 32.768 kHz tuning-fork crystal, 3.2 × 1.5 × 0.9 mm (p. 1). Decoded from the p. 3 option table, the library part is the standard-height, 9 pF load, -40 °C to +85 °C, ±20 ppm configuration on 3k-piece tape and reel (p. 3). In this range ESR is at most 70 kΩ and drive level at most 0.5 µW (p. 1). Use it as an RTC or low-power clock crystal. Do not use it where ppm accuracy over temperature matters without compensation: the parabolic temperature coefficient (-0.036 ppm/°C² typical, p. 1) moves the frequency by tens of ppm at the ends of the range.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Frequency | — | 32.768 | — | kHz | Flexural mode (tuning fork) | p. 1 |
| Temperature coefficient | -0.040 | -0.036 | — | ppm/T² | — | p. 1 |
| Turn-over temperature | 20 | 25 | 30 | °C | — | p. 1 |
| Q | 10000 | 30000 | — | — | — | p. 1 |
| Insulation resistance | 500 | — | — | MΩ | 100 Vdc ± 15 V | p. 1 |
| Height | — | — | 0.9 | mm | Height option blank (ABS07) | p. 3, p. 4 |

**Typical application.**

- Pierce oscillator: one terminal to each oscillator pin, each with a load capacitor to ground. CL is 9 pF (p. 3). The source gives no external capacitor values or stray capacitance.

- Keep the drive level at or below 0.5 µW (p. 1). Many 32 kHz oscillators have a drive-strength setting; use the lowest one that starts reliably.

- Frequency error versus temperature follows the parabola on p. 2 (turn-over 25 °C ± 5 °C, -0.036 ppm/°C² typical, p. 1).

**Pitfalls.**

- The default ABS07 load capacitance is 12.5 pF; this part is the 9 pF option (p. 1, p. 3). Size the load capacitors for 9 pF, not 12.5 pF.

- ESR rises to 95 kΩ max for the extended temperature options H and W (p. 1). This part is the standard -40 °C to +85 °C option, with 70 kΩ max.

- Drive level above 0.5 µW is outside the specification (p. 1). Tuning-fork crystals are easily overdriven.
