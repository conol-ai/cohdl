# Yageo CC series — general-purpose MLCCs, NP0/C0G, 0201 to 1206

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "passive::MLCC",
  "parts_pattern": "C_.*_C0G_(0201|0402|0603|0805|1206)",
  "variants": [
    "C0201",
    "C0402",
    "C0603",
    "C0805",
    "C1206"
  ],
  "identities": [
    {
      "mfr": "Yageo",
      "mpn_pattern": "CC(0201|0402|0603|0805|1206)JRNPO[0789AY]BN(\\d{3}|\\dR\\d)",
      "lcsc": null
    }
  ],
  "source": {
    "title": "Surface-Mount Ceramic Multilayer Capacitors, General purpose, Class 1, NP0, 16 V to 250 V",
    "revision": "Product specification V.21, 2025-05-14",
    "url": "https://yageogroup.com/component-documentation/download/datasheet/CC0402JRNPO0BN100?lang=en",
    "retrieved_from": null,
    "sha256": "d1c53cd79d37157ff17a277cfd323e305eac3fa99e01652faef28b808ee190b2",
    "pages": 23,
    "evidence": "docs/yageo_cc_series_datasheet_en.pdf"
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

- Body L × W (mm): 0201 0.6 × 0.3, 0402 1.0 × 0.5, 0603 1.6 × 0.8, 0805 2.0 × 1.25, 1206 3.2 × 1.6; tolerances and thickness T depend on dielectric and value (p. 3, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 3, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 3). Thickness codes per value are in the capacitance tables; a 1206 X7R reaches T = 1.6 mm (dimension codes FC/FD, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` pages 3, 7).
- None of the three documents gives a land pattern. The library's `CAPC_<size>` lands (passive 1.0.0) are derived under IPC-7351B density N from these documents' Table 1 dimensions and termination bands, per dimension code (`lib/passive/docs/README.md`, "Lands (passive 1.0.0)").
- Soldering method, C0G: reflow for all sizes, wave only for 0603, 0805 and 1206 (p. 18). X5R: 0201 reflow only; wave is allowed only up to 100 nF (0402), 1 µF (0603), 2.2 µF (0805, 1206) (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 13). X7R: 0402 and smaller reflow only; wave up to 1.0 µF (0603), 2.2 µF (0805), 4.7 µF (1206) (`yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 15).
- Bending test: 1 mm bend on a 5 mm radius jig; class-2 limit ΔC/C ±10% general purpose, ±12.5% high capacitance (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 15, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 22). Keep class-2 parts away from board edges, V-scores and connectors.
- MSL level 1 (p. 2, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 2, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 2).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 | °C | Operating temperature, C0G | Min | 19 | p. 17 |
| -30 | ppm/°C | Temperature coefficient, C0G | Min | 22 | p. 17, p. 19 |
| 0.1 | % | Dissipation factor, C0G | Max | 22 | p. 17 |
| 0.22 pF | — | Capacitance range, NP0/C0G document | Min | 22 | p. 17 |
| 1 | Vrms | Measurement, C0G | Typ | 22 | p. 19 |
| 1 / (400 + 20C) | — | Dissipation factor, C0G | Max | 22 | p. 17 |
| 1.0 × Ur | V | Damp heat with load (qualification), 500 h at 40 °C, 90 to 95% RH | Max | 19 | p. 21 |
| 1.3 × Ur + 100 | V | Voltage proof test, 200 V < Ur ≤ 500 V | Limit | 7 | p. 21 |
| 1.5 × Ur + 100 | V | Voltage proof test, 100 V < Ur ≤ 200 V | Limit | 7 | p. 21 |
| 2.0 × Ur (≤ 100 V); 1.5 × Ur (200/250 V) | V | Endurance test, C0G, 1,000 h at 125 °C | Limit | 7 | p. 21 |
| 2.5 × Ur | V | Voltage proof test, Ur ≤ 100 V (1 min, 7.5 mA) | Limit | 7 | p. 21 |
| ±5 | % | Tolerance, C0G (code J) | Typ | 22 | p. 2, p. 17 |
| 10 GΩ or 500 s | — | Insulation resistance, C0G | Min | 22 | p. 17 |
| 16 | V | Rated voltage codes, C0G | Min | 22 | p. 2 |
| +30 | ppm/°C | Temperature coefficient, C0G | Max | 22 | p. 17, p. 19 |
| 100 nF | — | Capacitance range, NP0/C0G document | Max | 22 | p. 17 |
| +125 | °C | Operating temperature, C0G | Max | 19 | p. 17 |
| 250 | V | Rated voltage codes, C0G | Max | 22 | p. 2 |
| 260 ± 5 | °C | Resistance to soldering heat test, solder bath, 10 ± 0.5 s | Limit | 7 | p. 20 |
| Ur, the rated voltage of the part's voltage code | V | DC voltage across the part | Max | 19 | p. 2 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The three documents have no absolute-maximum table. The rows below are qualification test stresses from their "Tests and requirements" tables, not damage thresholds or permitted operating levels (see "Not established by the sources").

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Voltage proof test, Ur ≤ 100 V (1 min, 7.5 mA) | 2.5 × Ur | V | p. 21 |
| Voltage proof test, 100 V < Ur ≤ 200 V | 1.5 × Ur + 100 | V | p. 21 |
| Voltage proof test, 200 V < Ur ≤ 500 V | 1.3 × Ur + 100 | V | p. 21 |
| Endurance test, C0G, 1,000 h at 125 °C | 2.0 × Ur (≤ 100 V); 1.5 × Ur (200/250 V) | V | p. 21 |
| Resistance to soldering heat test, solder bath, 10 ± 0.5 s | 260 ± 5 | °C | p. 20 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | A | termination (either end) | passive | Capacitor terminal; not polarised | p. 3 |
| 2 | B | termination (other end) | passive | Capacitor terminal; not polarised | p. 3 |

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
| Operating temperature, C0G | -55 | +125 | °C | p. 17 |
| DC voltage across the part | — | Ur, the rated voltage of the part's voltage code | V | p. 2 |
| Damp heat with load (qualification), 500 h at 40 °C, 90 to 95% RH | — | 1.0 × Ur | V | p. 21 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- No absolute-maximum table exists. The voltage-proof, endurance and solder-bath values above are test conditions (pp. 20–21, `yageo_x5r_4v_to_50v_datasheet_en.pdf` pages 16–18, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` pages 22–26); no surge, transient or reverse-voltage rating is given.
- DC-bias behaviour is not quantified. For C0G, Fig. 7 "Typical capacitance change ... as a function of DC voltage" shows only axes (±10%, 0 to 50 V) with no curve in this revision (p. 17); X5R and X7R have no such figure.
- Capacitance ageing of the class-2 dielectrics is not stated in any of the three documents.
- ESR, impedance and self-resonance are only typical plots for a few values (`yageo_x5r_4v_to_50v_datasheet_en.pdf` pages 11–13, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` pages 16–19); there is no tabulated ESR or ripple-current rating.
- Recommended land pattern and reflow profile are not given; only the allowed soldering method per size (p. 18, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 13, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 15).
- The documents do not number the terminations; pad 1 = A and pad 2 = B is the library's convention.
- Which exact part numbers Yageo produces is not derivable from the tables; the library relies on `tools/passive_data/yageo_mlcc.json` and the endpoint snapshot of 2026-07-25.

## 22. Usage notes

Yageo CC is a family of multilayer ceramic chip capacitors with lead-free NiSn terminations, specified in three documents by dielectric: class-1 NP0 (C0G), and class-2 X5R and X7R (p. 3, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 3, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 3). It is the primary entry of every generated `passive` MLCC part `C_<value>_<voltage>_<C0G|X5R|X7R>_<size>`: C0G at ±5% (J), X5R and X7R at ±10% (K), all on 7-inch paper/PE reels (p. 2, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 2, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 2). The choice is decided by dielectric: C0G changes at most ±30 ppm/°C, while X5R and X7R may change ±15% over temperature, and X5R is rated only to +85 °C (p. 17, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 9, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 14). None of the three documents quantifies capacitance loss under DC bias for X5R or X7R, so do not use the nominal value of a class-2 part where the effective capacitance at the working voltage matters without another source.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Capacitance range, NP0/C0G document | 0.22 pF | — | 100 nF | — | all sizes of the document | p. 17 |
| Tolerance, C0G (code J) | — | ±5 | — | % | J is listed for C ≥ 10 pF; C < 10 pF lists ±0.1 / ±0.25 / ±0.5 pF | p. 2, p. 17 |
| Rated voltage codes, C0G | 16 | — | 250 | V | 7 = 16, 8 = 25, 9 = 50, 0 = 100, A = 200, Y = 250 | p. 2 |
| Rated voltages by size, C0G | — | — | — | V | 0201: 25/50/100; 0402: 16/25/50/100; 0603, 0805, 1206: 25 to 250 | p. 4, p. 5, p. 8 |
| Temperature coefficient, C0G | -30 | — | +30 | ppm/°C | C at 125 °C vs 25 °C, ΔT = 100 °C | p. 17, p. 19 |
| Dissipation factor, C0G | — | — | 1 / (400 + 20C) | — | C < 30 pF (C in pF) | p. 17 |
| Dissipation factor, C0G | — | — | 0.1 | % | C ≥ 30 pF | p. 17 |
| Insulation resistance, C0G | 10 GΩ or 500 s | — | — | — | Rins or Rins × Cr, whichever is less; 1 min at Ur | p. 17 |
| Measurement, C0G | — | 1 | — | Vrms | 1 MHz for C ≤ 1 nF, 1 kHz for C > 1 nF, 20 °C | p. 19 |

**Typical application.**

- No external parts. The two end terminations are identical (Fig. 1 and Fig. 2, p. 3, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 3, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 3), so A and B may go to either net.
- Reading a library MPN, e.g. `CC0402KRX7R7BB104` (`yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 2): `CC` series; `0402` size, inch code (1005 metric); `K` tolerance ±10%; `R` paper/PE taping reel, 7 inch; `X7R` dielectric (`NPO` for C0G, `X5R`); `7` rated voltage 16 V; `BB` process code (`BN` for NP0, p. 2); `104` capacitance, two significant digits plus number of zeros in pF, so 10 × 10^4 pF = 100 nF.
- The letter R is the decimal point in the capacitance code (p. 2): `CC0402JRNPO0BN3R9` is 3.9 pF; the datasheet example `121` is 120 pF (p. 2), `103` is 10 nF (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 2).
- The library part name carries value, voltage, dielectric and size, not tolerance: `C_100n_16V_X7R_0402` is `CC0402KRX7R7BB104`, `C_27p_50V_C0G_0603` is `CC0603JRNPO9BN270`. Tolerance is fixed per dielectric by `tools/gen_passive.py` (`C_DIELECTRIC`).

**Pitfalls.**

- DC bias: the X5R and X7R documents give no capacitance-vs-DC-voltage curve or table (`yageo_x5r_4v_to_50v_datasheet_en.pdf` pages 9–13, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` pages 14–19). Do not assume a class-2 `C_10u_6V3_X5R_0603` delivers 10 µF at 5 V; get the derating from another source before sizing bulk decoupling or a regulator's minimum output capacitance.
- The X7R temperature-characteristic row adds "0201/22nF~100nF/16V: within 1/2 DC bias" without explaining it (`yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 21); the library ships those 0201 16 V X7R parts, so treat their ±15% as specified under a bias condition you cannot verify.
- Rated voltage is Ur from the voltage code (`yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 2). High-capacitance class-2 parts are endurance-tested at only 1.5 × Ur (X7R) or down to 1.0 × Ur (X5R) instead of 2.0 × Ur, with ±20% instead of ±15% ΔC/C after test (`yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 25, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 18). Which values count as high capacitance is listed per size and voltage (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 17, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 24); e.g. X5R 0603 10 µF at 6.3 V to 25 V is high capacitance (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 17).
- Use C0G for crystal load capacitors, RC timing and filters: ±30 ppm/°C against ±15% for X5R/X7R (p. 17, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 14, `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 9).
- X5R stops at +85 °C (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 9). Above that ambient use X7R or C0G (+125 °C, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 14, p. 17).
- Size limits voltage: X5R tops out at 50 V in every size (`yageo_x5r_4v_to_50v_datasheet_en.pdf` page 2), X7R 0201 at 50 V and 0402 at 100 V (`yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 4); 200 V and 250 V exist only from 0603 up (p. 4, p. 5, `yageo_x7r_6v3_to_250v_datasheet_en.pdf` pages 4, 5). C0G 0201 has no 16 V code (p. 4).
- The library offers less than the tables. Only MPNs confirmed by Yageo's specsheet endpoint are emitted (`tools/passive_data/yageo_verified.json`): there is no X5R 1206 part, only four X5R 0805 and four X7R 1206 parts, though `yageo_x5r_4v_to_50v_datasheet_en.pdf` page 7 and `yageo_x7r_6v3_to_250v_datasheet_en.pdf` page 7 list many more. Search `lib/passive/src/capacitors_<size>.cohdl` before choosing a value.
- Below 10 pF the C0G document lists only absolute tolerances (±0.1/±0.25/±0.5 pF, p. 17), but `C_3p9_100V_C0G_0402` and `C_8p2_50V_C0G_0603` are spelled with J (±5%). Check the actual tolerance before using them in a tuned RF circuit.
- Alternates are different products: 716 parts carry a Samsung CL alternate (`samsung_mlcc_catalog_2025-12.pdf`) and `C_15p_50V_C0G_0402` / `C_100n_16V_X7R_0402` a Murata GRM alternate, each with its own datasheet in `lib/passive/docs/`. This note's numbers do not apply to them; with `--supplier lcsc`, `C_100n_16V_X7R_0402` is placed as the Samsung `CL05B104KO5NNNC`.
