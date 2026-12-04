# E1SB40E001G00E (library MPN, unverified) — 40 MHz Hosonic E1SB-series crystal, 2.0 × 1.6 mm, 4 pads

```json
{
  "schema": "pdf-digest/1",
  "class": "crystal/osc",
  "device": "osc::Crystal40MHz",
  "parts": [
    "osc::XTAL_40MHZ"
  ],
  "identities": [
    {
      "mfr": "Hosonic",
      "mpn": "E1SB40E001G00E",
      "lcsc": null
    }
  ],
  "source": {
    "title": "Hosonic SMD Seam Sealing Crystals, E1SB Series 2.0x1.6x0.50mm",
    "revision": "No revision printed; PDF modification date 2026-07-20",
    "url": "https://www.hosonic.com/Upload/FTP/P-C-S-E1SB.pdf",
    "retrieved_from": null,
    "sha256": "af74ec52f0d175cd03ff64cd71a926d839fe79b023a21a3e2c2b6bceb7b7e62b",
    "pages": 1,
    "evidence": "docs/hosonic-e1sb.pdf"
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

Page numbers are 1-based PDF page indices. The source is a single image-only page with no extractable text; it was read from a rendering. `lcsc_map.json` has no row for this MPN.

**Warning: the MPN is unverified, and osc ≤0.1.x binds this 2.0 × 1.6 mm part to a 3.2 × 2.5 mm footprint; the footprint is fixed in osc 0.2.0 (PR #92), which uses the E1SB land.** See "Not established by the sources".

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- E1SB recommended pad layout (p. 1): four 0.85 × 0.75 mm lands with a 0.50 mm horizontal and a 0.30 mm vertical gap. Pad centres are at ±0.675 mm, ±0.525 mm.

- Body 2.00 ± 0.10 × 1.60 ± 0.10 mm, height 0.45 ± 0.1 mm per the side view (p. 1).

- `osc::FP_Crystal_SMD_2016_4Pin_E1SB` (used by `XTAL_48MHZ`) implements this land. In osc ≤0.1.x `XTAL_40MHZ` does not use it; it uses `FP_Crystal_3225`, see below. osc 0.2.0 (PR #92) moves `XTAL_40MHZ` to `FP_Crystal_SMD_2016_4Pin_E1SB`.

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

- XTAL_48MHZ, `FP_Crystal_SMD_2016_4Pin_E1SB`: recommended pad layout 0.85 × 0.75 mm, 0.50 mm horizontal and 0.30 mm vertical gaps (p. 1). The footprint matches: pads at ±0.675, ±0.525 mm. Body 2.00 ± 0.10 × 1.60 ± 0.10 mm; the side view gives 0.45 ± 0.1 mm height (p. 1).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -40 to +85 | °C | E1SB series storage temperature | Limit | 7 | p. 1 |
| -40 to +85 | °C | Storage temperature | Limit | 7 | p. 1 |
| -30 | °C | E1SB series operating temperature ("-30 ~ +85°C, or specify") | Min | 19 | p. 1 |
| -30 | °C | Operating temperature ("-30 ~ +85°C, or specify") | Min | 19 | p. 1 |
| -15 | ppm | E1SB series temperature stability | Min | 22 | p. 1 |
| -15 | ppm | Temperature stability | Min | 22 | p. 1 |
| -10 | ppm | E1SB series frequency tolerance | Min | 16 | p. 1 |
| -10 | ppm | Frequency tolerance | Min | 16 | p. 1 |
| -3 | ppm | Aging | Min | 16 | p. 1 |
| -3 | ppm | E1SB series aging | Min | 16 | p. 1 |
| 1 | µW | Drive level | Min | 16 | p. 1 |
| 1 | µW | E1SB series drive level | Min | 16 | p. 1 |
| 1 | µW | Drive level | Min | 19 | p. 1 |
| 1 | µW | E1SB series drive level | Min | 19 | p. 1 |
| 2 | pF | E1SB series shunt capacitance C0 | Max | 16 | p. 1 |
| 2 | pF | Shunt capacitance C0 | Max | 16 | p. 1 |
| 3 | ppm | Aging | Max | 16 | p. 1 |
| 3 | ppm | E1SB series aging | Max | 16 | p. 1 |
| 6 | pF | E1SB series load capacitance CL | Min | 16 | p. 1 |
| 6 | pF | Load capacitance CL | Min | 16 | p. 1 |
| 10 | ppm | E1SB series frequency tolerance | Max | 16 | p. 1 |
| 10 | ppm | Frequency tolerance | Max | 16 | p. 1 |
| 15 | ppm | E1SB series temperature stability | Max | 22 | p. 1 |
| 15 | ppm | Temperature stability | Max | 22 | p. 1 |
| 16 | pF | E1SB series load capacitance CL | Max | 16 | p. 1 |
| 16 | pF | Load capacitance CL | Max | 16 | p. 1 |
| 16 | MHz | E1SB series frequency range | Min | 22 | p. 1 |
| 16 | MHz | Frequency range (series) | Min | 22 | p. 1 |
| 50 | µW | Drive level | Typ | 16 | p. 1 |
| 50 | µW | E1SB series drive level | Typ | 16 | p. 1 |
| 60 | Ω | E1SB series ESR | Max | 16 | p. 1 |
| 60 | Ω | ESR | Max | 16 | p. 1 |
| +85 | °C | E1SB series operating temperature ("-30 ~ +85°C, or specify") | Max | 19 | p. 1 |
| +85 | °C | Operating temperature ("-30 ~ +85°C, or specify") | Max | 19 | p. 1 |
| 96 | MHz | E1SB series frequency range | Max | 22 | p. 1 |
| 96 | MHz | Frequency range (series) | Max | 22 | p. 1 |
| 100 | µW | Drive level | Max | 16 | p. 1 |
| 100 | µW | E1SB series drive level | Max | 16 | p. 1 |
| 100 | µW | Drive level | Max | 19 | p. 1 |
| 100 | µW | E1SB series drive level | Max | 19 | p. 1 |
| 500 | MΩ | E1SB series insulation resistance | Min | 22 | p. 1 |
| 500 | MΩ | Insulation resistance | Min | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The sheet has no absolute maximum ratings table and no reflow profile. The only limit of that kind is storage temperature.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Storage temperature | -40 to +85 | °C | p. 1 |

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| E1SB series storage temperature | -40 to +85 | °C | p. 1 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | XIN | Crystal | passive | Crystal electrode; top view lower left | p. 1 |
| 2 | GND | GND | passive | Lid ground; top view lower right | p. 1 |
| 3 | XOUT | Crystal | passive | Crystal electrode; top view upper right | p. 1 |
| 4 | GND | GND | passive | Lid ground; top view upper left | p. 1 |

Hosonic's pin table: 1 and 3 Crystal, 2 and 4 GND, "#2 & #4 are connected to Lid" (p. 1). The library's pin numbering agrees. The osc ≤0.1.x footprint does not; see below.

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

| Pad | Library pin (table in the main digest) | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | XIN | ABM8-272-T3: unnamed crystal terminal; E1SB: "Crystal" | passive | Crystal electrode; top view lower left (both packages) | `abracon-abm8-272-t3.pdf` page 2, p. 1 |
| 2 | GND | GND | passive | Case / lid ground; top view lower right | `abracon-abm8-272-t3.pdf` page 2, p. 1 |
| 3 | XOUT | ABM8-272-T3: unnamed crystal terminal; E1SB: "Crystal" | passive | Crystal electrode; top view upper right | `abracon-abm8-272-t3.pdf` page 2, p. 1 |
| 4 | GND | GND | passive | Case / lid ground; top view upper left | `abracon-abm8-272-t3.pdf` page 2, p. 1 |

Hosonic's pin table gives 1 and 3 as Crystal and 2 and 4 as GND, with the note "#2 & #4 are connected to Lid" (p. 1). Both libraries' footprints put pad 1 at the lower left in top view (y down) and agree with these drawings. XIN and XOUT are library names for a symmetric crystal.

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

Series values from the E1SB sheet (p. 1). They apply to a 40 MHz E1SB part only where the ordering code does not specify otherwise.

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Load capacitance CL | 6 | — | 16 | pF | "6 ~ 16pF, or specify" | p. 1 |
| Frequency tolerance | -10 | — | 10 | ppm | at 25 °C; "or specify" | p. 1 |
| ESR | — | — | 60 | Ω | 30.0–74.9 MHz band (covers 40 MHz) | p. 1 |
| Shunt capacitance C0 | — | — | 2 | pF | — | p. 1 |
| Drive level | 1 | 50 | 100 | µW | — | p. 1 |
| Aging | -3 | — | 3 | ppm | per year at 25 °C | p. 1 |

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| E1SB series load capacitance CL | 6 | — | 16 | pF | "6 ~ 16pF, or specify" | p. 1 |
| E1SB series frequency tolerance | -10 | — | 10 | ppm | at 25 °C; "±10ppm, or specify" | p. 1 |
| E1SB series ESR | — | — | 60 | Ω | 30.0–74.9 MHz band (covers 48 MHz) | p. 1 |
| E1SB series shunt capacitance C0 | — | — | 2 | pF | — | p. 1 |
| E1SB series drive level | 1 | 50 | 100 | µW | — | p. 1 |
| E1SB series aging | -3 | — | 3 | ppm | per year, at 25 °C | p. 1 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature ("-30 ~ +85°C, or specify") | -30 | +85 | °C | p. 1 |
| Drive level | 1 | 100 | µW | p. 1 |

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| E1SB series operating temperature ("-30 ~ +85°C, or specify") | -30 | +85 | °C | p. 1 |
| E1SB series drive level | 1 | 100 | µW | p. 1 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **osc ≤0.1.x: wrong footprint; fixed in osc 0.2.0 (PR #92).** In ≤0.1.x, `XTAL_40MHZ` uses `FP_Crystal_3225`, the Abracon ABM8 3.2 × 2.5 mm land: 1.3 × 1.05 mm pads at x = ±1.15 mm, y = ±0.875 mm. The E1SB package is 2.0 × 1.6 mm, and its recommended land is 0.85 × 0.75 mm pads at ±0.675 mm, ±0.525 mm (p. 1). The ≤0.1.x `crystal_40mhz.cohdl` comment ("3225 4-pad package") and `docs/README.md` heading ("3225 4-pad") disagree with the series the MPN names. The E1SB sheet title is "2.0x1.6x0.50mm" (p. 1). osc 0.2.0 binds `FP_Crystal_SMD_2016_4Pin_E1SB` and rewrites both texts; `FP_Crystal_3225` stays for `XTAL_8M`.

- **Unverified MPN (all versions).** osc ≤0.1.x says the MPN "follows the Hosonic E1SB naming scheme used by the 48MHz part ... confirm the exact vendor stock part against the distributor list before fitting", and its README says "confirm vendor stock before fitting". osc 0.2.0 marks it "MPN UNVERIFIED". The sheet has no ordering-code key (p. 1), so whether `E1SB40E001G00E` exists, and what CL, tolerance and stability it has, is not established.

- **Load-capacitance guidance.** The osc ≤0.1.x comments say "10pF load class" and "C1=C4 10pF load caps + 24nH series inductor on XTAL_N, trimmed by measurement", citing the ESP32-S3 hardware design guidelines. That document is not a pinned source. The E1SB sheet gives only CL 6–16 pF or as specified (p. 1) and no external-component values. osc 0.2.0 keeps the guidance but marks it as from an unpinned source, not source-checked.

- ESR at 40 MHz is up to 60 Ω for the series (p. 1). Whether that meets the ESP32-S3's crystal requirement is not established here.

- The sheet gives no reflow profile, MSL, motional parameters or index mark. The terminal at the pin 2 position is drawn with a cut corner; the sheet does not say whether that is an index (p. 1). The library's pin-1 dot is at pad 1, not at that corner; osc 0.2.0 says so in its comments.

- The sheet carries no revision or date. 2026-07-20 is the PDF modification date.

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

- **E1SB48E001G00E specifics.** The library comment says the part "guarantees 8.8pF load, -6/+8ppm frequency tolerance, and 22ohm maximum ESR". `docs/README.md` attributes these figures to SiFli's SF32LB52X hardware guide, which is not a pinned source. The Hosonic sheet has no ordering-code key, so it does not decode `E1SB48E001G00E` or confirm that the MPN exists. It gives ESR 60 Ω max for 30.0–74.9 MHz (p. 1), which exceeds the "<=30ohm" MCU limit the comment cites. On the pinned evidence, whether the part meets that limit is not established.

- The Hosonic header says 0.50 mm thick; its side view gives 0.45 ± 0.1 mm (p. 1).

- **E1SB orientation mark.** In both the top view and the unlabelled terminal-side view, the terminal at the pin 2 position is drawn with a cut corner (p. 1). The sheet does not say whether that is an index mark. The library's pin-1 dot is at pad 1. An assembler who reads the cut corner as pin 1 would rotate the part 90°.

## 22. Usage notes

`XTAL_40MHZ` is intended as the 40 MHz main crystal for the ESP32-S3. Its MPN, `E1SB40E001G00E`, is in the Hosonic E1SB series: seam-sealed 2.0 × 1.6 mm crystals, 16–96 MHz fundamental (p. 1). The pinned source is the series sheet. It gives series-wide limits only: at 40 MHz, ESR up to 60 Ω, CL 6–16 pF or as specified, ±10 ppm tolerance and ±15 ppm stability or as specified (p. 1). The library's own comment says the MPN only "follows the Hosonic E1SB naming scheme" (osc ≤0.1.x) or is "patterned on the 48MHz part's E1SB48E001G00E" (osc 0.2.0), and must be confirmed before fitting. The part's identity, and every part-specific parameter, are therefore not established.

**Other electrical characteristics.**

Series values from the E1SB sheet (p. 1). They apply to a 40 MHz E1SB part only where the ordering code does not specify otherwise.

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Frequency range (series) | 16 | — | 96 | MHz | Fundamental mode | p. 1 |
| Temperature stability | -15 | — | 15 | ppm | ref. 25 °C; "or specify" | p. 1 |
| Insulation resistance | 500 | — | — | MΩ | at DC 100 V | p. 1 |

**Typical application.**

- Pierce oscillator: pads 1 and 3 to the oscillator pins, each with a load capacitor to ground. Pads 2 and 4 to ground (p. 1).

- The source gives no load-capacitor values. The correct CL depends on the ordering code, which the sheet does not decode (p. 1).

- Keep drive level at or below 100 µW (p. 1).

**Pitfalls.**

- A board built from `XTAL_40MHZ` with osc ≤0.1.x gets a 3.2 × 2.5 mm land under a 2.0 × 1.6 mm part (p. 1). Expect skew, opens or tombstoning. Use osc 0.2.0 or later (PR #92), which uses the E1SB land, or substitute a 3225 crystal that has its own source.

- A 90° rotation puts the crystal on the ground pair (p. 1).

- Operating range is -30 °C to +85 °C unless the ordering code specifies otherwise (p. 1).

**From the part note on `osc::Crystal_4pad`, whose main source is `abracon-abm8-272-t3.pdf`.**

- `XTAL_48MHZ` is Hosonic E1SB48E001G00E, a 2.0 × 1.6 mm E1SB-series crystal (p. 1). The pinned series sheet gives only series-wide limits. It does not establish the part-specific load capacitance, tolerance or ESR that the library quotes; see "Not established by the sources".

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| E1SB series frequency range | 16 | — | 96 | MHz | Fundamental | p. 1 |
| E1SB series temperature stability | -15 | — | 15 | ppm | ref. 25 °C; "±15ppm, or specify" | p. 1 |
| E1SB series insulation resistance | 500 | — | — | MΩ | at DC 100 V | p. 1 |

**Typical application.**

- E1SB48E001G00E: the pinned sheet gives only the series CL range, 6–16 pF or as specified (p. 1). Take the exact CL from a part-specific document before choosing load capacitors.

- Keep drive level at or below 200 µW for ABM8-272-T3 (`abracon-abm8-272-t3.pdf` page 1) and 100 µW for E1SB (p. 1).

**Pitfalls.**

- A 90° rotation puts the crystal on the ground pair. A 180° rotation is harmless. Neither source gives a reliable visible pin-1 index (`abracon-abm8-272-t3.pdf` page 2, p. 1).

- The two parts are not interchangeable on a board: same pins, different packages and lands (`abracon-abm8-272-t3.pdf` page 2, p. 1).

- E1SB's series operating range is -30 °C to +85 °C unless specified (p. 1). That is narrower than ABM8-272-T3's -40 °C to +85 °C (`abracon-abm8-272-t3.pdf` page 1).

- E1SB storage range is only -40 °C to +85 °C (p. 1).
