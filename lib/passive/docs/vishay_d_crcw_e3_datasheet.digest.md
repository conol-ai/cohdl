# Vishay D/CRCW e3 series: thick-film chip resistors, 0402 to 2512 (library alternate)

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "passive::ChipResistor",
  "parts_pattern": "R_.*_(0402|0603|0805|1206|1210|2010|2512)",
  "variants": [
    "R0402",
    "R0603",
    "R0805",
    "R1206",
    "R1210",
    "R2010",
    "R2512"
  ],
  "identities": [
    {
      "mfr": "Vishay",
      "mpn_pattern": "CRCW(0402|0603|0805|1206|1210|2010|2512)(\\d{3}[RKM]|\\d{2}[RKM]\\d|\\d[RKM]\\d{2})(FKED|JNED)",
      "lcsc": null
    }
  ],
  "source": {
    "title": "D/CRCW e3, Standard Thick Film Chip Resistors",
    "revision": "Document 20035, revision 14-Apr-2026",
    "url": "https://www.vishay.com/docs/20035/dcrcwe3.pdf",
    "retrieved_from": null,
    "sha256": "efd5a87e03985e46a025634b66230116a4b2ca1081adf4236332253d841b00bd",
    "pages": 13,
    "evidence": "docs/vishay_d_crcw_e3_datasheet.pdf"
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

- Vishay reflow lands for 0402 to 2512 (G gap / Y pad length / X pad width / Z outer span, mm) (p. 11):
  - 0402: 0.45 / 0.6 / 0.6 / 1.65
  - 0603: 0.75 / 0.75 / 1.00 / 2.25
  - 0805: 1.00 / 0.95 / 1.45 / 2.90
  - 1206: 1.50 / 1.05 / 1.80 / 3.60
  - 1210: 1.70 / 1.10 / 2.80 / 3.90
  - 2010: 3.50 / 1.45 / 2.80 / 6.40
  - 2512: 4.75 / 1.45 / 3.50 / 7.65
- The same page gives wave-soldering lands for 0603 and larger, and none for 0402 (p. 11).
- 0201 solder pads: a = 0.28, b = 0.43, l = 0.23 mm (`vishay_crcw0201_e3_datasheet.pdf` page 2). In the drawing, a is the pad length, b the pad width and l the gap.
- The library's `RESC_<size>` lands (passive 1.0.0) are derived under IPC-7351B density N as the envelope over the Yageo RC_L and Vishay CRCW bodies, using these pages' dimension tables (`vishay_crcw0201_e3_datasheet.pdf` page 2; p. 11); Vishay's recommended pads are a cross-check, not copied (`lib/passive/docs/README.md`, "Lands (passive 1.0.0)").
- Body L × W (mm), 0402 to 2512 (p. 11): 1.0 × 0.5, 1.55 × 0.85, 2.0 × 1.25, 3.2 × 1.6, 3.2 × 2.5, 5.0 × 2.5 and 6.3 × 3.15.
- Body L × W, 0201: 0.6 × 0.3 mm (`vishay_crcw0201_e3_datasheet.pdf` page 2). The 0201 is not marked (`vishay_crcw0201_e3_datasheet.pdf` page 2).
- Rated power depends on the solder-point temperature, the placement density and the substrate (`vishay_crcw0201_e3_datasheet.pdf` page 1; p. 1). Size copper for the derated power.
- The substrate-bending qualification uses a 2 mm bend depth (`vishay_crcw0201_e3_datasheet.pdf` page 3; p. 10).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 | °C | Operating temperature, 0402 to 2512 | Min | 19 | p. 1 |
| 0.063 / 0.10 | W | Rated dissipation P70, CRCW0402 | Max | 22 | p. 1, p. 2 |
| 0.10 / 0.125 | W | Rated dissipation P70, CRCW0603 | Max | 22 | p. 1, p. 2 |
| 0.125 / 0.25 | W | Rated dissipation P70, CRCW0805 | Max | 22 | p. 1, p. 2 |
| 0.25 / 0.5 | W | Rated dissipation P70, CRCW1206 / 1210 | Max | 22 | p. 1 |
| 0.75 / 1.0 | W | Rated dissipation P70, CRCW2010 / 2512 | Max | 22 | p. 1 |
| 1 / 2 | % | Resistance change, 1000 h at P70, 0402 to 0805 | Max | 22 | p. 2 |
| 1 Ω | — | Resistance, ±1%, TCR ±100 ppm/K (K), 0402 to 2512 | Min | 22 | p. 2 |
| 1 Ω | — | Resistance, ±5%, TCR ±200 ppm/K (N), 0402 to 2512 | Min | 22 | p. 2 |
| 1.5 / 2.0 / 2.5 / 3.5 | A | Jumper Imax, 0402 / 0603 / 0805 / 1206 | Limit | 7 | p. 2 |
| 5.0 / 6.0 / 7.0 | A | Jumper Imax, 1210 / 2010 / 2512 | Limit | 7 | p. 2 |
| 10 MΩ | — | Resistance, ±1%, TCR ±100 ppm/K (K), 0402 to 2512 | Max | 22 | p. 2 |
| 10 MΩ | — | Resistance, ±5%, TCR ±200 ppm/K (N), 0402 to 2512 | Max | 22 | p. 2 |
| 20 | mΩ | Jumper resistance, 0402 to 2512 | Max | 22 | p. 2 |
| 50 (standard) / 75 (extended) | V | Umax, 0402 | Limit | 7 | p. 2 |
| 70 | °C | Ambient for full P70; linear derating above it to 0 at 155 °C | Max | 19 | p. 6 |
| 75 / 150 | V | Umax, 0603 / 0805 | Limit | 7 | p. 1, p. 2 |
| 100 / 100 / 200 | V | Insulation voltage Uins (1 min), 0402 / 0603 / 0805 | Limit | 7 | p. 1 |
| +155 | °C | Operating temperature, 0402 to 2512 | Max | 19 | p. 1 |
| 155 | °C | Permissible film temperature | Limit | 7 | p. 1 |
| 200 / 200 | V | Umax, 1206 / 1210 | Limit | 7 | p. 1 |
| 300 | V | Insulation voltage Uins (1 min), 1206 / 1210 / 2010 / 2512 | Limit | 7 | p. 1 |
| 400 / 500 | V | Umax, 2010 / 2512 | Limit | 7 | p. 1 |
| Umax | V | Continuous voltage: U = √(P70 × R), but not above Umax | Max | 19 | p. 9 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

Neither datasheet has an "absolute maximum ratings" table. The rows below are the limiting element voltage, the insulation voltage and the jumper current. Each datasheet gives these as ratings.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Umax, 0402 | 50 (standard) / 75 (extended) | V | p. 2 |
| Umax, 0603 / 0805 | 75 / 150 | V | p. 1, p. 2 |
| Umax, 1206 / 1210 | 200 / 200 | V | p. 1 |
| Umax, 2010 / 2512 | 400 / 500 | V | p. 1 |
| Insulation voltage Uins (1 min), 0402 / 0603 / 0805 | 100 / 100 / 200 | V | p. 1 |
| Insulation voltage Uins (1 min), 1206 / 1210 / 2010 / 2512 | 300 | V | p. 1 |
| Permissible film temperature | 155 | °C | p. 1 |
| Jumper Imax, 0402 / 0603 / 0805 / 1206 | 1.5 / 2.0 / 2.5 / 3.5 | A | p. 2 |
| Jumper Imax, 1210 / 2010 / 2512 | 5.0 / 6.0 / 7.0 | A | p. 2 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | A | termination (either end) | passive | Resistor terminal; not polarised | p. 11 |
| 2 | B | termination (other end) | passive | Resistor terminal; not polarised | p. 11 |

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
| Operating temperature, 0402 to 2512 | -55 | +155 | °C | p. 1 |
| Ambient for full P70; linear derating above it to 0 at 155 °C | — | 70 | °C | p. 6 |
| Continuous voltage: U = √(P70 × R), but not above Umax | — | Umax | V | p. 9 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- Packaging code `ED` is listed only for 0201, 0402 and 0603 (`vishay_crcw0201_e3_datasheet.pdf` page 2; p. 3).
  - For 0805, 1206 and 1210 the D/CRCW table lists only EA/EC. For 2010 it lists only EF, and for 2512 only EG/EH (p. 3).
  - So 4,832 library alternates (`CRCW0805…` to `CRCW2512…`, ending `ED`) use a packaging code these datasheets do not define. The generator applies `FKED`/`JNED` to every size (`tools/gen_passive.py`, `emit_resistors`).
- Whether Vishay will supply the 0201 codes outside the TCR ranges (see Pitfalls) is not established.
- No absolute-maximum table, thermal resistance, or pulse rating in numbers is given. The pulse load and pulse voltage limits are graphs only (p. 5).
- The pulse curves cover 0402 to 2512; the 0201 datasheet has none (`vishay_crcw0201_e3_datasheet.pdf` pages 1–4).
- The D/CRCW jumper Imax has no stated temperature or duration (p. 2). The library has no Vishay jumper.
- Neither datasheet numbers the terminations. Pad 1 = A and pad 2 = B is the library's convention.
- Which individual E24/E96 values Vishay produces is not checked against an endpoint, as it is for Yageo (`lib/passive/docs/README.md`).

## 22. Usage notes

CRCW e3 is Vishay's thick-film chip resistor family with pure tin on nickel terminations (`vishay_crcw0201_e3_datasheet.pdf` page 1; p. 4). The 0201 size is in a separate "commodity" datasheet; 0402 to 2512 are D/CRCW e3, which is AEC-Q200 qualified (`vishay_crcw0201_e3_datasheet.pdf` page 1; p. 1). In the library it is only the alternate entry of each generated `R_<value>_<F|J>_<size>` part. The Yageo RC_L primary is described in `yageo_rc_series_datasheet_en.digest.md`. The library uses `…FKED` for ±1% / ±100 ppm/K and `…JNED` for ±5% / ±200 ppm/K, from 1 Ω to 10 MΩ. The zero-ohm parts `R_0R_J_<size>` have no Vishay entry. Rated power at 70 °C matches the Yageo primary in the standard operation mode. Limiting voltages and the 0201 temperature range differ (see Pitfalls). Not every library MPN is covered by the datasheets' ordering tables (see Not established).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Rated dissipation P70, CRCW0402 | — | — | 0.063 / 0.10 | W | standard / extended operation mode | p. 1, p. 2 |
| Rated dissipation P70, CRCW0603 | — | — | 0.10 / 0.125 | W | standard / extended operation mode | p. 1, p. 2 |
| Rated dissipation P70, CRCW0805 | — | — | 0.125 / 0.25 | W | standard / extended operation mode | p. 1, p. 2 |
| Rated dissipation P70, CRCW1206 / 1210 | — | — | 0.25 / 0.5 | W | at 70 °C | p. 1 |
| Rated dissipation P70, CRCW2010 / 2512 | — | — | 0.75 / 1.0 | W | at 70 °C | p. 1 |
| Resistance, ±1%, TCR ±100 ppm/K (K), 0402 to 2512 | 1 Ω | — | 10 MΩ | — | E24; E96; every size except 1218 | p. 2 |
| Resistance, ±5%, TCR ±200 ppm/K (N), 0402 to 2512 | 1 Ω | — | 10 MΩ | — | E24; every size except 1218 | p. 2 |
| TCR test temperatures, 0402 to 2512 | — | — | — | °C | (20 / -55 / 20) and (20 / 155 / 20) | p. 8 |
| Jumper resistance, 0402 to 2512 | — | — | 20 | mΩ | jumpers are not used by the library | p. 2 |
| Resistance change, 1000 h at P70, 0402 to 0805 | — | — | 1 / 2 | % | standard / extended mode, stability class 1 | p. 2 |

**Typical application.**

- No external parts are required. A and B are interchangeable because the two terminations are identical in the dimension drawings (`vishay_crcw0201_e3_datasheet.pdf` page 2; p. 11).
- Reading a library MPN, e.g. `CRCW04021K58FKED`: `CRCW` model, `0402` size, `1K58` value, `F` tolerance, `K` TCR, `ED` packaging (p. 3).
- The value is four characters, with R, K or M as the decimal point: `562R` = 562 Ω, `1K00` = 1 kΩ, `0000` = jumper (`vishay_crcw0201_e3_datasheet.pdf` page 2; p. 3). The library's `vishay_code` always writes three significant digits, e.g. `1R00` and `10M0`.
- Tolerance: F = ±1%, J = ±5%, Z = jumper. TCR: K = ±100 ppm/K, N = ±200 ppm/K, 0 = jumper. X = -200/+400 ppm/K is defined for 0201 only (`vishay_crcw0201_e3_datasheet.pdf` page 2; p. 3).
- So the library's `FKED` means ±1%, ±100 ppm/K, packaging ED, and `JNED` means ±5%, ±200 ppm/K, packaging ED.
- What ED means depends on the size:
  - 0201: ET7, 10 000 pieces, 180 mm / 7" reel, 8 mm paper tape, 2 mm pitch (`vishay_crcw0201_e3_datasheet.pdf` page 2).
  - 0402: ET7, 10 000 pieces, Ø 180 mm / 7" reel, 8 mm paper tape, 2 mm pitch (p. 3).
  - 0603: ET3, 10 000 pieces, Ø 180 mm / 7" reel, 2 mm pitch (p. 3).

**Pitfalls.**

- P70 applies at or below 70 °C ambient. Above that, power derates linearly to zero at 155 °C (`vishay_crcw0201_e3_datasheet.pdf` page 3; p. 6).
- The front-page ratings for 0402, 0603 and 0805 (0.10, 0.125 and 0.25 W) are extended-mode values (p. 1, p. 2).
  - The standard-mode values are 0.063, 0.10 and 0.125 W.
  - Extended mode allows ≤ 2% drift after 1000 h, against ≤ 1% in standard mode (p. 2).
  - The part number has no field for the mode (p. 3), so design to the standard values.
- Small sizes are limited by voltage. Umax is 30 V for 0201, and 50 V for 0402 in standard mode (`vishay_crcw0201_e3_datasheet.pdf` page 1; p. 2). At high resistance values, Umax rather than √(P70 × R) is the limit (p. 9).
- Differences from the Yageo RC_L primary (`yageo_rc_series_datasheet_en.digest.md`):
  - Umax for 2010 and 2512 is 400 / 500 V for Vishay, against 200 V for Yageo (p. 1). Do not design to the Vishay figure: the primary may be placed.
  - The 0201 operates to +155 °C for Vishay, against +125 °C for Yageo (`vishay_crcw0201_e3_datasheet.pdf` page 1).
  - 0201 Umax is 30 V for Vishay, against 25 V for Yageo (`vishay_crcw0201_e3_datasheet.pdf` page 1).
  - Vishay's ±1% K grade is ±100 ppm/K down to 1 Ω in 0402 to 2512, where Yageo allows ±200 ppm/K at 10 Ω and below (p. 2).
  - Vishay insulation voltages are lower than Yageo's withstanding voltages for 0603 and larger (p. 1).
- 0201 TCR grades cover narrower ranges (`vishay_crcw0201_e3_datasheet.pdf` page 1):
  - ±100 ppm/K at ±1% covers only 47.0 Ω to 1 MΩ.
  - ±200 ppm/K at ±5% starts at 10.0 Ω.
  - Of the library's 0201 alternates, 304 `FKED` codes (1 Ω to 46.4 Ω and 1.02 MΩ to 10 MΩ) and 24 `JNED` codes (1 Ω to 9.1 Ω) fall outside the ranges the datasheet lists.
- Do not copy the 0201 example "CRCW02011K00FNED" without checking it: its header says N, but the boxed breakdown below it shows K (`vishay_crcw0201_e3_datasheet.pdf` page 2).
