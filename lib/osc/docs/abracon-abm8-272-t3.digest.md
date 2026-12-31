# Crystal_4pad — ABM8-272-T3 (12 MHz, 3.2 × 2.5 mm) and Hosonic E1SB48E001G00E (48 MHz, 2.0 × 1.6 mm)

```json
{
  "schema": "pdf-digest/1",
  "class": "crystal/osc",
  "device": "osc::Crystal_4pad",
  "parts": [
    "osc::XTAL_12MHZ",
    "osc::XTAL_48MHZ"
  ],
  "identities": [
    {
      "mfr": "Abracon",
      "mpn": "ABM8-272-T3",
      "lcsc": "C20625731"
    },
    {
      "mfr": "Hosonic",
      "mpn": "E1SB48E001G00E",
      "lcsc": null
    }
  ],
  "source": {
    "title": "Abracon ABM8-272-T3 Source Control Drawing # 456603",
    "revision": "Revision B, issued 2024-09-16 (local file holds drawing pages 2, 4 and 6 of 9)",
    "url": "https://abracon.com/datasheets/ABM8-272-T3.pdf",
    "retrieved_from": null,
    "sha256": "aead22b6bd9d6f8ad4472352f70fce3ade633e90b9772ba80fabe8fd0856ae91",
    "pages": 3,
    "evidence": "docs/abracon-abm8-272-t3.pdf"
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

Page numbers are 1-based PDF page indices:

- `scd` has three PDF pages. They carry the drawing's own page numbers (2), (4) and (6) of (9). So p. 1 = drawing page 2, page 2 = page 4, page 3 = page 6.

- `fam` has two unnumbered pages.

- `hos` is a single image-only page with no extractable text; it was read from a rendering.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- XTAL_12MHZ, `FP_Crystal_SMD_3225_4Pin_3_2x2_5mm`: the local SCD pages show only the package (3.2 ± 0.20 × 2.5 ± 0.20 mm; terminals 0.9 ± 0.10 wide, 0.80 ± 0.10 tall) and no land (p. 2). The footprint uses the ABM8 family land, 1.3 × 1.05 mm with 1.0 mm and 0.7 mm inner gaps (`abracon-abm8.pdf` page 2). It matches that land.

- ABM8 chamfer: "could be located on pin #1, 3, or 4" (p. 2, `abracon-abm8.pdf` page 2). Do not orient by it.

- ABM8-272-T3 ships on 3,000-piece reels (p. 3).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 to 125 | °C | ABM8-272-T3 storage temperature | Limit | 7 | p. 1 |
| -40 | °C | ABM8-272-T3 operating temperature | Min | 19 | p. 1 |
| -30 | ppm | ABM8-272-T3 frequency stability | Min | 16 | p. 1 |
| -30 | ppm | ABM8-272-T3 frequency tolerance | Min | 16 | p. 1 |
| -5 | ppm | ABM8-272-T3 aging | Min | 16 | p. 1 |
| 3.0 | pF | ABM8-272-T3 shunt capacitance C0 | Max | 16 | p. 1 |
| 5 | ppm | ABM8-272-T3 aging | Max | 16 | p. 1 |
| 10 | µW | ABM8-272-T3 drive level | Typ | 16 | p. 1 |
| 10 | pF | ABM8-272-T3 load capacitance CL | Typ | 16 | p. 1 |
| 12.000 | MHz | ABM8-272-T3 centre frequency | Typ | 22 | p. 1 |
| 30 | ppm | ABM8-272-T3 frequency stability | Max | 16 | p. 1 |
| 30 | ppm | ABM8-272-T3 frequency tolerance | Max | 16 | p. 1 |
| 50 | Ω | ABM8-272-T3 ESR (R1) | Max | 16 | p. 1 |
| 85 | °C | ABM8-272-T3 operating temperature | Max | 19 | p. 1 |
| 200 | µW | ABM8-272-T3 drive level | Max | 16 | p. 1 |
| 200 | µW | ABM8-272-T3 drive level | Max | 19 | p. 1 |
| 500 | MΩ | ABM8-272-T3 insulation resistance | Min | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

Neither source has an absolute maximum ratings table. The rows below are storage ranges and reflow limits. The ABM8-272-T3 reflow page is not in the local SCD, so the ABM8 family profile is shown.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| ABM8-272-T3 storage temperature | -55 to 125 | °C | p. 1 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | XIN | ABM8-272-T3: unnamed crystal terminal; E1SB: "Crystal" | passive | Crystal electrode; top view lower left (both packages) | p. 2, `hosonic-e1sb.pdf` page 1 |
| 2 | GND | GND | passive | Case / lid ground; top view lower right | p. 2, `hosonic-e1sb.pdf` page 1 |
| 3 | XOUT | ABM8-272-T3: unnamed crystal terminal; E1SB: "Crystal" | passive | Crystal electrode; top view upper right | p. 2, `hosonic-e1sb.pdf` page 1 |
| 4 | GND | GND | passive | Case / lid ground; top view upper left | p. 2, `hosonic-e1sb.pdf` page 1 |

Hosonic's pin table gives 1 and 3 as Crystal and 2 and 4 as GND, with the note "#2 & #4 are connected to Lid" (`hosonic-e1sb.pdf` page 1). Both libraries' footprints put pad 1 at the lower left in top view (y down) and agree with these drawings. XIN and XOUT are library names for a symmetric crystal.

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
| ABM8-272-T3 frequency tolerance | -30 | — | 30 | ppm | at +25 °C | p. 1 |
| ABM8-272-T3 frequency stability | -30 | — | 30 | ppm | over -40 °C to +85 °C, ref. +25 °C | p. 1 |
| ABM8-272-T3 ESR (R1) | — | — | 50 | Ω | — | p. 1 |
| ABM8-272-T3 shunt capacitance C0 | — | — | 3.0 | pF | — | p. 1 |
| ABM8-272-T3 load capacitance CL | — | 10 | — | pF | — | p. 1 |
| ABM8-272-T3 drive level | — | 10 | 200 | µW | — | p. 1 |
| ABM8-272-T3 aging | -5 | — | 5 | ppm | 25 ± 3 °C, first year | p. 1 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| ABM8-272-T3 operating temperature | -40 | 85 | °C | p. 1 |
| ABM8-272-T3 drive level | — | 200 | µW | p. 1 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **Incomplete SCD.** The local `abracon-abm8-272-t3.pdf` holds only drawing pages 2, 4 and 6 of 9 (pp. 1–3). The "See Table 2" height reference on the mechanical page (p. 2) has no Table 2 in the local file. Any land pattern, reflow profile or test conditions on the missing pages cannot be checked. The footprint therefore relies on the ABM8 family land (`abracon-abm8.pdf` page 2), as `docs/README.md` says.

- MSL wording differs. The SCD says "Hermetically Sealed and not Moisture Sensitive - MSL = 1" (p. 1). The family sheet says "MSL = N/A" (`abracon-abm8.pdf` page 1).

- The Hosonic sheet carries no revision or date. The 2026-07-20 date in `docs/README.md` is the PDF modification date.

- Neither source gives load-capacitor values, motional parameters or oscillator gain-margin data.

## 22. Usage notes

`osc::Crystal_4pad` is a four-terminal crystal: two crystal electrodes on the 1–3 diagonal and two grounded case terminals on 2 and 4. Two parts use it, in different packages and footprints:

- `XTAL_12MHZ` is Abracon ABM8-272-T3: 12.000 MHz fundamental AT-cut, 10 pF load, ±30 ppm tolerance and ±30 ppm stability over -40 °C to +85 °C, 50 Ω maximum ESR, 3.2 × 2.5 × 0.8 mm (p. 1). Abracon states it is approved for Raspberry Pi RP2040 and RP235x microcontrollers (p. 1).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| ABM8-272-T3 centre frequency | — | 12.000 | — | MHz | Fundamental AT | p. 1 |
| ABM8-272-T3 insulation resistance | 500 | — | — | MΩ | 100 Vdc ± 15 V | p. 1 |

**Typical application.**

- Pierce oscillator: pads 1 and 3 to the oscillator pins, each with a load capacitor to ground. Pads 2 and 4 to ground.

- ABM8-272-T3: CL = 10 pF (p. 1). The source gives no external capacitor values or stray capacitance.

- Keep drive level at or below 200 µW for ABM8-272-T3 (p. 1) and 100 µW for E1SB (`hosonic-e1sb.pdf` page 1).

**Pitfalls.**

- A 90° rotation puts the crystal on the ground pair. A 180° rotation is harmless. Neither source gives a reliable visible pin-1 index (p. 2, `hosonic-e1sb.pdf` page 1).

- The two parts are not interchangeable on a board: same pins, different packages and lands (p. 2, `hosonic-e1sb.pdf` page 1).

- E1SB's series operating range is -30 °C to +85 °C unless specified (`hosonic-e1sb.pdf` page 1). That is narrower than ABM8-272-T3's -40 °C to +85 °C (p. 1).
