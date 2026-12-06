# Vishay CRCW0201 e3 series: thick-film chip resistors, 0201 (library alternate)

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "passive::ChipResistor",
  "parts_pattern": "R_.*_0201",
  "variants": [
    "R0201"
  ],
  "identities": [
    {
      "mfr": "Vishay",
      "mpn_pattern": "CRCW0201(\\d{3}[RKM]|\\d{2}[RKM]\\d|\\d[RKM]\\d{2})(FKED|JNED)",
      "lcsc": null
    }
  ],
  "source": {
    "title": "CRCW0201 e3, Lead (Pb)-Free Commodity Thick Film Chip Resistors",
    "revision": "Document 20052, revision 21-Sep-2022",
    "url": "https://www.vishay.com/docs/20052/crcw0201e3.pdf",
    "retrieved_from": null,
    "sha256": "8b0c7e26a78b492136705ca23acdcbda247e7732037a365384ea88b29c953d5c",
    "pages": 5,
    "evidence": "docs/vishay_crcw0201_e3_datasheet.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-07, not re-read"
  },
  "status": "draft"
}
```

## 0. Page map

Not yet extracted.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Vishay reflow lands for 0402 to 2512 (G gap / Y pad length / X pad width / Z outer span, mm) (`vishay_d_crcw_e3_datasheet.pdf` page 11):
  - 0402: 0.45 / 0.6 / 0.6 / 1.65
  - 0603: 0.75 / 0.75 / 1.00 / 2.25
  - 0805: 1.00 / 0.95 / 1.45 / 2.90
  - 1206: 1.50 / 1.05 / 1.80 / 3.60
  - 1210: 1.70 / 1.10 / 2.80 / 3.90
  - 2010: 3.50 / 1.45 / 2.80 / 6.40
  - 2512: 4.75 / 1.45 / 3.50 / 7.65
- The same page gives wave-soldering lands for 0603 and larger, and none for 0402 (`vishay_d_crcw_e3_datasheet.pdf` page 11).
- 0201 solder pads: a = 0.28, b = 0.43, l = 0.23 mm (p. 2). In the drawing, a is the pad length, b the pad width and l the gap.
- The library's `RESC_<size>` lands (passive 1.0.0) are derived under IPC-7351B density N as the envelope over the Yageo RC_L and Vishay CRCW bodies, using these pages' dimension tables (p. 2; `vishay_d_crcw_e3_datasheet.pdf` page 11); Vishay's recommended pads are a cross-check, not copied (`lib/passive/docs/README.md`, "Lands (passive 1.0.0)").
- Body L × W (mm), 0402 to 2512 (`vishay_d_crcw_e3_datasheet.pdf` page 11): 1.0 × 0.5, 1.55 × 0.85, 2.0 × 1.25, 3.2 × 1.6, 3.2 × 2.5, 5.0 × 2.5 and 6.3 × 3.15.
- Body L × W, 0201: 0.6 × 0.3 mm (p. 2). The 0201 is not marked (p. 2).
- Rated power depends on the solder-point temperature, the placement density and the substrate (p. 1; `vishay_d_crcw_e3_datasheet.pdf` page 1). Size copper for the derated power.
- The substrate-bending qualification uses a 2 mm bend depth (p. 3; `vishay_d_crcw_e3_datasheet.pdf` page 10).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 | °C | Operating temperature, 0201 | Min | 19 | p. 1 |
| 0.05 | W | Rated dissipation P70, CRCW0201 | Max | 22 | p. 1 |
| 1 MΩ | — | Resistance, ±1%, TCR ±100 ppm/K (K), 0201 | Max | 22 | p. 1 |
| 1.0 (at 70 °C) | A | Jumper Imax, 0201 | Limit | 7 | p. 1 |
| 10 MΩ | — | Resistance, ±1%, TCR ±200 ppm/K (N), 0201 | Max | 22 | p. 1 |
| 10 MΩ | — | Resistance, ±5%, TCR ±200 ppm/K (N), 0201 | Max | 22 | p. 1 |
| 10.0 Ω | — | Resistance, ±1%, TCR ±200 ppm/K (N), 0201 | Min | 22 | p. 1 |
| 10.0 Ω | — | Resistance, ±5%, TCR ±200 ppm/K (N), 0201 | Min | 22 | p. 1 |
| 30 | V | Limiting element voltage Umax AC RMS/DC, 0201 | Limit | 7 | p. 1 |
| 47.0 Ω | — | Resistance, ±1%, TCR ±100 ppm/K (K), 0201 | Min | 22 | p. 1 |
| 50 | V | Insulation voltage Uins (1 min), 0201 | Limit | 7 | p. 1 |
| 50 | mΩ | Jumper resistance, 0201 | Max | 22 | p. 1 |
| 70 | °C | Ambient for full P70; linear derating above it to 0 at 155 °C | Max | 19 | p. 3 |
| +155 | °C | Operating temperature, 0201 | Max | 19 | p. 1 |
| 155 | °C | Permissible film temperature | Limit | 7 | p. 1 |
| Umax | V | Continuous voltage: U = √(P70 × R), but not above Umax | Max | 19 | p. 3 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

Neither datasheet has an "absolute maximum ratings" table. The rows below are the limiting element voltage, the insulation voltage and the jumper current. Each datasheet gives these as ratings.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Limiting element voltage Umax AC RMS/DC, 0201 | 30 | V | p. 1 |
| Insulation voltage Uins (1 min), 0201 | 50 | V | p. 1 |
| Permissible film temperature | 155 | °C | p. 1 |
| Jumper Imax, 0201 | 1.0 (at 70 °C) | A | p. 1 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | A | termination (either end) | passive | Resistor terminal; not polarised | p. 2 |
| 2 | B | termination (other end) | passive | Resistor terminal; not polarised | p. 2 |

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
| Operating temperature, 0201 | -55 | +155 | °C | p. 1 |
| Ambient for full P70; linear derating above it to 0 at 155 °C | — | 70 | °C | p. 3 |
| Continuous voltage: U = √(P70 × R), but not above Umax | — | Umax | V | p. 3 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- Packaging code `ED` is listed only for 0201, 0402 and 0603 (p. 2; `vishay_d_crcw_e3_datasheet.pdf` page 3).
  - For 0805, 1206 and 1210 the D/CRCW table lists only EA/EC. For 2010 it lists only EF, and for 2512 only EG/EH (`vishay_d_crcw_e3_datasheet.pdf` page 3).
  - So 4,832 library alternates (`CRCW0805…` to `CRCW2512…`, ending `ED`) use a packaging code these datasheets do not define. The generator applies `FKED`/`JNED` to every size (`tools/gen_passive.py`, `emit_resistors`).
- Whether Vishay will supply the 0201 codes outside the TCR ranges (see Pitfalls) is not established.
- No absolute-maximum table, thermal resistance, or pulse rating in numbers is given. The pulse load and pulse voltage limits are graphs only (`vishay_d_crcw_e3_datasheet.pdf` page 5).
- The pulse curves cover 0402 to 2512; the 0201 datasheet has none (pp. 1–4).
- The D/CRCW jumper Imax has no stated temperature or duration (`vishay_d_crcw_e3_datasheet.pdf` page 2). The library has no Vishay jumper.
- Neither datasheet numbers the terminations. Pad 1 = A and pad 2 = B is the library's convention.
- Which individual E24/E96 values Vishay produces is not checked against an endpoint, as it is for Yageo (`lib/passive/docs/README.md`).

## 22. Usage notes

CRCW e3 is Vishay's thick-film chip resistor family with pure tin on nickel terminations (p. 1; `vishay_d_crcw_e3_datasheet.pdf` page 4). The 0201 size is in a separate "commodity" datasheet; 0402 to 2512 are D/CRCW e3, which is AEC-Q200 qualified (p. 1; `vishay_d_crcw_e3_datasheet.pdf` page 1). In the library it is only the alternate entry of each generated `R_<value>_<F|J>_<size>` part. The Yageo RC_L primary is described in `yageo_rc_series_datasheet_en.digest.md`. The library uses `…FKED` for ±1% / ±100 ppm/K and `…JNED` for ±5% / ±200 ppm/K, from 1 Ω to 10 MΩ. The zero-ohm parts `R_0R_J_<size>` have no Vishay entry. Rated power at 70 °C matches the Yageo primary in the standard operation mode. Limiting voltages and the 0201 temperature range differ (see Pitfalls). Not every library MPN is covered by the datasheets' ordering tables (see Not established).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Rated dissipation P70, CRCW0201 | — | — | 0.05 | W | at 70 °C | p. 1 |
| Resistance, ±1%, TCR ±100 ppm/K (K), 0201 | 47.0 Ω | — | 1 MΩ | — | E24; E96 | p. 1 |
| Resistance, ±1%, TCR ±200 ppm/K (N), 0201 | 10.0 Ω | — | 10 MΩ | — | E24; E96 | p. 1 |
| Resistance, ±5%, TCR ±200 ppm/K (N), 0201 | 10.0 Ω | — | 10 MΩ | — | E24; below 10 Ω only -200/+400 ppm/K (X) | p. 1 |
| TCR test temperatures, 0201 | — | — | — | °C | (20 / -55 / 20) and (20 / 125 / 20) | p. 3 |
| Jumper resistance, 0201 | — | — | 50 | mΩ | jumpers are not used by the library | p. 1 |

**Typical application.**

- No external parts are required. A and B are interchangeable because the two terminations are identical in the dimension drawings (p. 2; `vishay_d_crcw_e3_datasheet.pdf` page 11).
- Reading a library MPN, e.g. `CRCW04021K58FKED`: `CRCW` model, `0402` size, `1K58` value, `F` tolerance, `K` TCR, `ED` packaging (`vishay_d_crcw_e3_datasheet.pdf` page 3).
- The value is four characters, with R, K or M as the decimal point: `562R` = 562 Ω, `1K00` = 1 kΩ, `0000` = jumper (p. 2; `vishay_d_crcw_e3_datasheet.pdf` page 3). The library's `vishay_code` always writes three significant digits, e.g. `1R00` and `10M0`.
- Tolerance: F = ±1%, J = ±5%, Z = jumper. TCR: K = ±100 ppm/K, N = ±200 ppm/K, 0 = jumper. X = -200/+400 ppm/K is defined for 0201 only (p. 2; `vishay_d_crcw_e3_datasheet.pdf` page 3).
- So the library's `FKED` means ±1%, ±100 ppm/K, packaging ED, and `JNED` means ±5%, ±200 ppm/K, packaging ED.
- What ED means depends on the size:
  - 0201: ET7, 10 000 pieces, 180 mm / 7" reel, 8 mm paper tape, 2 mm pitch (p. 2).
  - 0402: ET7, 10 000 pieces, Ø 180 mm / 7" reel, 8 mm paper tape, 2 mm pitch (`vishay_d_crcw_e3_datasheet.pdf` page 3).
  - 0603: ET3, 10 000 pieces, Ø 180 mm / 7" reel, 2 mm pitch (`vishay_d_crcw_e3_datasheet.pdf` page 3).

**Pitfalls.**

- P70 applies at or below 70 °C ambient. Above that, power derates linearly to zero at 155 °C (p. 3; `vishay_d_crcw_e3_datasheet.pdf` page 6).
- The front-page ratings for 0402, 0603 and 0805 (0.10, 0.125 and 0.25 W) are extended-mode values (`vishay_d_crcw_e3_datasheet.pdf` pages 1, 2).
  - The standard-mode values are 0.063, 0.10 and 0.125 W.
  - Extended mode allows ≤ 2% drift after 1000 h, against ≤ 1% in standard mode (`vishay_d_crcw_e3_datasheet.pdf` page 2).
  - The part number has no field for the mode (`vishay_d_crcw_e3_datasheet.pdf` page 3), so design to the standard values.
- Small sizes are limited by voltage. Umax is 30 V for 0201, and 50 V for 0402 in standard mode (p. 1; `vishay_d_crcw_e3_datasheet.pdf` page 2). At high resistance values, Umax rather than √(P70 × R) is the limit (`vishay_d_crcw_e3_datasheet.pdf` page 9).
- Differences from the Yageo RC_L primary (`yageo_rc_series_datasheet_en.digest.md`):
  - Umax for 2010 and 2512 is 400 / 500 V for Vishay, against 200 V for Yageo (`vishay_d_crcw_e3_datasheet.pdf` page 1). Do not design to the Vishay figure: the primary may be placed.
  - The 0201 operates to +155 °C for Vishay, against +125 °C for Yageo (p. 1).
  - 0201 Umax is 30 V for Vishay, against 25 V for Yageo (p. 1).
  - Vishay's ±1% K grade is ±100 ppm/K down to 1 Ω in 0402 to 2512, where Yageo allows ±200 ppm/K at 10 Ω and below (`vishay_d_crcw_e3_datasheet.pdf` page 2).
  - Vishay insulation voltages are lower than Yageo's withstanding voltages for 0603 and larger (`vishay_d_crcw_e3_datasheet.pdf` page 1).
- 0201 TCR grades cover narrower ranges (p. 1):
  - ±100 ppm/K at ±1% covers only 47.0 Ω to 1 MΩ.
  - ±200 ppm/K at ±5% starts at 10.0 Ω.
  - Of the library's 0201 alternates, 304 `FKED` codes (1 Ω to 46.4 Ω and 1.02 MΩ to 10 MΩ) and 24 `JNED` codes (1 Ω to 9.1 Ω) fall outside the ranges the datasheet lists.
- Do not copy the 0201 example "CRCW02011K00FNED" without checking it: its header says N, but the boxed breakdown below it shows K (p. 2).
