# Yageo RC_L series — general-purpose thick-film chip resistors, 0201 to 2512

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "passive::ChipResistor",
  "parts_pattern": "R_[0-9]+[RKM][0-9]*_[FJ]_(0201|0402|0603|0805|1206|1210|2010|2512)",
  "variants": [
    "R0201",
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
      "mfr": "Yageo",
      "mpn_pattern": "RC(0201|0402|0603|0805|1206|1210|2010|2512)[FJ][RK]-07\\d+[RKM]?\\d*L",
      "lcsc": null
    }
  ],
  "source": {
    "title": "General Purpose Chip Resistors RC_L series, sizes 0075 to 2512",
    "revision": "Product specification V.14, 2025-11-14",
    "url": "https://yageogroup.com/component-documentation/download/datasheet/RC0201FR-071RL?lang=en",
    "retrieved_from": null,
    "sha256": "7b6f0ae72708ca4b38126f84b5407a3e970a94cb60bc1a0afdaeb25a23d839bb",
    "pages": 11,
    "evidence": "docs/yageo_rc_series_datasheet_en.pdf"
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

- Body dimensions L × W per size (mm): 0201 0.60 × 0.30, 0402 1.00 × 0.50, 0603 1.60 × 0.80, 0805 2.00 × 1.25, 1206 3.10 × 1.60, 1210 3.10 × 2.60, 2010 5.00 × 2.50, 2512 6.35 × 3.10; terminations I1/I2 are in the same table (p. 4, Table 1).
- The RC_L datasheet gives no land pattern; it refers to the separate "Chip resistors mounting" data sheet (p. 6). The library's `RESC_<size>` lands (passive 1.0.0) are derived under IPC-7351B density N from this datasheet's Table 1 (L, W, I1, I2) together with Vishay CRCW (`lib/passive/docs/README.md`, "Lands (passive 1.0.0)").
- Power derates linearly from 100% at 70 °C to 0 at 155 °C (0402 to 2512, Fig. 10-1) or at 125 °C (0201, Fig. 10-2) (p. 7). Budget copper and placement for the derated power, not the 70 °C rating.
- Board-flex qualification bends 5 mm for 0201/0402, 3 mm for 0603/0805 and 2 mm for 1206 and larger (p. 9): keep the large sizes away from board edges and V-scores.
- MSL class 1 (p. 2).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -200 | ppm/°C | TCR, RC0201 | Min | 22 | p. 5 |
| -200 | ppm/°C | TCR, RC0402 to RC2512 | Min | 22 | pp. 5–6 |
| -100 | ppm/°C | TCR, RC0201 | Min | 22 | p. 5 |
| -100 | ppm/°C | TCR, RC0402 to RC2512 | Min | 22 | pp. 5–6 |
| -55 | °C | Operating temperature, RC0201 | Min | 19 | p. 5, p. 7 |
| -55 | °C | Operating temperature, RC0402 to RC2512 | Min | 19 | pp. 5–7 |
| 0.5 | A | Jumper rated current, RC0201 | Max | 19 | p. 5 |
| 1 | W | Rated power, RC2512 | Max | 22 | p. 6, p. 7 |
| 1 Ω | — | Resistance range, ±1% (E24/E96) | Min | 22 | pp. 5–6 |
| 1 Ω | — | Resistance range, ±5% (E24) | Min | 22 | pp. 5–6 |
| 1 Ω | — | Resistance range, ±5% (E24) | Min | 22 | pp. 5–6 |
| 1.0 | A | Jumper maximum current, RC0201 | Limit | 7 | p. 5 |
| 1.0 | A | Jumper rated current, RC0402 / RC0603 | Max | 19 | p. 5 |
| 1/10 | W | Rated power, RC0603 | Max | 22 | p. 5, p. 7 |
| 1/16 | W | Rated power, RC0402 | Max | 22 | p. 5, p. 7 |
| 1/2 | W | Rated power, RC1210 | Max | 22 | p. 6, p. 7 |
| 1/20 | W | Rated power, RC0201 | Max | 22 | p. 5, p. 7 |
| 1/4 | W | Rated power, RC1206 | Max | 22 | p. 6, p. 7 |
| 1/8 | W | Rated power, RC0805 | Max | 22 | p. 5, p. 7 |
| ±1.0 / ±5.0 | % | Tolerance code F / J | Typ | 22 | p. 2 |
| 2.0 | A | Jumper maximum current, RC0402 / RC0603 | Limit | 7 | p. 5 |
| 2.0 | A | Jumper rated current, RC0805 to RC2512 | Max | 19 | pp. 5–6 |
| 3/4 | W | Rated power, RC2010 | Max | 22 | p. 6, p. 7 |
| 5.0 | A | Jumper maximum current, RC0805 | Limit | 7 | p. 5 |
| 10 MΩ | — | Resistance range, ±1% (E24/E96) | Max | 22 | pp. 5–6 |
| 10.0 | A | Jumper maximum current, RC1206 / RC1210 / RC2010 / RC2512 | Limit | 7 | p. 6 |
| 22 MΩ | — | Resistance range, ±5% (E24) | Max | 22 | pp. 5–6 |
| 25 | V | Maximum working voltage, RC0201 | Max | 19 | p. 5 |
| 50 | V | Maximum overload voltage, RC0201 | Limit | 7 | p. 5 |
| 50 | V | Maximum working voltage, RC0402 | Max | 19 | p. 5 |
| 50 / 100 / 150 / 300 | V | Dielectric withstanding voltage, RC0201 / RC0402 / RC0603 / RC0805 | Limit | 7 | p. 5 |
| < 50 | mΩ | Jumper (0 Ω) resistance | Max | 22 | pp. 5–6 |
| 70 | °C | Ambient for full rated power (linear derating above, Fig. 10-1/10-2) | Max | 19 | p. 7 |
| 75 | V | Maximum working voltage, RC0603 | Max | 19 | p. 5 |
| +100 | ppm/°C | TCR, RC0402 to RC2512 | Max | 22 | pp. 5–6 |
| 100 | V | Maximum overload voltage, RC0402 | Limit | 7 | p. 5 |
| 100 MΩ | — | Resistance range, ±5% (E24) | Max | 22 | pp. 5–6 |
| +125 | °C | Operating temperature, RC0201 | Max | 19 | p. 5, p. 7 |
| 150 | V | Maximum overload voltage, RC0603 | Limit | 7 | p. 5 |
| 150 | V | Maximum working voltage, RC0805 | Max | 19 | p. 5 |
| +155 | °C | Operating temperature, RC0402 to RC2512 | Max | 19 | pp. 5–7 |
| +200 | ppm/°C | TCR, RC0201 | Max | 22 | p. 5 |
| +200 | ppm/°C | TCR, RC0402 to RC2512 | Max | 22 | pp. 5–6 |
| 200 | V | Maximum working voltage, RC1206 / RC1210 / RC2010 / RC2512 | Max | 19 | p. 6 |
| 300 | V | Maximum overload voltage, RC0805 | Limit | 7 | p. 5 |
| +350 | ppm/°C | TCR, RC0201 | Max | 22 | p. 5 |
| 400 | V | Maximum overload voltage, RC1206 | Limit | 7 | p. 6 |
| 500 | V | Dielectric withstanding voltage, RC1206 / RC1210 / RC2010 / RC2512 | Limit | 7 | p. 6 |
| 500 | V | Maximum overload voltage, RC1210 / RC2010 / RC2512 (1 W) | Limit | 7 | p. 6 |
| √(P × R) or the max working voltage, whichever is less | V | Continuous working voltage | Max | 19 | p. 7 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The datasheet has no "absolute maximum ratings" table. The rows below are its maximum overload voltage, dielectric withstanding voltage and jumper maximum current columns (see "Not established by the sources").

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Maximum overload voltage, RC0201 | 50 | V | p. 5 |
| Maximum overload voltage, RC0402 | 100 | V | p. 5 |
| Maximum overload voltage, RC0603 | 150 | V | p. 5 |
| Maximum overload voltage, RC0805 | 300 | V | p. 5 |
| Maximum overload voltage, RC1206 | 400 | V | p. 6 |
| Maximum overload voltage, RC1210 / RC2010 / RC2512 (1 W) | 500 | V | p. 6 |
| Dielectric withstanding voltage, RC0201 / RC0402 / RC0603 / RC0805 | 50 / 100 / 150 / 300 | V | p. 5 |
| Dielectric withstanding voltage, RC1206 / RC1210 / RC2010 / RC2512 | 500 | V | p. 6 |
| Jumper maximum current, RC0201 | 1.0 | A | p. 5 |
| Jumper maximum current, RC0402 / RC0603 | 2.0 | A | p. 5 |
| Jumper maximum current, RC0805 | 5.0 | A | p. 5 |
| Jumper maximum current, RC1206 / RC1210 / RC2010 / RC2512 | 10.0 | A | p. 6 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | A | termination (either end) | passive | Resistor terminal; not polarised | p. 4 |
| 2 | B | termination (other end) | passive | Resistor terminal; not polarised | p. 4 |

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
| Operating temperature, RC0201 | -55 | +125 | °C | p. 5, p. 7 |
| Operating temperature, RC0402 to RC2512 | -55 | +155 | °C | pp. 5–7 |
| Ambient for full rated power (linear derating above, Fig. 10-1/10-2) | — | 70 | °C | p. 7 |
| Continuous working voltage | — | √(P × R) or the max working voltage, whichever is less | V | p. 7 |
| Maximum working voltage, RC0201 | — | 25 | V | p. 5 |
| Maximum working voltage, RC0402 | — | 50 | V | p. 5 |
| Maximum working voltage, RC0603 | — | 75 | V | p. 5 |
| Maximum working voltage, RC0805 | — | 150 | V | p. 5 |
| Maximum working voltage, RC1206 / RC1210 / RC2010 / RC2512 | — | 200 | V | p. 6 |
| Jumper rated current, RC0201 | — | 0.5 | A | p. 5 |
| Jumper rated current, RC0402 / RC0603 | — | 1.0 | A | p. 5 |
| Jumper rated current, RC0805 to RC2512 | — | 2.0 | A | pp. 5–6 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- No absolute-maximum table exists (pp. 4–6). Maximum overload voltage is used in the short-time overload test at 2.5 × RCWV or that voltage, whichever is less, for 5 s (p. 9); the datasheet does not call it a damage threshold or give a pulse/surge rating.
- Whether the jumper maximum current is a short-time or continuous limit, and how jumper current derates with temperature, are not stated (pp. 5–6).
- Recommended land pattern and soldering profile are in "Chip resistors mounting" (p. 6), and tape/reel dimensions in "Chip resistors packing" (p. 7); neither document is in the repository.
- The datasheet does not number the terminations; pad 1 = A and pad 2 = B is the library's convention.
- Thermal resistance, current noise, voltage coefficient and inductance are not given.
- Which individual value codes Yageo actually produces is not listed; the library filters MPNs with an official-endpoint snapshot (`tools/passive_data/yageo_verified.json`), so some sizes ship fewer than 799 ±1% values.

## 22. Usage notes

RC_L is Yageo's general-purpose thick-film chip resistor series with lead-free (Ni / matte tin) terminations (p. 2, p. 4). It is the primary entry of every generated `passive` resistor `R_<value>_<F|J>_<size>`: ±1% (F) and ±5% (J) values from 1 Ω to 10 MΩ plus a ±5% zero-ohm jumper `R_0R_J_<size>`, all at the standard-power `-07` rating (p. 2). The choice between sizes is decided by rated power at 70 °C and maximum working voltage, which both rise with size (pp. 5–6). Do not use these parts where TCR better than ±100 ppm/°C or a pulse/surge rating is required (pp. 5–6); RC_L also has ±0.5% (D) and ±0.1% (B) codes (p. 2), but the library ships only F and J.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Rated power, RC0201 | — | — | 1/20 | W | at 70 °C, standard power | p. 5, p. 7 |
| Rated power, RC0402 | — | — | 1/16 | W | at 70 °C, standard power | p. 5, p. 7 |
| Rated power, RC0603 | — | — | 1/10 | W | at 70 °C, standard power | p. 5, p. 7 |
| Rated power, RC0805 | — | — | 1/8 | W | at 70 °C, standard power | p. 5, p. 7 |
| Rated power, RC1206 | — | — | 1/4 | W | at 70 °C, standard power | p. 6, p. 7 |
| Rated power, RC1210 | — | — | 1/2 | W | at 70 °C | p. 6, p. 7 |
| Rated power, RC2010 | — | — | 3/4 | W | at 70 °C | p. 6, p. 7 |
| Rated power, RC2512 | — | — | 1 | W | at 70 °C, standard power | p. 6, p. 7 |
| Tolerance code F / J | — | ±1.0 / ±5.0 | — | % | J is also the code for jumpers | p. 2 |
| Resistance range, ±1% (E24/E96) | 1 Ω | — | 10 MΩ | — | every size 0201 to 2512, standard power | pp. 5–6 |
| Resistance range, ±5% (E24) | 1 Ω | — | 100 MΩ | — | RC0201, RC0402, RC0805, RC1206 | pp. 5–6 |
| Resistance range, ±5% (E24) | 1 Ω | — | 22 MΩ | — | RC0603, RC1210, RC2010, RC2512 | pp. 5–6 |
| Jumper (0 Ω) resistance | — | — | < 50 | mΩ | every size | pp. 5–6 |
| TCR, RC0201 | -100 | — | +350 | ppm/°C | 1 Ω ≤ R ≤ 10 Ω | p. 5 |
| TCR, RC0201 | -200 | — | +200 | ppm/°C | 10 Ω < R ≤ 100 MΩ | p. 5 |
| TCR, RC0402 to RC2512 | -200 | — | +200 | ppm/°C | 1 Ω ≤ R ≤ 10 Ω | pp. 5–6 |
| TCR, RC0402 to RC2512 | -100 | — | +100 | ppm/°C | 10 Ω < R ≤ 10 MΩ | pp. 5–6 |
| TCR test temperatures | — | — | — | °C | +25/–55 and +25/+125, MIL-STD-202 method 304 | p. 8 |

**Typical application.**

- No external parts are required. A or B may go to either net; the two terminations are identical (p. 4, Fig. 9).
- Reading a library MPN, e.g. `RC0402FR-0710KL` (p. 2): `RC` series; `0402` size; `F` tolerance (F = ±1%, J = ±5%); `R` packing (R = paper taping reel, K = embossed taping reel); `-` TCR "based on spec"; `07` = 7-inch reel and standard power; `10K` value code with R/K/M as the decimal point (`97R6` = 97.6 Ω, `9K76` = 9760 Ω, `1M` = 1 MΩ); `L` default ordering code.
- The datasheet's own example `RC0402JR-07100KL` is 100 kΩ ±5% in 0402 on a 7-inch reel of 10,000 (p. 2, p. 7).
- Jumpers are ordered with tolerance code J (p. 2); the library spells them `RC<size>J<R|K>-070RL`.
- RC2010 and RC2512 exist only on embossed taping reels, which is why the library uses `K` for those two sizes and `R` for 0201 to 1210 (p. 7).

**Pitfalls.**

- Rated power applies only at or below 70 °C ambient; above it, use Fig. 10-1/10-2 (p. 7).
- Small sizes are voltage-limited: 0201 is 25 V and 0402 50 V maximum working voltage (p. 5). For high resistance the √(P × R) limit exceeds that, so the working-voltage cap governs, not power (p. 7).
- The 0201 tops out at +125 °C, not +155 °C like the other sizes (p. 5, p. 7).
- A 0R jumper is rated by current: 0.5 A for 0201, 1.0 A for 0402/0603, 2.0 A for 0805 and larger (pp. 5–6). Do not place a 0201/0402 0R in a supply path above its rated current.
- The datasheet also lists double-power ratings (0402 1/8 W, 0603 1/5 W, 0805 1/4 W, 1206 1/2 W, 2512 2 W), ordered with reel codes `7W`/`3W` (p. 2, pp. 5–7). The library ships only `-07` standard-power parts; never assume the higher rating.
- Do not swap the packing letter: `RC2512FR-…` / `RC2010FR-…` are not orderable because those sizes have no paper reel (p. 7).
- The resistor is a passive pair: an ERC "direction" or polarity check on A/B means nothing physically (p. 4).
